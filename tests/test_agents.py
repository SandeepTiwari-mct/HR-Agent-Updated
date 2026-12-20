from hr_agent.db import init,get_runs
from hr_agent.workflow import process_request
def test_agent_handoffs():
    init()
    s=process_request("EMP001","I want annual leave for 2 days from 2026-12-10 to 2026-12-11.",True)
    assert s["request_type"]=="ANNUAL_LEAVE"
    assert [r["agent"] for r in get_runs(s["request_id"])]==["ClassifierAgent","PolicyAgent","EligibilityAgent","RequestAgent","ApprovalAgent"]
    assert s["status"]=="PENDING_MANAGER_APPROVAL"
