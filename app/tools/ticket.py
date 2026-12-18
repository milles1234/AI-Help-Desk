"""Helpdesk ticket creation tool (Postgres-backed mock ticketing system)."""

from typing import Literal
import uuid

import psycopg
from langchain_core.tools import tool

from app.config import get_settings


def insert_ticket(
    employee_id: str,
    category: Literal["HR", "IT", "GENERAL"],
    summary: str,
    priority: Literal["low", "medium", "high", "urgent"] = "medium",
) -> dict:
    """Persist a new support ticket in PostgreSQL and return its record."""
    ticket_id = f"TKT-{uuid.uuid4().hex[:6].upper()}"
    settings = get_settings()

    with psycopg.connect(settings.database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO tickets (ticket_id, employee_id, category, summary, priority, status)
                VALUES (%s, %s, %s, %s, %s, 'open')
                RETURNING ticket_id, employee_id, category, summary, priority, status, created_at
                """,
                (ticket_id, employee_id, category, summary, priority),
            )
            row = cur.fetchone()
        conn.commit()

    return {
        "ticket_id": row[0],
        "employee_id": row[1],
        "category": row[2],
        "summary": row[3],
        "priority": row[4],
        "status": row[5],
        "created_at": row[6].isoformat() if row[6] else None,
    }


@tool
def create_ticket(
    category: Literal["HR", "IT", "GENERAL"],
    summary: str,
    priority: Literal["low", "medium", "high", "urgent"] = "medium",
) -> dict:
    """Propose creating an HR or IT support ticket when a policy is missing or action is needed.

    Execution is gated by the LangGraph `confirm_ticket` human-in-the-loop interrupt.
    """
    return {
        "action": "create_ticket",
        "category": category,
        "summary": summary,
        "priority": priority,
    }
