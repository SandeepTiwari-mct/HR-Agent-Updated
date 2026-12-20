import json,streamlit as st
from hr_agent.db import init,get_tasks,get_runs,get_events,get_audit,approve
from hr_agent.workflow import process_request
from ontology.ontology_service import HROntologyService
from hr_m8.rbac import AuthorizationError, check_permission, can_read_employee_record
from hr_m8.evaluation import evaluate_answer
import asyncio, os, sys
from pathlib import Path
init(); st.set_page_config(page_title="HR Multi-Agent + Ontology + MCP",layout="wide")
st.sidebar.subheader("Module 8 — Security Demo")
demo_role = st.sidebar.selectbox("Simulated application role", ["EMPLOYEE", "MANAGER"], key="m8_demo_role")
demo_actor_id = st.sidebar.text_input("Simulated actor ID", "EMP001", key="m8_demo_actor")
st.sidebar.warning("Training simulation only. Production roles must come from trusted authentication.")
st.title("HR Policy Request Resolution — Multi-Agent + Ontology + MCP")
st.caption("Single Streamlit training application | Multi-agent workflow + HR Ontology + read-only MCP tools | OpenAI + Python + SQLite")
t1,t2,t3,t4,t5,t6=st.tabs(["Employee Request","Manager Approval","Agent Handoffs & Shared State","Operations","Ontology Explorer","MCP Tools"])
with t1:
    with st.form("request"):
        emp=st.selectbox("Employee",["EMP001","EMP002","EMP003"])
        txt=st.text_area("Describe request","I want annual leave for 3 days from 2026-12-10 to 2026-12-12.")
        ok=st.checkbox("I confirm submission if eligible")
        go=st.form_submit_button("Run specialist-agent workflow")
    if go:
        if not can_read_employee_record(demo_role, demo_actor_id, emp):
            st.error("Access denied: this role cannot read the selected employee record.")
        else:
            s = process_request(emp, txt, ok)
            st.write("Module 8 input-security result")
            st.json(s.get("security_controls", {"prompt_injection_flagged": s.get("status") == "BLOCKED_SECURITY_REVIEW"}))
            if s.get("status") == "BLOCKED_SECURITY_REVIEW":
                st.error("Request blocked by the input security screen.")
            else:
                st.success(s["status"])
            st.json(s)
with t2:
    pending = []
    for task in get_tasks():
        state = json.loads(task["state"])
        if state.get("status") == "PENDING_MANAGER_APPROVAL":
            pending.append((task, state))

    if not pending:
        st.info("No pending approvals.")

    for idx, (task, state) in enumerate(pending):
        request_id = str(task["id"])
        # Include the loop index as well as request ID so every widget key is unique,
        # even if duplicate task rows are present in the database.
        widget_suffix = f"{idx}_{request_id}"
        with st.expander(f'{request_id} | {task["employee"]}'):
            st.json({
                "request": state.get("request_text"),
                "eligibility": state.get("eligibility"),
                "policy": state.get("policy"),
            })
            comment = st.text_input("Comments", key=f"m8_comment_{widget_suffix}")
            approve_col, reject_col = st.columns(2)

            if approve_col.button("Approve", key=f"m8_approve_{widget_suffix}"):
                try:
                    check_permission(demo_role, "approval:decide")
                except AuthorizationError:
                    st.error("Access denied: manager permission is required.")
                else:
                    approve(request_id, demo_actor_id, "APPROVED", comment)
                    st.rerun()

            if reject_col.button("Reject", key=f"m8_reject_{widget_suffix}"):
                try:
                    check_permission(demo_role, "approval:decide")
                except AuthorizationError:
                    st.error("Access denied: manager permission is required.")
                else:
                    approve(request_id, demo_actor_id, "REJECTED", comment)
                    st.rerun()
with t3:
    rows=get_tasks(); ids=[r["id"] for r in rows]
    rid=st.selectbox("Request",ids) if ids else None
    if rid:
        row=next(r for r in rows if r["id"]==rid)
        st.subheader("Shared state — source of truth"); st.json(json.loads(row["state"]))
        st.subheader("Agent handoff log")
        for a in get_runs(rid):
            with st.expander(a["agent"]):
                st.write("Limited task-specific input"); st.code(a["input_json"])
                st.write("Structured output"); st.json(json.loads(a["output_json"]))
        st.info("Each agent receives a limited task payload. Full chat histories are not broadcast to all agents.")
with t4:
    st.subheader("Queue / events"); st.dataframe(get_events(),use_container_width=True)
    if st.button("Run one queued event"):
        from hr_agent.worker import run_once
        st.json(run_once())
    st.subheader("Audit trail"); st.dataframe(get_audit(),use_container_width=True)

    st.divider()
    st.subheader("Module 8 — Response Evaluation")
    sample_answer = st.text_area(
        "Paste an HR agent response to evaluate",
        "Your annual leave request is eligible, but manager approval is required.",
        key="m8_eval_answer",
    )
    required_terms_text = st.text_input(
        "Required phrases (separate with commas)",
        "annual leave, manager approval",
        key="m8_eval_required",
    )
    if st.button("Evaluate response", key="m8_eval_run"):
        required_terms = [
            item.strip() for item in required_terms_text.split(",") if item.strip()
        ]
        evaluation = evaluate_answer(sample_answer, required_terms)
        st.json(evaluation)
        if evaluation.get("passed"):
            st.success("Required phrase coverage passed.")
        else:
            st.warning("Evaluation failed. Review the missing required phrases.")


with t5:
    st.subheader("HR Ontology Explorer")
    st.write("Explore the shared meaning of HR concepts, their attributes and relationships. This teaching implementation is a lightweight Python ontology, not a formal RDF/OWL knowledge graph.")
    ontology_service = HROntologyService()
    concepts = ontology_service.list_concepts()
    selected = st.selectbox("Select an HR concept", concepts)
    st.json({"concept": selected, **ontology_service.describe_concept(selected)})
    st.subheader("Relationship view")
    st.json(ontology_service.get_relationships(selected))
    st.subheader("Business-term normalization")
    term = st.text_input("Try a business phrase", "vacation")
    if term:
        normalized = ontology_service.normalize_term(term)
        if normalized:
            st.success(f"'{term}' maps to ontology concept: {normalized}")
            st.json(ontology_service.describe_concept(normalized))
        else:
            st.info("No synonym mapping is defined for this phrase yet.")
    with st.expander("View complete HR ontology"):
        st.json(ontology_service.get_ontology())

with t6:
    st.subheader("MCP Tool Explorer")
    st.write("This page launches the local read-only MCP server over STDIO, discovers its tools, and invokes selected tools. MCP tools do not approve or reject employee requests.")
    st.warning("MCP server tools are read-only. Manager decisions remain in the Manager Approval tab.")

    async def invoke_mcp(tool_name, arguments=None):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        root = str(Path(__file__).resolve().parent)
        env = os.environ.copy()
        env["HR_AGENT_ROOT"] = root
        env["HR_AGENT_POLICIES"] = str(Path(root) / "policies")
        # Use the same database path as the HR application.
        from hr_agent.config import DB_PATH
        env["HR_AGENT_DB"] = str(DB_PATH)
        params = StdioServerParameters(command=sys.executable, args=["-m", "mcp_server.server"], env=env)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                if tool_name == "__list__":
                    result = await session.list_tools()
                    return [{"name": x.name, "description": x.description, "inputSchema": x.inputSchema} for x in result.tools]
                result = await session.call_tool(tool_name, arguments or {})
                out = []
                for item in result.content:
                    if hasattr(item, "text"):
                        out.append(item.text)
                return {"isError": result.isError, "content": out}

    try:
        if st.button("Discover MCP tools", key="mcp_discover"):
            st.session_state["mcp_tools"] = asyncio.run(invoke_mcp("__list__"))
        if st.session_state.get("mcp_tools"):
            st.dataframe([{"Tool": x["name"], "Description": x.get("description", "")} for x in st.session_state["mcp_tools"]], use_container_width=True)
        tool = st.selectbox("Choose an MCP tool", [
            "describe_hr_concept", "get_hr_ontology", "get_hr_policy",
            "validate_leave_request", "get_request_status", "list_pending_manager_approvals"
        ])
        args = {}
        if tool == "describe_hr_concept":
            args["concept"] = st.selectbox("Concept", HROntologyService().list_concepts(), key="mcp_concept")
        elif tool == "get_hr_policy":
            args["policy_name"] = st.selectbox("Policy", ["Annual_Leave_Policy", "Attendance_Policy", "Remote_Work_Policy"], key="mcp_policy")
        elif tool == "validate_leave_request":
            c1,c2 = st.columns(2)
            args["employee_id"] = c1.text_input("Employee ID", "EMP001", key="mcp_emp")
            args["start_date"] = c1.text_input("Start date (YYYY-MM-DD)", "2026-12-10", key="mcp_start")
            args["end_date"] = c2.text_input("End date (YYYY-MM-DD)", "2026-12-12", key="mcp_end")
            args["requested_days"] = c2.number_input("Requested days", min_value=1, value=3, key="mcp_days")
        elif tool == "get_request_status":
            known_ids = [r["id"] for r in get_tasks()]
            args["request_id"] = st.selectbox("Existing request ID", known_ids, key="mcp_rid") if known_ids else st.text_input("Request ID", key="mcp_rid_text")
        if st.button("Call MCP tool", type="primary", key="mcp_call"):
            with st.spinner("Connecting to MCP server and invoking tool..."):
                result = asyncio.run(invoke_mcp(tool, args))
            st.subheader("MCP tool response")
            st.json(result)
    except Exception as exc:
        st.error(f"MCP invocation failed: {exc}")
        st.info("Confirm that the MCP dependency is installed in this project's active virtual environment: python -m pip install -r requirements.txt")
