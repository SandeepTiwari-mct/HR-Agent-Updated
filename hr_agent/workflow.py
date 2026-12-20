"""Module 8 input-security integration for the existing HR workflow.

Replace hr_agent/workflow.py with this file after backing up the original.
Prompt-injection screening and PII redaction run before specialist agents.
The existing OrchestratorAgent remains responsible for HR workflow decisions.
"""
import uuid

from .db import init, log_audit, save_state
from .agents import OrchestratorAgent
from hr_m8.guardrails import detect_prompt_injection, redact_pii


def process_request(employee, text, confirmed=False):
    init()

    # 1. Screen untrusted employee text before it reaches the agents/LLM.
    screening = detect_prompt_injection(text or "")
    if screening.get("flagged"):
        request_id = "M8-" + uuid.uuid4().hex[:10].upper()
        signals = screening.get("signals", [])
        log_audit(
            request_id,
            "M8_PROMPT_INJECTION_BLOCKED",
            {"employee_id": employee, "signals": signals},
        )
        return {
            "request_id": request_id,
            "employee_id": employee,
            "request_text": "[BLOCKED: suspicious instruction pattern]",
            "status": "BLOCKED_SECURITY_REVIEW",
            "approval_status": "NOT_STARTED",
            "security_controls": {
                "prompt_injection_flagged": True,
                "signals": signals,
                "pii_redaction_applied": False,
            },
            "next_action": "Please rephrase the request as a normal HR question. "
                           "This demo does not automatically approve or submit it.",
        }

    # 2. Redact detected PII before the request is passed to specialist agents.
    safe_text = redact_pii(text or "")
    redaction_applied = safe_text != (text or "")

    # 3. Run the original specialist-agent workflow on the screened text.
    state = OrchestratorAgent().run(employee, safe_text, confirmed)
    state["security_controls"] = {
        "prompt_injection_flagged": False,
        "signals": [],
        "pii_redaction_applied": redaction_applied,
    }

    # 4. Persist the added security metadata and record an application audit event.
    save_state(state)
    log_audit(
        state["request_id"],
        "M8_INPUT_SECURITY_CHECKED",
        {
            "employee_id": employee,
            "prompt_injection_flagged": False,
            "pii_redaction_applied": redaction_applied,
        },
    )
    return state
