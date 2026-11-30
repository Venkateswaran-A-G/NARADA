from typing import Any, NotRequired

from typing_extensions import TypedDict

class State(TypedDict):
    question:str
    answer:NotRequired[str]
    model_name:NotRequired[str]
    use_retrieval: NotRequired[bool]
    document_path: NotRequired[str]
    retrieval_score: NotRequired[float]
    retrieval_floor: NotRequired[float]
    retrieval_below_floor: NotRequired[bool]
    retrieval_top_score: NotRequired[float | None]
    retrieved_text: NotRequired[str]
    retrieved_text_truncated: NotRequired[bool]
    tool_events: NotRequired[list[dict[str, Any]]]
    tool_error: NotRequired[str]
    use_tools: NotRequired[bool]
