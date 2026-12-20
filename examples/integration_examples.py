from hr_m8.guardrails import detect_prompt_injection, redact_pii
from hr_m8.rbac import check_permission, can_read_employee_record
from hr_m8.audit import log_event

def inspect_incoming_message(message):
    risk = detect_prompt_injection(message)
    if risk["flagged"]:
        return {"accepted": False, "reason": "Potential instruction override or data-exfiltration request", "risk": risk}
    return {"accepted": True, "message": message, "risk": risk}

def authorize_employee_balance(role, authenticated_employee_id, target_employee_id):
    check_permission(role, "balance:read_own")
    if not can_read_employee_record(role, authenticated_employee_id, target_employee_id):
        raise PermissionError("You cannot access this employee record.")
    # Call the existing balance service only after authorization.
    return {"authorized": True, "employee_id": target_employee_id}

def record_manager_decision_attempt(db_path, authenticated_manager_id, role, request_id, decision):
    check_permission(role, "approval:decide")
    if decision not in {"APPROVED", "REJECTED"}:
        raise ValueError("Decision must be APPROVED or REJECTED.")
    # Before the real approval service, verify manager-to-request assignment in trusted DB.
    log_event(db_path, authenticated_manager_id, role, "APPROVAL_DECISION_ATTEMPT",
              "HR_REQUEST", request_id, "AUTHORIZED_FOR_NEXT_CHECK", {"decision": decision})
    return {"authorized": True, "next_step": "verify manager assignment and call existing approval service"}

def text_safe_for_log(text):
    return redact_pii(text)
