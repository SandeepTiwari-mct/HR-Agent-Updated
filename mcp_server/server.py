"""
Read-only MCP tools for the existing HR Request Resolution demo.

Environment:
  HR_AGENT_ROOT     Existing HR project root (defaults to current working directory)
  HR_AGENT_DB       Exact SQLite DB path (optional; discovery tries common locations)
  HR_AGENT_POLICIES Policy folder (optional; defaults to <root>/policies)

Expected tables:
  tasks(id, employee, request, state, status, created)
  approvals(task_id, manager, decision, comments)
"""
import os
import sqlite3
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from ontology.ontology_service import HROntologyService

mcp = FastMCP("HR Request Resolution Tools")
ontology = HROntologyService()

def project_root() -> Path:
    return Path(os.getenv("HR_AGENT_ROOT", Path.cwd())).expanduser().resolve()

def policy_dir() -> Path:
    configured = os.getenv("HR_AGENT_POLICIES")
    return Path(configured).expanduser().resolve() if configured else project_root() / "policies"

def database_path() -> Path:
    configured = os.getenv("HR_AGENT_DB")
    if configured:
        return Path(configured).expanduser().resolve()
    candidates = [
        project_root() / "hr_agent" / "hr_agent.db",
        project_root() / "hr_agent" / "app.db",
        project_root() / "hr_agent.db",
        project_root() / "app.db",
        project_root() / "data" / "hr_agent.db",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    # Do not create a new database; return a likely path for a clear error.
    return candidates[0]

def connect_db():
    path = database_path()
    if not path.exists():
        raise FileNotFoundError(
            f"HR SQLite database not found at {path}. Set HR_AGENT_DB to the exact existing DB path."
        )
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn

def safe_policy_filename(policy_name: str) -> Path:
    allowed = {
        "Annual_Leave_Policy": "Annual_Leave_Policy.md",
        "Attendance_Policy": "Attendance_Policy.md",
        "Remote_Work_Policy": "Remote_Work_Policy.md",
        "Annual_Leave_Policy.md": "Annual_Leave_Policy.md",
        "Attendance_Policy.md": "Attendance_Policy.md",
        "Remote_Work_Policy.md": "Remote_Work_Policy.md",
    }
    if policy_name not in allowed:
        raise ValueError("Unknown policy. Choose Annual_Leave_Policy, Attendance_Policy or Remote_Work_Policy.")
    return policy_dir() / allowed[policy_name]

@mcp.tool()
def describe_hr_concept(concept: str) -> dict:
    """Describe an HR ontology concept, its attributes and relationships."""
    result = ontology.describe_concept(concept)
    return result or {"error": f"Unknown HR concept: {concept}", "available_concepts": ontology.list_concepts()}

@mcp.tool()
def get_hr_ontology() -> dict:
    """Return the HR domain ontology with concepts and relationships."""
    return ontology.get_ontology()

@mcp.tool()
def get_hr_policy(policy_name: str) -> dict:
    """Read one of the three approved demo HR policy documents."""
    path = safe_policy_filename(policy_name)
    if not path.exists():
        return {"error": f"Policy file not found: {path}", "hint": "Check HR_AGENT_POLICIES and ensure the existing policies folder is copied."}
    return {"policy_name": path.name, "content": path.read_text(encoding="utf-8")}

@mcp.tool()
def validate_leave_request(employee_id: str, start_date: str, end_date: str, requested_days: int) -> dict:
    """Check required leave request fields and basic date ordering; does not decide eligibility."""
    missing = []
    if not employee_id.strip(): missing.append("employee_id")
    if not start_date.strip(): missing.append("start_date")
    if not end_date.strip(): missing.append("end_date")
    if requested_days <= 0: missing.append("requested_days must be greater than zero")
    if missing:
        return {"valid": False, "missing_or_invalid": missing}
    if end_date < start_date:
        return {"valid": False, "missing_or_invalid": ["end_date must not be earlier than start_date"]}
    return {"valid": True, "message": "Required fields are present. Eligibility must still be evaluated by the deterministic EligibilityAgent."}

@mcp.tool()
def get_request_status(request_id: str) -> dict:
    """Read the status and basic details of one request from the existing SQLite tasks table."""
    try:
        with connect_db() as conn:
            row = conn.execute(
                "SELECT id, employee, request, state, status, created FROM tasks WHERE id = ?",
                (request_id,)
            ).fetchone()
        return dict(row) if row else {"found": False, "request_id": request_id}
    except (FileNotFoundError, sqlite3.Error) as exc:
        return {"error": str(exc)}

@mcp.tool()
def list_pending_manager_approvals() -> dict:
    """List requests whose approval decision is pending; read-only and does not approve anything."""
    try:
        with connect_db() as conn:
            rows = conn.execute("""
                SELECT a.task_id, a.manager, a.decision, a.comments,
                       t.employee, t.request, t.status
                FROM approvals a
                LEFT JOIN tasks t ON t.id = a.task_id
                WHERE UPPER(COALESCE(a.decision, '')) = 'PENDING'
                ORDER BY a.task_id
            """).fetchall()
        return {"count": len(rows), "approvals": [dict(row) for row in rows]}
    except (FileNotFoundError, sqlite3.Error) as exc:
        return {"error": str(exc), "hint": "Confirm HR_AGENT_DB and the approvals/tasks table schema."}

if __name__ == "__main__":
    # Local MCP client launches this server over STDIO.
    mcp.run(transport="stdio")
