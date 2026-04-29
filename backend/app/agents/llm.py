import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.core.config import settings


def get_llm(model: str | None = None) -> ChatGroq | None:
    if not settings.groq_api_key:
        return None
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=model or settings.groq_model,
        temperature=0.2,
    )


def extract_interaction_fields(message: str, draft: dict[str, Any] | None = None) -> dict[str, Any]:
    llm = get_llm()
    if llm is None:
        return heuristic_extract(message, draft or {})

    system = SystemMessage(
        content=(
            "You are a life-sciences CRM assistant for field representatives. "
            "Extract HCP interaction details from free text. Return strict JSON only with keys: "
            "hcp_name, interaction_type, attendees, topics_discussed, materials_shared, "
            "samples_distributed, sentiment, outcomes, follow_up_actions, ai_summary, extracted_entities."
        )
    )
    human = HumanMessage(content=f"Current draft JSON: {json.dumps(draft or {})}\nRep note: {message}")
    response = llm.invoke([system, human])
    try:
        extracted = json.loads(response.content)
    except json.JSONDecodeError:
        extracted = {"topics_discussed": message, "ai_summary": response.content}
    return {k: v for k, v in extracted.items() if v not in (None, "", [], {})}


def heuristic_extract(message: str, draft: dict[str, Any]) -> dict[str, Any]:
    lowered = message.lower()
    sentiment = "Neutral"
    if any(word in lowered for word in ["positive", "interested", "agreed", "happy"]):
        sentiment = "Positive"
    if any(word in lowered for word in ["concern", "negative", "declined", "barrier"]):
        sentiment = "Negative"

    hcp_name = draft.get("hcp_name", "")
    tokens = message.replace(",", " ").split()
    for index, token in enumerate(tokens[:-1]):
        if token.lower().rstrip(".") in {"dr", "doctor"}:
            hcp_name = f"Dr. {tokens[index + 1].strip('.').title()}"
            break

    return {
        "hcp_name": hcp_name,
        "topics_discussed": message,
        "sentiment": sentiment,
        "ai_summary": message[:240],
        "extracted_entities": {"source": "heuristic_fallback"},
    }


def summarize_context(message: str) -> str:
    llm = get_llm(settings.groq_context_model)
    if llm is None:
        return message[:300]
    response = llm.invoke(
        [
            SystemMessage(content="Summarize this HCP CRM note in one concise field-ready paragraph."),
            HumanMessage(content=message),
        ]
    )
    return response.content

