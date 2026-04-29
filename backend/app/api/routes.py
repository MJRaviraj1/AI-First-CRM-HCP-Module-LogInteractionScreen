from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.graph import run_hcp_agent
from app.db.session import get_db
from app.schemas.interaction import AgentChatRequest, AgentChatResponse, InteractionCreate, InteractionRead, InteractionUpdate
from app.services.interaction_service import create_interaction, get_interaction, list_interactions, update_interaction

router = APIRouter()


@router.get("/interactions", response_model=list[InteractionRead])
def get_interactions(db: Session = Depends(get_db)) -> list[InteractionRead]:
    return list_interactions(db)


@router.post("/interactions", response_model=InteractionRead)
def post_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    return create_interaction(db, payload)


@router.patch("/interactions/{interaction_id}", response_model=InteractionRead)
def patch_interaction(interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = get_interaction(db, interaction_id)
    if interaction is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return update_interaction(db, interaction, payload)


@router.post("/agent/chat", response_model=AgentChatResponse)
def chat_with_agent(payload: AgentChatRequest, db: Session = Depends(get_db)):
    result = run_hcp_agent(db, payload.message, payload.draft, payload.interaction_id)
    return AgentChatResponse(
        reply=result["reply"],
        intent=result["intent"],
        draft=result["draft"],
        interaction=result.get("interaction"),
        suggestions=result.get("suggestions", []),
    )

