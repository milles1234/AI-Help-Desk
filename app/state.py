"""Shared LangGraph state definition for the HR/IT Helpdesk Agent."""

from typing import Annotated, Literal, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class HelpdeskState(TypedDict):
    """State passed between LangGraph nodes."""

    messages: Annotated[list[BaseMessage], add_messages]
    employee_id: str  # From authenticated session, never supplied by the LLM
    role: Literal["employee", "hr", "it_admin"]
    input_channel: Literal["text", "voice"]
    guard_decision: Literal["allow", "injection", "out_of_scope"]
    guard_reason: str | None
    sources: list[dict]  # List of {"doc": str, "section": str} from retrieval metadata
    pending_ticket: dict | None  # Ticket details awaiting user confirmation
