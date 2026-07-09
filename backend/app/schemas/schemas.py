from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class SentimentEnum(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class InteractionTypeEnum(str, Enum):
    meeting = "meeting"
    call = "call"
    email = "email"
    conference = "conference"
    virtual = "virtual"


# ---------- HCP Schemas ----------

class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    hospital: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPResponse(HCPBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Material / Sample Schemas ----------

class MaterialSharedSchema(BaseModel):
    material_name: str
    material_type: Optional[str] = None


class SampleDistributedSchema(BaseModel):
    sample_name: str
    quantity: int = 1


# ---------- Interaction Schemas ----------

class InteractionCreate(BaseModel):
    hcp_id: Optional[int] = None
    hcp_name: Optional[str] = None  # allow creating HCP on the fly by name
    interaction_type: InteractionTypeEnum = InteractionTypeEnum.meeting
    interaction_date: Optional[datetime] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    sentiment: Optional[SentimentEnum] = SentimentEnum.neutral
    materials: Optional[List[MaterialSharedSchema]] = []
    samples: Optional[List[SampleDistributedSchema]] = []
    created_via: Optional[str] = "form"


class InteractionUpdate(BaseModel):
    interaction_type: Optional[InteractionTypeEnum] = None
    interaction_date: Optional[datetime] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    sentiment: Optional[SentimentEnum] = None


class InteractionResponse(BaseModel):
    id: int
    hcp_id: int
    interaction_type: InteractionTypeEnum
    interaction_date: datetime
    attendees: Optional[str]
    topics_discussed: Optional[str]
    outcomes: Optional[str]
    follow_up_actions: Optional[str]
    sentiment: SentimentEnum
    sentiment_confidence: Optional[float]
    created_via: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---------- Chat Schemas ----------

class ChatMessageRequest(BaseModel):
    session_id: str
    message: str


class ChatMessageResponse(BaseModel):
    session_id: str
    reply: str
    tool_calls: Optional[List[str]] = []
    interaction_id: Optional[int] = None


# ---------- AI Suggestion Schemas ----------

class FollowUpSuggestion(BaseModel):
    suggestion: str
    priority: Optional[str] = "medium"