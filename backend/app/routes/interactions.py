"""
Interactions route - standard REST CRUD endpoints for the structured form
side of the Log Interaction screen (non-AI, direct database operations).
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.models.models import HCP, Interaction, MaterialShared, SampleDistributed, AuditLog
from app.schemas.schemas import (
    InteractionCreate, InteractionUpdate, InteractionResponse,
    HCPCreate, HCPResponse, FollowUpSuggestion
)
from app.agent.tools import suggest_follow_up_tool

router = APIRouter(prefix="/api/v1/interactions", tags=["Interactions"])
hcp_router = APIRouter(prefix="/api/v1/hcps", tags=["HCPs"])


# ---------- HCP Endpoints ----------

@hcp_router.get("/", response_model=List[HCPResponse])
def list_hcps(search: str = "", db: Session = Depends(get_db)):
    query = db.query(HCP)
    if search:
        query = query.filter(HCP.name.ilike(f"%{search}%"))
    return query.order_by(HCP.name.asc()).all()


@hcp_router.post("/", response_model=HCPResponse)
def create_hcp(payload: HCPCreate, db: Session = Depends(get_db)):
    hcp = HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


# ---------- Interaction Endpoints ----------

@router.post("/", response_model=InteractionResponse)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    """Create a new interaction via the structured form (non-chat path)."""
    hcp = None
    if payload.hcp_id:
        hcp = db.query(HCP).filter(HCP.id == payload.hcp_id).first()
    elif payload.hcp_name:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{payload.hcp_name}%")).first()
        if not hcp:
            hcp = HCP(name=payload.hcp_name)
            db.add(hcp)
            db.commit()
            db.refresh(hcp)

    if not hcp:
        raise HTTPException(status_code=400, detail="hcp_id or hcp_name is required")

    interaction = Interaction(
        hcp_id=hcp.id,
        interaction_type=payload.interaction_type,
        interaction_date=payload.interaction_date,
        attendees=payload.attendees,
        topics_discussed=payload.topics_discussed,
        outcomes=payload.outcomes,
        follow_up_actions=payload.follow_up_actions,
        sentiment=payload.sentiment,
        created_via=payload.created_via or "form",
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    for m in payload.materials or []:
        db.add(MaterialShared(interaction_id=interaction.id, material_name=m.material_name, material_type=m.material_type))
    for s in payload.samples or []:
        db.add(SampleDistributed(interaction_id=interaction.id, sample_name=s.sample_name, quantity=s.quantity))

    db.add(AuditLog(
        interaction_id=interaction.id, action="created",
        tool_name="manual_form", details="Created via structured form", performed_by="user"
    ))
    db.commit()
    db.refresh(interaction)
    return interaction


@router.get("/", response_model=List[InteractionResponse])
def list_interactions(hcp_id: int = None, db: Session = Depends(get_db)):
    query = db.query(Interaction)
    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    return query.order_by(Interaction.interaction_date.desc()).all()


@router.get("/{interaction_id}", response_model=InteractionResponse)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction(interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(interaction, field, value)

    db.add(AuditLog(
        interaction_id=interaction.id, action="updated",
        tool_name="manual_form", details=f"Updated fields: {list(update_data.keys())}", performed_by="user"
    ))
    db.commit()
    db.refresh(interaction)
    return interaction


@router.delete("/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"status": "success", "message": f"Interaction {interaction_id} deleted"}


@router.post("/suggest-follow-up", response_model=FollowUpSuggestion)
def get_follow_up_suggestion(topics_discussed: str, sentiment: str = "neutral"):
    """Direct (non-chat) endpoint to get AI follow-up suggestions for the form UI."""
    import json
    result = suggest_follow_up_tool.invoke({"topics_discussed": topics_discussed, "sentiment": sentiment})
    parsed = json.loads(result)
    suggestions = parsed.get("suggestions", [])
    return FollowUpSuggestion(suggestion="; ".join(suggestions), priority="medium")


@router.get("/audit/{interaction_id}")
def get_audit_trail(interaction_id: int, db: Session = Depends(get_db)):
    """Returns the full audit trail for an interaction - who/what changed it and when."""
    logs = db.query(AuditLog).filter(AuditLog.interaction_id == interaction_id).order_by(AuditLog.timestamp.asc()).all()
    return [
        {
            "action": l.action,
            "tool_name": l.tool_name,
            "details": l.details,
            "performed_by": l.performed_by,
            "timestamp": l.timestamp.isoformat(),
        }
        for l in logs
    ]