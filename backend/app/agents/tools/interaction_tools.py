from datetime import date, datetime
from typing import Any

from sqlalchemy.orm import Session

from app.agents.llm import extract_interaction_fields, summarize_context
from app.schemas.interaction import InteractionCreate, InteractionUpdate
from app.services.interaction_service import create_interaction, get_interaction, update_interaction


def merge_draft(draft: dict[str, Any], extracted: dict[str, Any]) -> dict[str, Any]:
    merged = {**draft}
    for key, value in extracted.items():
        if value not in (None, "", [], {}):
            merged[key] = value
    merged.setdefault("interaction_type", "Meeting")
    merged.setdefault("interaction_date", date.today().isoformat())
    merged.setdefault("interaction_time", datetime.now().strftime("%H:%M:%S"))
    merged.setdefault("attendees", [])
    merged.setdefault("materials_shared", [])
    merged.setdefault("samples_distributed", [])
    merged.setdefault("sentiment", "Neutral")
    merged.setdefault("outcomes", "")
    merged.setdefault("follow_up_actions", "")
    merged.setdefault("extracted_entities", {})
    return merged


def log_interaction_tool(db: Session, message: str, draft: dict[str, Any]) -> dict[str, Any]:
    extracted = extract_interaction_fields(message, draft)
    normalized = merge_draft(draft, extracted)
    normalized["ai_summary"] = extracted.get("ai_summary") or summarize_context(message)
    if not normalized.get("hcp_name"):
        normalized["hcp_name"] = "Unknown HCP"

    payload = InteractionCreate(**normalized)
    interaction = create_interaction(db, payload)
    return {
        "reply": f"Logged interaction for {interaction.hcp_name}.",
        "draft": normalized,
        "interaction": interaction,
        "suggestions": suggest_followups_tool(normalized)["suggestions"],
    }


def edit_interaction_tool(db: Session, interaction_id: int, message: str, draft: dict[str, Any]) -> dict[str, Any]:
    interaction = get_interaction(db, interaction_id)
    if interaction is None:
        return {"reply": "I could not find that interaction to edit.", "draft": draft, "interaction": None}

    extracted = extract_interaction_fields(message, draft)
    updated_draft = merge_draft(draft, extracted)
    payload = InteractionUpdate(**updated_draft)
    interaction = update_interaction(db, interaction, payload)
    return {
        "reply": f"Updated interaction #{interaction.id} for {interaction.hcp_name}.",
        "draft": updated_draft,
        "interaction": interaction,
        "suggestions": suggest_followups_tool(updated_draft)["suggestions"],
    }


def suggest_followups_tool(draft: dict[str, Any]) -> dict[str, list[str]]:
    sentiment = draft.get("sentiment", "Neutral")
    suggestions = ["Schedule follow-up meeting in 2 weeks"]
    if sentiment == "Positive":
        suggestions.append("Send requested clinical efficacy PDF")
    if sentiment == "Negative":
        suggestions.append("Prepare objection-handling note for next visit")
    if draft.get("samples_distributed"):
        suggestions.append("Confirm sample acknowledgement and compliance record")
    suggestions.append("Add HCP to relevant education invite list")
    return {"suggestions": suggestions}


def find_hcp_profile_tool(hcp_name: str) -> dict[str, Any]:
    return {
        "hcp_name": hcp_name,
        "specialty": "Cardiology",
        "tier": "A",
        "preferred_channel": "In-person meeting",
        "last_topic": "Product efficacy and patient selection",
    }


def recommend_materials_tool(draft: dict[str, Any]) -> dict[str, list[str]]:
    text = f"{draft.get('topics_discussed', '')} {draft.get('outcomes', '')}".lower()
    materials = ["Approved brand overview brochure"]
    if "efficacy" in text:
        materials.append("Phase III efficacy reprint")
    if "safety" in text or "adverse" in text:
        materials.append("Safety profile one-pager")
    if "cost" in text or "access" in text:
        materials.append("Patient access support sheet")
    return {"materials": materials}


def compliance_check_tool(draft: dict[str, Any]) -> dict[str, Any]:
    risk_terms = ["off-label", "guarantee", "cure"]
    text = " ".join(str(value) for value in draft.values()).lower()
    flags = [term for term in risk_terms if term in text]
    return {
        "compliant": not flags,
        "flags": flags,
        "message": "Review required before submission." if flags else "No obvious compliance flags found.",
    }

