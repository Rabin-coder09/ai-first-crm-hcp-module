from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey, Enum, Boolean, Float
)
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database.db import Base


class SentimentEnum(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class InteractionTypeEnum(str, enum.Enum):
    meeting = "meeting"
    call = "call"
    email = "email"
    conference = "conference"
    virtual = "virtual"


class HCP(Base):
    """Healthcare Professional (doctor/specialist) master record."""
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(255), nullable=True)
    hospital = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp", cascade="all, delete-orphan")


class Interaction(Base):
    """A single logged interaction between a rep and an HCP."""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)

    interaction_type = Column(Enum(InteractionTypeEnum), default=InteractionTypeEnum.meeting)
    interaction_date = Column(DateTime, default=datetime.utcnow)

    attendees = Column(Text, nullable=True)          # comma-separated or JSON string
    topics_discussed = Column(Text, nullable=True)
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)

    sentiment = Column(Enum(SentimentEnum), default=SentimentEnum.neutral)
    sentiment_confidence = Column(Float, nullable=True)  # AI confidence score 0-1

    raw_input_text = Column(Text, nullable=True)      # original chat/voice text before AI parsing
    created_via = Column(String(20), default="form")  # "form" or "chat"

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
    materials = relationship("MaterialShared", back_populates="interaction", cascade="all, delete-orphan")
    samples = relationship("SampleDistributed", back_populates="interaction", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="interaction", cascade="all, delete-orphan")


class MaterialShared(Base):
    """Marketing/educational materials shared during an interaction."""
    __tablename__ = "materials_shared"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    material_name = Column(String(255), nullable=False)
    material_type = Column(String(100), nullable=True)  # brochure, PDF, video, etc.

    interaction = relationship("Interaction", back_populates="materials")


class SampleDistributed(Base):
    """Drug samples distributed during an interaction."""
    __tablename__ = "samples_distributed"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    sample_name = Column(String(255), nullable=False)
    quantity = Column(Integer, default=1)

    interaction = relationship("Interaction", back_populates="samples")


class AuditLog(Base):
    """
    Tracks every AI action taken on an interaction (create/edit/delete)
    for compliance -- critical in pharma CRMs.
    """
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=True)
    action = Column(String(50), nullable=False)   # "created", "updated", "deleted", "tool_called"
    tool_name = Column(String(100), nullable=True)
    details = Column(Text, nullable=True)
    performed_by = Column(String(20), default="ai_agent")  # "ai_agent" or "user"
    timestamp = Column(DateTime, default=datetime.utcnow)

    interaction = relationship("Interaction", back_populates="audit_logs")


class ChatSession(Base):
    """Stores conversational chat history per session for the AI assistant panel."""
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), nullable=False, index=True)
    role = Column(String(20), nullable=False)   # "user" or "assistant"
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)