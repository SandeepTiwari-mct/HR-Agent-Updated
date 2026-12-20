"""Illustrative server-side RBAC checks. Identity must be trusted and resolved elsewhere."""
ROLE_PERMISSIONS = {
    "EMPLOYEE": {"policy:read", "request:create", "request:read_own", "balance:read_own"},
    "MANAGER": {"policy:read", "request:read_team", "approval:read_pending", "approval:decide"},
    "HR_ADMIN": {"policy:read", "request:read_all", "balance:read_all",
                 "approval:read_all", "approval:decide", "audit:read"},
}

class AuthorizationError(PermissionError):
    pass

def check_permission(role, permission):
    role = (role or "").upper()
    if permission not in ROLE_PERMISSIONS.get(role, set()):
        raise AuthorizationError(f"Role {role or 'UNKNOWN'} is not authorized for {permission}")
    return True

def can_read_employee_record(role, requester_id, target_id, is_manager_of_target=False):
    role = (role or "").upper()
    if role == "HR_ADMIN":
        return True
    if role == "EMPLOYEE":
        return requester_id == target_id
    if role == "MANAGER":
        return requester_id == target_id or is_manager_of_target
    return False
