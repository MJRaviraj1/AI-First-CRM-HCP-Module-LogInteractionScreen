from datetime import date, time
from typing import Any, Literal

from pydantic import BaseModel, Field


Sentiment = Literal["Positive", "Neutral", "Negative"]


class InteractionBase(BaseModel):
    hcp_name: str = Field(..., min_length=2)
    interaction_type: str = "Meeting"
    interaction_date: date
    interaction_time: time
    attendees: list[str] = Field(default_factory=list)
    topics_discussed: str = ""
    materials_shared: list[str] = Field(default_factory=list)
    samples_distributed: list[str] = Field(default_factory=list)
    sentiment: Sentiment = "Neutral"
    outcomes: str = ""
    follow_up_actions: str = ""
    ai_summary: str = ""
    extracted_entities: dict[str, Any] = Field(default_factory=dict)


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_name: str | None = None
    interaction_type: str | None = None
    attendees: list[str] | None = None
    topics_discussed: str | None = None
    materials_shared: list[str] | None = None
    samples_distributed: list[str] | None = None
    sentiment: Sentiment | None = None
    outcomes: str | None = None
    follow_up_actions: str | None = None
    ai_summary: str | None = None
    extracted_entities: dict[str, Any] | None = None


class InteractionRead(InteractionBase):
    id: int

    class Config:
        from_attributes = True


class AgentChatRequest(BaseModel):
    message: str = Field(..., min_length=2)
    draft: dict[str, Any] | None = None
    interaction_id: int | None = None


class AgentChatResponse(BaseModel):
    reply: str
    intent: str
    draft: dict[str, Any]
    interaction: InteractionRead | None = None
    suggestions: list[str] = []
