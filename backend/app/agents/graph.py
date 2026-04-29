from typing import Any

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.agents.state import AgentState
from app.agents.tools.interaction_tools import (
    compliance_check_tool,
    edit_interaction_tool,
    find_hcp_profile_tool,
    log_interaction_tool,
    recommend_materials_tool,
    suggest_followups_tool,
)


def classify_intent(state: AgentState) -> AgentState:
    message = state["message"].lower()
    if any(word in message for word in ["edit", "update", "change", "correct"]):
        intent = "edit_interaction"
    elif any(word in message for word in ["material", "brochure", "pdf", "reprint"]):
        intent = "recommend_materials"
    elif any(word in message for word in ["follow", "next step", "remind"]):
        intent = "suggest_followups"
    elif any(word in message for word in ["profile", "specialty", "tier"]):
        intent = "find_hcp_profile"
    elif any(word in message for word in ["compliance", "off-label", "sample"]):
        intent = "compliance_check"
    else:
        intent = "log_interaction"
    return {**state, "intent": intent}


def build_agent(db: Session):
    graph = StateGraph(AgentState)

    graph.add_node("classify_intent", classify_intent)
    graph.add_node("run_tool", lambda state: run_tool(db, state))
    graph.set_entry_point("classify_intent")
    graph.add_edge("classify_intent", "run_tool")
    graph.add_edge("run_tool", END)
    return graph.compile()


def run_tool(db: Session, state: AgentState) -> AgentState:
    intent = state["intent"]
    draft = state.get("draft") or {}
    message = state["message"]

    if intent == "edit_interaction" and state.get("interaction_id"):
        result = edit_interaction_tool(db, state["interaction_id"], message, draft)
    elif intent == "recommend_materials":
        result = recommend_materials_tool(draft | {"topics_discussed": message})
        result = {
            "reply": "Recommended approved materials for this HCP conversation.",
            "draft": {**draft, "materials_shared": result["materials"]},
            "suggestions": result["materials"],
        }
    elif intent == "suggest_followups":
        result = suggest_followups_tool(draft | {"topics_discussed": message})
        result = {"reply": "Suggested follow-up actions are ready.", "draft": draft, **result}
    elif intent == "find_hcp_profile":
        profile = find_hcp_profile_tool(draft.get("hcp_name") or "Selected HCP")
        result = {"reply": "Found HCP context for planning.", "draft": {**draft, "hcp_profile": profile}, "suggestions": []}
    elif intent == "compliance_check":
        check = compliance_check_tool(draft | {"topics_discussed": message})
        result = {"reply": check["message"], "draft": {**draft, "compliance": check}, "suggestions": check["flags"]}
    else:
        result = log_interaction_tool(db, message, draft)

    return {
        **state,
        "reply": result.get("reply", "Done."),
        "draft": result.get("draft", draft),
        "interaction": result.get("interaction"),
        "suggestions": result.get("suggestions", []),
    }


def run_hcp_agent(db: Session, message: str, draft: dict[str, Any] | None, interaction_id: int | None) -> AgentState:
    app = build_agent(db)
    return app.invoke({"message": message, "draft": draft or {}, "interaction_id": interaction_id})

