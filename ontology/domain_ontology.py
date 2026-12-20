"""
Lightweight Python representation of the HR request-resolution domain.
This is a teaching ontology representation, not RDF/OWL.
"""

HR_ONTOLOGY = {
    "Employee": {
        "description": "A person who submits an HR service request.",
        "attributes": ["employee_id", "name", "department", "manager_id"],
        "relationships": {
            "submits": "HRRequest",
            "reports_to": "Manager"
        }
    },
    "HRRequest": {
        "description": "A request submitted by an employee for an HR service.",
        "attributes": ["request_id", "request_type", "request_text", "status", "created_at"],
        "relationships": {
            "submitted_by": "Employee",
            "may_require": "EligibilityAssessment",
            "may_require_approval": "Approval"
        }
    },
    "LeaveRequest": {
        "description": "An HR request asking for a period of leave.",
        "attributes": ["start_date", "end_date", "requested_days", "leave_type"],
        "relationships": {
            "specializes": "HRRequest",
            "governed_by": "HRPolicy",
            "evaluated_by": "EligibilityAssessment"
        }
    },
    "HRPolicy": {
        "description": "An authoritative rule document governing an HR process.",
        "attributes": ["policy_name", "policy_version", "effective_date"],
        "relationships": {
            "governs": "HRRequest"
        }
    },
    "EligibilityAssessment": {
        "description": "A deterministic evaluation of request facts against policy criteria.",
        "attributes": ["assessment_id", "outcome", "reason", "evidence"],
        "relationships": {
            "assesses": "HRRequest",
            "uses": "HRPolicy"
        }
    },
    "Approval": {
        "description": "A human decision step associated with an HR request.",
        "attributes": ["approval_id", "decision", "comments", "decided_at"],
        "relationships": {
            "associated_with": "HRRequest",
            "assigned_to": "Manager"
        }
    },
    "Manager": {
        "description": "A person authorized by the business process to review an approval request.",
        "attributes": ["manager_id", "name"],
        "relationships": {
            "reviews": "Approval",
            "manages": "Employee"
        }
    },
    "PolicyEvidence": {
        "description": "A passage or source reference supporting a policy explanation.",
        "attributes": ["document_name", "section", "text", "source_reference"],
        "relationships": {
            "supports": "EligibilityAssessment"
        }
    }
}

HR_TERMS = {
    "annual leave": "LeaveRequest",
    "vacation": "LeaveRequest",
    "time off": "LeaveRequest",
    "remote work": "HRRequest",
    "work from home": "HRRequest",
    "attendance": "HRRequest",
    "manager approval": "Approval"
}
