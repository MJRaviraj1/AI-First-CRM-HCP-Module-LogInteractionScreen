from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    message: str
    draft: dict[str, Any]
    interaction_id: int | None
    intent: str
    reply: str
    suggestions: list[str]
    interaction: Any

