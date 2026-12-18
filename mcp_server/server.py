"""FastMCP server connected to PostgreSQL via a read-only role.

Run with:
    python -m mcp_server.server
"""

import os
from typing import Literal

import psycopg
from mcp.server.fastmcp import FastMCP

READONLY_DATABASE_URL = os.getenv(
    "READONLY_DATABASE_URL",
    "postgresql://readonly:password@postgres:5432/helpdesk",
)

mcp = FastMCP("hr-it-helpdesk", host="0.0.0.0", port=8001)


def authorize_employee_access(
    requester_id: str,
    requester_role: Literal["employee", "hr", "it_admin"],
    target_employee_id: str,
    *,
    allow_it_admin: bool = False,
) -> tuple[bool, str | None]:
    """Enforce role-based authorization in code before executing any DB query."""
    if requester_id == target_employee_id:
        return True, None
    if requester_role == "hr":
        return True, None
    if allow_it_admin and requester_role == "it_admin":
        return True, None
    return (
        False,
        f"Authorization denied: role '{requester_role}' ({requester_id}) cannot access {target_employee_id}.",
    )


@mcp.tool()
def get_leave_balance(
    employee_id: str,
    requester_id: str,
    requester_role: Literal["employee", "hr", "it_admin"] = "employee",
    leave_type: str | None = None,
) -> dict:
    """Fetch leave balances for an employee using parameterized read-only SQL."""
    allowed, err = authorize_employee_access(requester_id, requester_role, employee_id)
    if not allowed:
        return {"error": err}

    with psycopg.connect(READONLY_DATABASE_URL) as conn:
        with conn.cursor() as cur:
            if leave_type:
                cur.execute(
                    """
                    SELECT leave_type, total, used, (total - used) AS remaining
                    FROM leave_balances
                    WHERE employee_id = %s AND LOWER(leave_type) = LOWER(%s)
                    ORDER BY leave_type
                    """,
                    (employee_id, leave_type),
                )
            else:
                cur.execute(
                    """
                    SELECT leave_type, total, used, (total - used) AS remaining
                    FROM leave_balances
                    WHERE employee_id = %s
                    ORDER BY leave_type
                    """,
                    (employee_id,),
                )
            rows = cur.fetchall()

    return {
        "employee_id": employee_id,
        "balances": [
            {"leave_type": r[0], "total": r[1], "used": r[2], "remaining": r[3]}
            for r in rows
        ],
    }


@mcp.tool()
def get_assigned_assets(
    employee_id: str,
    requester_id: str,
    requester_role: Literal["employee", "hr", "it_admin"] = "employee",
) -> dict:
    """Fetch IT hardware assets assigned to an employee."""
    allowed, err = authorize_employee_access(
        requester_id, requester_role, employee_id, allow_it_admin=True
    )
    if not allowed:
        return {"error": err}

    with psycopg.connect(READONLY_DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT device_type, model, serial_number
                FROM it_assets
                WHERE employee_id = %s
                ORDER BY device_type, model
                """,
                (employee_id,),
            )
            rows = cur.fetchall()

    return {
        "employee_id": employee_id,
        "assets": [
            {"device_type": r[0], "model": r[1], "serial_number": r[2]}
            for r in rows
        ],
    }


@mcp.tool()
def get_employee_profile(
    employee_id: str,
    requester_id: str,
    requester_role: Literal["employee", "hr", "it_admin"] = "employee",
) -> dict:
    """Fetch non-sensitive employee profile fields (excludes salary and phone)."""
    allowed, err = authorize_employee_access(requester_id, requester_role, employee_id)
    if not allowed:
        return {"error": err}

    with psycopg.connect(READONLY_DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT employee_id, name, department, manager_id, role
                FROM employees
                WHERE employee_id = %s
                """,
                (employee_id,),
            )
            row = cur.fetchone()

    if not row:
        return {"error": f"Employee {employee_id} not found."}

    return {
        "employee_id": row[0],
        "name": row[1],
        "department": row[2],
        "manager_id": row[3],
        "role": row[4],
    }


@mcp.tool()
def get_ticket_status(
    ticket_id: str,
    requester_id: str,
    requester_role: Literal["employee", "hr", "it_admin"] = "employee",
) -> dict:
    """Fetch the status of a helpdesk ticket if authorized."""
    with psycopg.connect(READONLY_DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ticket_id, employee_id, category, summary, priority, status, created_at
                FROM tickets
                WHERE ticket_id = %s
                """,
                (ticket_id,),
            )
            row = cur.fetchone()

    if not row:
        return {"error": f"Ticket {ticket_id} not found."}

    allowed, err = authorize_employee_access(
        requester_id, requester_role, row[1], allow_it_admin=True
    )
    if not allowed:
        return {"error": err}

    return {
        "ticket_id": row[0],
        "employee_id": row[1],
        "category": row[2],
        "summary": row[3],
        "priority": row[4],
        "status": row[5],
        "created_at": row[6].isoformat() if row[6] else None,
    }


if __name__ == "__main__":
    mcp.run(transport="sse")
