"""
LangGraph Agent for the AI-First CRM HCP Module.

This builds a ReAct-style agent graph:
  START -> agent (LLM decides whether to call a tool or respond) -> tools (if needed) -> agent -> END

The LLM is served via Groq (gemma2-9b-it by default, llama-3.3-70b-versatile
available for more complex reasoning if needed).
"""

from typing import Annotated, TypedDict, List
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, AIMessage

from app.config import settings
from app.agent.tools import ALL_TOOLS


# ------------------------------------------------------------------
# Agent State
# ------------------------------------------------------------------

class AgentState(TypedDict):
    messages: Annotated[List, add_messages]


# ------------------------------------------------------------------
# LLM Setup (Groq)
# ------------------------------------------------------------------

llm = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.GROQ_MODEL,   # gemma2-9b-it
    temperature=0.3,
)

llm_with_tools = llm.bind_tools(ALL_TOOLS)


SYSTEM_PROMPT = """You are an AI Sales Assistant embedded in a pharmaceutical CRM, \
helping field representatives log and manage their interactions with Healthcare \
Professionals (HCPs) such as doctors and specialists.

Your job:
1. Understand natural language descriptions of HCP interactions (meetings, calls, etc.)
2. Extract structured details: HCP name, topics discussed, sentiment, outcomes, follow-ups
3. Call the appropriate tool to log, edit, search, or enrich interaction data
4. Always confirm back to the rep in a clear, concise, professional tone
5. Proactively suggest relevant follow-up actions when appropriate
6. Never fabricate data - if information is missing (e.g. HCP name), ask the rep for it

You have access to tools for logging interactions, editing them, searching HCP history, \
suggesting follow-ups, extracting entities from free text, retrieving interaction details, \
and scheduling follow-up tasks. Use them whenever the rep's message implies one of these actions.

Be concise and business-appropriate - this is used by working sales reps in the field."""


# ------------------------------------------------------------------
# Graph Nodes
# ------------------------------------------------------------------

def agent_node(state: AgentState):
    """The LLM reasoning node - decides whether to call a tool or reply directly."""
    messages = state["messages"]

    # Prepend system prompt if not already present
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


tool_node = ToolNode(ALL_TOOLS)


# ------------------------------------------------------------------
# Build the Graph
# ------------------------------------------------------------------

def build_agent_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)

    workflow.set_entry_point("agent")

    # After the agent node, check if it wants to call a tool
    workflow.add_conditional_edges(
        "agent",
        tools_condition,   # built-in LangGraph helper: routes to "tools" or END
        {"tools": "tools", END: END},
    )

    # After a tool runs, go back to the agent so it can respond using the tool's result
    workflow.add_edge("tools", "agent")

    return workflow.compile()


# Compiled graph instance, reused across requests
hcp_agent_graph = build_agent_graph()