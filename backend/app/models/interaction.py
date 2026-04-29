from datetime import date, datetime, time

from sqlalchemy import JSON, Date, DateTime, String, Text, Time, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Interaction(Base):
    __tablename__ = "hcp_interactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hcp_name: Mapped[str] = mapped_column(String(160), index=True)
    interaction_type: Mapped[str] = mapped_column(String(60), default="Meeting")
    interaction_date: Mapped[date] = mapped_column(Date)
    interaction_time: Mapped[time] = mapped_column(Time)
    attendees: Mapped[list[str]] = mapped_column(JSON, default=list)
    topics_discussed: Mapped[str] = mapped_column(Text, default="")
    materials_shared: Mapped[list[str]] = mapped_column(JSON, default=list)
    samples_distributed: Mapped[list[str]] = mapped_column(JSON, default=list)
    sentiment: Mapped[str] = mapped_column(String(20), default="Neutral")
    outcomes: Mapped[str] = mapped_column(Text, default="")
    follow_up_actions: Mapped[str] = mapped_column(Text, default="")
    ai_summary: Mapped[str] = mapped_column(Text, default="")
    extracted_entities: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

