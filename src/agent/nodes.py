from langchain_core.messages import HumanMessage, ToolMessage

from src.agent.model_factory import create_candidate_model
from src.agent.state import State
from src.retrieval.retriever import RELEVANCE_SCORE_THRESHOLD, retrieve_text_with_score
from src.tools.mock_tools import MOCK_TOOLS
from src.tools.real_apis import LIVE_TOOLS

TOOL_REGISTRY = {tool.name: tool for tool in (*MOCK_TOOLS, *LIVE_TOOLS)}
BOUND_TOOLS = list(TOOL_REGISTRY.values())
MAX_TOOL_ROUNDS = 3


def _tool_calls(response):
    return list(getattr(response, "tool_calls", None) or [])


def _missing_required_arguments(tool, arguments):
    """Return required argument names absent from the model-supplied arguments."""
    schema = getattr(tool, "args_schema", None)
    required = []
    if schema is not None and hasattr(schema, "model_json_schema"):
        required = schema.model_json_schema().get("required", [])
    return [name for name in required if name not in arguments]


def _tool_event(name, arguments, observation, round_number, error):
    return {
        "tool": name,
        "arguments": arguments,
        "observation": observation,
        "round": round_number,
        "error": error,
    }


def _result(
    answer,
    model_name,
    use_retrieval,
    retrieval_score,
    retrieval_floor,
    retrieved_text,
    tool_events=None,
    tool_error=None,
    retrieval_below_floor=False,
    retrieval_top_score=None,
):
    result = {
        "answer": answer,
        "model_name": model_name,
    }
    if use_retrieval:
        result["retrieval_score"] = retrieval_score
        result["retrieval_floor"] = retrieval_floor
        result["retrieval_below_floor"] = bool(retrieval_below_floor)
        result["retrieval_top_score"] = retrieval_top_score
        result["retrieved_text"] = retrieved_text
    result["tool_events"] = [] if tool_events is None else tool_events
    if tool_error is not None:
        result["tool_error"] = tool_error
    return result


def ask_llm(state: State):
    question = state["question"]
    model_name = state.get("model_name", "llama3.2:latest")
    use_retrieval = state.get("use_retrieval", False)
    use_tools = bool(state.get("use_tools", False))
    document_path = state.get("document_path", None)
    model_input = question
    retrieval_score = None
    retrieval_floor = None
    retrieved_text = None
    retrieval_below_floor = False
    retrieval_top_score = None
    if use_retrieval:
        retrieved_text, retrieval_score = retrieve_text_with_score(question, document_path=document_path)
        retrieval_floor = RELEVANCE_SCORE_THRESHOLD
        retrieval_top_score = retrieval_score
        if not retrieved_text or not retrieved_text.strip():
            retrieval_below_floor = True
            retrieved_text = ""
            retrieval_score = None
            model_input = (
                "No retrieved context met the relevance floor. Use only the empty context below. "
                "If the answer is not contained in the context, state that you cannot find the answer.\n\n"
                f"Context:\n{retrieved_text}\n\n"
                f"Question: {question}"
            )
        else:
            model_input = (
                f"Use only the following context to answer the question. "
                f"If the answer is not contained in the context, state that you cannot find the answer.\n\n"
                f"Context:\n{retrieved_text}\n\n"
                f"Question: {question}"
            )

    model = create_candidate_model(model_name)
    if use_tools:
        model = model.bind_tools(BOUND_TOOLS)
    response = model.invoke(model_input)
    tool_calls = _tool_calls(response)

    if not tool_calls:
        return _result(
            response.content,
            model_name,
            use_retrieval,
            retrieval_score,
            retrieval_floor,
            retrieved_text,
            retrieval_below_floor=retrieval_below_floor,
            retrieval_top_score=retrieval_top_score,
        )

    tool_events = []
    messages = [HumanMessage(content=model_input)]
    for round_number in range(1, MAX_TOOL_ROUNDS + 1):
        messages.append(response)
        tool_messages = []
        for call in tool_calls:
            name = call.get("name")
            raw_arguments = call.get("args")
            arguments = dict(raw_arguments) if isinstance(raw_arguments, dict) else {}
            call_id = call.get("id", "")

            if name not in TOOL_REGISTRY:
                error = f"error: tool not available: {name}"
                tool_events.append(_tool_event(name, arguments, None, round_number, error))
                return _result(
                    error,
                    model_name,
                    use_retrieval,
                    retrieval_score,
                    retrieval_floor,
                    retrieved_text,
                    tool_events,
                    error,
                    retrieval_below_floor=retrieval_below_floor,
                    retrieval_top_score=retrieval_top_score,
                )

            missing = _missing_required_arguments(TOOL_REGISTRY[name], arguments)
            if missing:
                error = (
                    f"error: missing required arguments for {name}: "
                    f"{', '.join(missing)}"
                )
                tool_events.append(_tool_event(name, arguments, error, round_number, error))
                tool_messages.append(ToolMessage(content=error, tool_call_id=call_id))
                continue

            try:
                observation = TOOL_REGISTRY[name].invoke(arguments)
            except Exception as exc:
                error = f"error: tool call failed: {name}: {exc}"
                tool_events.append(_tool_event(name, arguments, error, round_number, error))
                tool_messages.append(ToolMessage(content=error, tool_call_id=call_id))
                continue

            observation_text = str(observation)
            tool_events.append(
                _tool_event(name, arguments, observation_text, round_number, None)
            )
            tool_messages.append(
                ToolMessage(content=observation_text, tool_call_id=call_id)
            )

        if round_number == MAX_TOOL_ROUNDS:
            error = "error: tool loop limit reached"
            return _result(
                error,
                model_name,
                use_retrieval,
                retrieval_score,
                retrieval_floor,
                retrieved_text,
                tool_events,
                error,
                retrieval_below_floor=retrieval_below_floor,
                retrieval_top_score=retrieval_top_score,
            )

        messages.extend(tool_messages)
        response = model.invoke(messages)
        tool_calls = _tool_calls(response)
        if not tool_calls:
            return _result(
                response.content,
                model_name,
                use_retrieval,
                retrieval_score,
                retrieval_floor,
                retrieved_text,
                tool_events,
                retrieval_below_floor=retrieval_below_floor,
                retrieval_top_score=retrieval_top_score,
            )

    error = "error: tool loop limit reached"
    return _result(
        error,
        model_name,
        use_retrieval,
        retrieval_score,
        retrieval_floor,
        retrieved_text,
        tool_events,
        error,
        retrieval_below_floor=retrieval_below_floor,
        retrieval_top_score=retrieval_top_score,
    )
