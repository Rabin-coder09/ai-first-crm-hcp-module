"""
Chat route - exposes the LangGraph agent to the frontend's conversational
AI Assistant panel (right-hand side chat in the Log Interaction screen).
"""

from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from app.schemas.schemas import ChatMessageRequest, ChatMessageResponse
from app.agent.graph import hcp_agent_graph
from app.database.db import SessionLocal
from app.models.models import ChatSession as ChatSessionModel

router = APIRouter(prefix="/api/v1/chat", tags=["AI Chat Assistant"])


def _save_message(session_id: str, role: str, message: str):
    db = SessionLocal()
    try:
        entry = ChatSessionModel(session_id=session_id, role=role, message=message)
        db.add(entry)
        db.commit()
    finally:
        db.close()


def _get_history(session_id: str, limit: int = 20):
    db = SessionLocal()
    try:
        rows = (
            db.query(ChatSessionModel)
            .filter(ChatSessionModel.session_id == session_id)
            .order_by(ChatSessionModel.timestamp.asc())
            .limit(limit)
            .all()
        )
        messages = []
        for r in rows:
            if r.role == "user":
                messages.append(HumanMessage(content=r.message))
            else:
                messages.append(AIMessage(content=r.message))
        return messages
    finally:
        db.close()


@router.post("/message", response_model=ChatMessageResponse)
def send_chat_message(payload: ChatMessageRequest):
    """
    Send a natural language message to the AI Sales Assistant.
    The LangGraph agent decides which tool(s) to call (log, edit, search, etc.)
    and returns a conversational reply plus which tools were used.
    """
    try:
        history = _get_history(payload.session_id)
        history.append(HumanMessage(content=payload.message))

        result = hcp_agent_graph.invoke({"messages": history})

        final_messages = result["messages"]
        tool_calls_used = []
        interaction_id = None
        reply_text = ""

        for m in final_messages:
            if isinstance(m, ToolMessage):
                tool_calls_used.append(m.name)
                # Try to pull interaction_id out of tool output if present
                if '"interaction_id"' in (m.content or ""):
                    import json as _json
                    try:
                        parsed = _json.loads(m.content)
                        if "interaction_id" in parsed:
                            interaction_id = parsed["interaction_id"]
                    except Exception:
                        pass

        # The last AI message is the final reply to show the user
        for m in reversed(final_messages):
            if isinstance(m, AIMessage) and m.content:
                reply_text = m.content
                break

        if not reply_text:
            reply_text = "I've processed your request."

        _save_message(payload.session_id, "user", payload.message)
        _save_message(payload.session_id, "assistant", reply_text)

        return ChatMessageResponse(
            session_id=payload.session_id,
            reply=reply_text,
            tool_calls=tool_calls_used,
            interaction_id=interaction_id,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")


@router.get("/history/{session_id}")
def get_chat_history(session_id: str):
    """Retrieve the full chat history for a given session (for reloading the chat UI)."""
    db = SessionLocal()
    try:
        rows = (
            db.query(ChatSessionModel)
            .filter(ChatSessionModel.session_id == session_id)
            .order_by(ChatSessionModel.timestamp.asc())
            .all()
        )
        return [
            {"role": r.role, "message": r.message, "timestamp": r.timestamp.isoformat()}
            for r in rows
        ]
    finally:
        db.close()