import unittest
from unittest.mock import patch

from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import BaseTool

from src.agent.nodes import ask_llm


def _tool_call(name, args, call_id="call_1"):
    return {"name": name, "args": args, "id": call_id}


def _tool_reply(name, args, call_id="call_1"):
    return AIMessage(content="", tool_calls=[_tool_call(name, args, call_id)])


class FakeModel:
    def __init__(self, replies):
        self.replies = list(replies)
        self.inputs = []
        self.bound_tools = None
        self.events = []

    def bind_tools(self, tools):
        self.events.append("bind")
        self.bound_tools = list(tools)
        return self

    def invoke(self, messages):
        self.events.append(("invoke", messages))
        self.inputs.append(messages)
        if not self.replies:
            raise AssertionError("FakeModel received an unexpected invoke call")
        return self.replies.pop(0)


class TestAgentTools(unittest.TestCase):
    def test_tool_call_runs_real_tool_and_returns_final_answer(self):
        model = FakeModel(
            [
                _tool_reply("mock_order_status", {"order_id": "ORD-101"}),
                AIMessage(content="Order ORD-101 is shipped."),
            ]
        )
        original_invoke = BaseTool.invoke
        calls = []

        def spy_invoke(tool_self, *args, **kwargs):
            calls.append((tool_self.name, args, kwargs))
            return original_invoke(tool_self, *args, **kwargs)

        with patch("src.agent.nodes.create_candidate_model", return_value=model), patch.object(
            BaseTool, "invoke", autospec=True, side_effect=spy_invoke
        ) as spy:
            result = ask_llm(
                {"question": "What is the status of order ORD-101?", "use_tools": True}
            )

        self.assertEqual(result["answer"], "Order ORD-101 is shipped.")
        self.assertEqual(spy.call_count, 1)
        self.assertEqual(spy.call_args.args[0].name, "mock_order_status")
        self.assertEqual(spy.call_args.args[1], {"order_id": "ORD-101"})
        self.assertEqual(calls[0][0], "mock_order_status")
        self.assertEqual(calls[0][1], ({"order_id": "ORD-101"},))
        self.assertEqual(model.events[0], "bind")
        self.assertEqual(model.inputs[0], "What is the status of order ORD-101?")
        self.assertTrue(
            any(
                isinstance(message, ToolMessage) and message.content == "shipped"
                for message in model.inputs[1]
            )
        )

    def test_tool_event_has_required_structure(self):
        model = FakeModel(
            [
                _tool_reply("mock_order_status", {"order_id": "ORD-101"}),
                AIMessage(content="Shipped."),
            ]
        )
        with patch("src.agent.nodes.create_candidate_model", return_value=model):
            result = ask_llm({"question": "Status of ORD-101?", "use_tools": True})

        self.assertEqual(len(result["tool_events"]), 1)
        event = result["tool_events"][0]
        self.assertEqual(
            set(event.keys()),
            {"tool", "arguments", "observation", "round", "error"},
        )
        self.assertEqual(event["tool"], "mock_order_status")
        self.assertEqual(event["arguments"], {"order_id": "ORD-101"})
        self.assertEqual(event["observation"], "shipped")
        self.assertEqual(event["round"], 1)
        self.assertIsNone(event["error"])
        self.assertNotIn("tool_error", result)

    def test_no_tool_call_returns_plain_answer_with_empty_events(self):
        model = FakeModel([AIMessage(content="Paris")])
        with patch("src.agent.nodes.create_candidate_model", return_value=model):
            result = ask_llm(
                {"question": "What is the capital of France?", "use_tools": True}
            )

        self.assertEqual(
            result,
            {
                "answer": "Paris",
                "model_name": "llama3.2:latest",
                "tool_events": [],
            },
        )
        self.assertEqual(len(model.inputs), 1)
        self.assertEqual(model.inputs[0], "What is the capital of France?")

    def test_unknown_tool_returns_error_and_never_invents_answer(self):
        model = FakeModel([_tool_reply("missing_tool", {"value": 1})])
        with patch("src.agent.nodes.create_candidate_model", return_value=model):
            result = ask_llm({"question": "Use missing_tool.", "use_tools": True})

        self.assertEqual(result["answer"], "error: tool not available: missing_tool")
        self.assertEqual(
            result["tool_error"], "error: tool not available: missing_tool"
        )
        self.assertEqual(len(result["tool_events"]), 1)
        event = result["tool_events"][0]
        self.assertEqual(event["tool"], "missing_tool")
        self.assertEqual(event["arguments"], {"value": 1})
        self.assertIsNone(event["observation"])
        self.assertEqual(event["round"], 1)
        self.assertEqual(
            event["error"], "error: tool not available: missing_tool"
        )
        self.assertEqual(len(model.inputs), 1)

    def test_three_round_limit_returns_error(self):
        model = FakeModel(
            [
                _tool_reply("mock_order_status", {"order_id": "ORD-101"}, "r1"),
                _tool_reply("mock_order_status", {"order_id": "ORD-102"}, "r2"),
                _tool_reply("mock_order_status", {"order_id": "ORD-103"}, "r3"),
            ]
        )
        with patch("src.agent.nodes.create_candidate_model", return_value=model):
            result = ask_llm({"question": "Keep checking orders.", "use_tools": True})

        self.assertEqual(result["answer"], "error: tool loop limit reached")
        self.assertEqual(result["tool_error"], "error: tool loop limit reached")
        self.assertEqual(len(result["tool_events"]), 3)
        self.assertEqual([event["round"] for event in result["tool_events"]], [1, 2, 3])
        self.assertEqual(
            [event["observation"] for event in result["tool_events"]],
            ["shipped", "delivered", "processing"],
        )

    def test_wrong_argument_name_records_error_event(self):
        model = FakeModel(
            [
                _tool_reply("mock_order_status", {"wrong": "ORD-101"}),
                AIMessage(content="I could not check that order."),
            ]
        )
        with patch("src.agent.nodes.create_candidate_model", return_value=model), patch.object(
            BaseTool, "invoke", autospec=True
        ) as invoke_spy:
            result = ask_llm({"question": "Check order ORD-101.", "use_tools": True})

        self.assertEqual(result["answer"], "I could not check that order.")
        invoke_spy.assert_not_called()
        self.assertEqual(len(result["tool_events"]), 1)
        event = result["tool_events"][0]
        self.assertEqual(event["tool"], "mock_order_status")
        self.assertEqual(event["arguments"], {"wrong": "ORD-101"})
        self.assertEqual(event["observation"], event["error"])
        self.assertEqual(event["round"], 1)
        self.assertIsInstance(event["error"], str)
        self.assertIn("order_id", event["error"])
        self.assertTrue(
            any(
                isinstance(message, ToolMessage) and event["error"] in message.content
                for message in model.inputs[1]
            )
        )

    def test_use_tools_false_offers_no_tools_and_invokes_once(self):
        model = FakeModel([AIMessage(content="Qdrant stores vectors.")])
        with patch("src.agent.nodes.create_candidate_model", return_value=model):
            result = ask_llm(
                {
                    "question": "Which tool stores vectors and finds similar information?",
                    "use_tools": False,
                }
            )

        self.assertEqual(result["answer"], "Qdrant stores vectors.")
        self.assertEqual(result["tool_events"], [])
        self.assertIsNone(model.bound_tools)
        self.assertNotIn("bind", model.events)
        self.assertEqual(len(model.inputs), 1)
        self.assertEqual(
            model.inputs[0],
            "Which tool stores vectors and finds similar information?",
        )


if __name__ == "__main__":
    unittest.main()
