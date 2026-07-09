"""
LangGraph Tools for the AI-First CRM HCP Module.

Each tool is a discrete, callable capability the LangGraph agent can invoke
based on the sales rep's natural language input. Tools directly read/write
to the Postgres database via SQLAlchemy sessions.
"""

import json
from datetime import datetime
from typing import Optional, List

from langchain_core.tools import tool
from sqlalchemy.orm import Session

from app.database.db import SessionLocal
from app.models.models import (
    HCP, Interaction, MaterialShared, SampleDistributed,
    AuditLog, SentimentEnum, InteractionTypeEnum
)


def _get_session() -> Session:
    return SessionLocal()


def _log_audit(db: Session, interaction_id: Optional[int], action: str, tool_name: str, details: str):
    entry = AuditLog(
        interaction_id=interaction_id,
        action=action,
        tool_name=tool_name,
        details=details,
        performed_by="ai_agent",
    )
    db.add(entry)
    db.commit()


def _find_or_create_hcp(db: Session, hcp_name: str) -> HCP:
    hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
    if not hcp:
        hcp = HCP(name=hcp_name)
        db.add(hcp)
        db.commit()
        db.refresh(hcp)
    return hcp


# ------------------------------------------------------------------
# TOOL 1: LOG INTERACTION (mandatory)
# ------------------------------------------------------------------

@tool
def log_interaction_tool(
    hcp_name: str,
    topics_discussed: str,
    outcomes: str = "",
    follow_up_actions: str = "",
    sentiment: str = "neutral",
    interaction_type: str = "meeting",
    attendees: str = "",
) -> str:
    """
    Logs a new HCP interaction into the CRM database.
    Use this when the user describes a meeting, call, or conversation
    with a healthcare professional that needs to be recorded.

    Args:
        hcp_name: Name of the healthcare professional (e.g. "Dr. Smith").
        topics_discussed: Summary of what was discussed (e.g. drug efficacy, side effects).
        outcomes: Key outcomes or agreements reached during the interaction.
        follow_up_actions: Any next steps or tasks agreed upon.
        sentiment: Observed HCP sentiment - one of "positive", "neutral", "negative".
        interaction_type: One of "meeting", "call", "email", "conference", "virtual".
        attendees: Comma-separated list of people who attended.
    """
    db = _get_session()
    try:
        hcp = _find_or_create_hcp(db, hcp_name)

        sentiment_clean = sentiment.lower().strip()
        if sentiment_clean not in [s.value for s in SentimentEnum]:
            sentiment_clean = "neutral"

        interaction_type_clean = interaction_type.lower().strip()
        if interaction_type_clean not in [t.value for t in InteractionTypeEnum]:
            interaction_type_clean = "meeting"

        new_interaction = Interaction(
            hcp_id=hcp.id,
            interaction_type=interaction_type_clean,
            interaction_date=datetime.utcnow(),
            attendees=attendees,
            topics_discussed=topics_discussed,
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
            sentiment=sentiment_clean,
            sentiment_confidence=0.85,
            raw_input_text=topics_discussed,
            created_via="chat",
        )
        db.add(new_interaction)
        db.commit()
        db.refresh(new_interaction)

        _log_audit(
            db, new_interaction.id, "created", "log_interaction_tool",
            f"Logged interaction with {hcp.name}"
        )

        return json.dumps({
            "status": "success",
            "interaction_id": new_interaction.id,
            "hcp_name": hcp.name,
            "message": f"Interaction with {hcp.name} logged successfully (ID: {new_interaction.id})."
        })
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


# ------------------------------------------------------------------
# TOOL 2: EDIT INTERACTION (mandatory)
# ------------------------------------------------------------------

@tool
def edit_interaction_tool(
    interaction_id: int,
    topics_discussed: Optional[str] = None,
    outcomes: Optional[str] = None,
    follow_up_actions: Optional[str] = None,
    sentiment: Optional[str] = None,
) -> str:
    """
    Edits/updates an existing logged interaction. Use this when the user
    wants to correct, add to, or change details of a previously logged interaction.

    Args:
        interaction_id: The ID of the interaction to edit.
        topics_discussed: Updated topics discussed (optional).
        outcomes: Updated outcomes (optional).
        follow_up_actions: Updated follow-up actions (optional).
        sentiment: Updated sentiment - "positive", "neutral", or "negative" (optional).
    """
    db = _get_session()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": f"Interaction {interaction_id} not found."})

        changes = []
        if topics_discussed is not None:
            interaction.topics_discussed = topics_discussed
            changes.append("topics_discussed")
        if outcomes is not None:
            interaction.outcomes = outcomes
            changes.append("outcomes")
        if follow_up_actions is not None:
            interaction.follow_up_actions = follow_up_actions
            changes.append("follow_up_actions")
        if sentiment is not None and sentiment.lower() in [s.value for s in SentimentEnum]:
            interaction.sentiment = sentiment.lower()
            changes.append("sentiment")

        interaction.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(interaction)

        _log_audit(
            db, interaction.id, "updated", "edit_interaction_tool",
            f"Updated fields: {', '.join(changes)}"
        )

        return json.dumps({
            "status": "success",
            "interaction_id": interaction.id,
            "updated_fields": changes,
            "message": f"Interaction {interaction_id} updated successfully."
        })
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


# ------------------------------------------------------------------
# TOOL 3: SEARCH HCP HISTORY
# ------------------------------------------------------------------

@tool
def search_hcp_history_tool(hcp_name: str, limit: int = 5) -> str:
    """
    Retrieves the recent interaction history for a given HCP.
    Use this when the user asks "what did we discuss last time with Dr. X"
    or wants context before logging a new interaction.

    Args:
        hcp_name: Name of the healthcare professional to search for.
        limit: Maximum number of past interactions to return.
    """
    db = _get_session()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
        if not hcp:
            return json.dumps({"status": "not_found", "message": f"No HCP found matching '{hcp_name}'."})

        interactions = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp.id)
            .order_by(Interaction.interaction_date.desc())
            .limit(limit)
            .all()
        )

        history = [
            {
                "id": i.id,
                "date": i.interaction_date.strftime("%Y-%m-%d"),
                "type": i.interaction_type,
                "topics": i.topics_discussed,
                "sentiment": i.sentiment,
                "outcomes": i.outcomes,
            }
            for i in interactions
        ]

        return json.dumps({
            "status": "success",
            "hcp_name": hcp.name,
            "total_interactions": len(history),
            "history": history
        })
    finally:
        db.close()


# ------------------------------------------------------------------
# TOOL 4: SUGGEST FOLLOW-UP ACTIONS
# ------------------------------------------------------------------

@tool
def suggest_follow_up_tool(topics_discussed: str, sentiment: str = "neutral") -> str:
    """
    Generates AI-suggested follow-up actions based on the topics discussed
    and observed sentiment in an interaction. Use this proactively after
    logging an interaction to recommend next steps to the rep.

    Args:
        topics_discussed: What was discussed in the interaction.
        sentiment: The observed sentiment - "positive", "neutral", or "negative".
    """
    suggestions = []
    topics_lower = topics_discussed.lower()

    if sentiment == "positive":
        suggestions.append("Schedule a follow-up meeting within 2 weeks to maintain momentum.")
    elif sentiment == "negative":
        suggestions.append("Escalate concerns to medical affairs team before next contact.")
    else:
        suggestions.append("Send additional educational material to build rapport.")

    if "sample" in topics_lower or "trial" in topics_lower:
        suggestions.append("Send relevant clinical trial data (Phase III results) as a follow-up.")
    if "side effect" in topics_lower or "safety" in topics_lower:
        suggestions.append("Share updated safety/efficacy documentation.")
    if "advisory" in topics_lower or "board" in topics_lower:
        suggestions.append("Consider inviting HCP to the advisory board.")

    return json.dumps({"status": "success", "suggestions": suggestions})


# ------------------------------------------------------------------
# TOOL 5: EXTRACT ENTITIES (materials/samples mentioned in free text)
# ------------------------------------------------------------------

@tool
def extract_entities_tool(text: str) -> str:
    """
    Extracts structured entities (materials shared, samples distributed,
    HCP names, sentiment cues) from free-form text such as a chat message
    or a voice note transcript. Use this before logging an interaction
    from unstructured input to pre-fill the structured form fields.

    Args:
        text: Free-form text describing the interaction.
    """
    text_lower = text.lower()

    materials = []
    if "brochure" in text_lower:
        materials.append("Brochure")
    if "pdf" in text_lower:
        materials.append("PDF Document")
    if "phase iii" in text_lower or "phase 3" in text_lower:
        materials.append("Phase III Clinical Data")

    samples = []
    if "sample" in text_lower:
        samples.append("Product Sample")

    sentiment = "neutral"
    if any(w in text_lower for w in ["positive", "great", "interested", "happy", "enthusiastic"]):
        sentiment = "positive"
    elif any(w in text_lower for w in ["negative", "concern", "unhappy", "declined", "refused"]):
        sentiment = "negative"

    return json.dumps({
        "status": "success",
        "materials_detected": materials,
        "samples_detected": samples,
        "sentiment_detected": sentiment,
    })


# ------------------------------------------------------------------
# TOOL 6: GET INTERACTION DETAILS
# ------------------------------------------------------------------

@tool
def get_interaction_details_tool(interaction_id: int) -> str:
    """
    Retrieves full details of a specific logged interaction by its ID.
    Use this when the user wants to review or verify a previously logged interaction.

    Args:
        interaction_id: The ID of the interaction to retrieve.
    """
    db = _get_session()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": f"Interaction {interaction_id} not found."})

        hcp = db.query(HCP).filter(HCP.id == interaction.hcp_id).first()

        return json.dumps({
            "status": "success",
            "interaction_id": interaction.id,
            "hcp_name": hcp.name if hcp else "Unknown",
            "interaction_type": interaction.interaction_type,
            "date": interaction.interaction_date.strftime("%Y-%m-%d %H:%M"),
            "topics_discussed": interaction.topics_discussed,
            "outcomes": interaction.outcomes,
            "follow_up_actions": interaction.follow_up_actions,
            "sentiment": interaction.sentiment,
        })
    finally:
        db.close()


# ------------------------------------------------------------------
# TOOL 7: SCHEDULE FOLLOW-UP (creates a concrete follow-up task/reminder)
# ------------------------------------------------------------------

@tool
def schedule_follow_up_tool(interaction_id: int, follow_up_action: str) -> str:
    """
    Attaches a concrete, actionable follow-up task to an existing interaction
    and logs it in the audit trail. Use this when the user confirms they
    want to schedule a specific next step (e.g. "schedule a follow-up meeting in 2 weeks").

    Args:
        interaction_id: The ID of the interaction this follow-up relates to.
        follow_up_action: Description of the follow-up task (e.g. "Schedule follow-up meeting in 2 weeks").
    """
    db = _get_session()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": f"Interaction {interaction_id} not found."})

        existing = interaction.follow_up_actions or ""
        interaction.follow_up_actions = (existing + "; " + follow_up_action).strip("; ")
        db.commit()

        _log_audit(
            db, interaction.id, "updated", "schedule_follow_up_tool",
            f"Follow-up scheduled: {follow_up_action}"
        )

        return json.dumps({
            "status": "success",
            "interaction_id": interaction.id,
            "message": f"Follow-up scheduled: {follow_up_action}"
        })
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


# List of all tools for easy import into the agent graph
ALL_TOOLS = [
    log_interaction_tool,
    edit_interaction_tool,
    search_hcp_history_tool,
    suggest_follow_up_tool,
    extract_entities_tool,
    get_interaction_details_tool,
    schedule_follow_up_tool,
]