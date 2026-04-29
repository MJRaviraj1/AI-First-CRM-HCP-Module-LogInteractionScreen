from sqlalchemy.orm import Session

from app.models.interaction import Interaction
from app.schemas.interaction import InteractionCreate, InteractionUpdate


def create_interaction(db: Session, payload: InteractionCreate) -> Interaction:
    interaction = Interaction(**payload.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


def get_interaction(db: Session, interaction_id: int) -> Interaction | None:
    return db.get(Interaction, interaction_id)


def list_interactions(db: Session, limit: int = 25) -> list[Interaction]:
    return (
        db.query(Interaction)
        .order_by(Interaction.created_at.desc())
        .limit(limit)
        .all()
    )


def update_interaction(db: Session, interaction: Interaction, payload: InteractionUpdate) -> Interaction:
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(interaction, key, value)
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction

