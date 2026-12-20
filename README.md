# HR Policy Request Resolution — Streamlit Multi-Agent + Ontology + MCP Training Package

This is a single Streamlit training application combining the existing True Multi-Agent HR request-resolution demo with an interactive HR Ontology Explorer and an MCP Tool Explorer.

## What learners can do in the Streamlit browser app

1. **Employee Request** — submit an annual leave, attendance, or remote-work request to the multi-agent workflow.
2. **Manager Approval** — inspect pending items and record the human manager's approve/reject decision.
3. **Agent Handoffs & Shared State** — inspect specialist-agent inputs, outputs, and shared request state.
4. **Operations** — inspect queued events and audit records; run one queued event.
5. **Ontology Explorer** — browse HR concepts, attributes, relationships, and example business-term normalization.
6. **MCP Tools** — discover and invoke the local MCP server's read-only tools from Streamlit. Tools include ontology lookup, policy retrieval, basic leave-field validation, request status, and pending approval lookup.

## Architecture and teaching boundaries

- **Ontology** defines shared HR vocabulary, attributes, and relationships. This package uses a lightweight Python dictionary representation, not formal RDF/OWL.
- **MCP** exposes selected HR capabilities through a standard tool interface. The Streamlit MCP page launches the local server over STDIO and calls its tools.
- **LLM agents** classify/retrieve/explain where configured; **EligibilityAgent** remains deterministic Python.
- **ApprovalAgent** identifies routing only. MCP tools do not approve/reject. A human manager remains the final decision-maker.
- MCP tools are read-only. The Manager Approval tab is the only demo path for recording manager decisions.

## Windows PowerShell setup — one-time

Run these commands from the extracted project root (the folder containing `app.py`, `hr_agent`, `ontology`, and `mcp_server`):

```powershell
cd C:\AI-Projects\HR_Policy_Request_Resolution_True_MultiAgent
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

In `.env`, add your own OpenAI API key if you want live model calls:

```text
OPENAI_API_KEY=your_actual_api_key
OPENAI_MODEL=gpt-4o-mini
```

Save and close Notepad. Without an API key, the base HR workflow uses its documented deterministic fallback; that is not a live LLM-agent run. ChatGPT subscription access and OpenAI API billing are separate.

If PowerShell blocks activation, run this in the same PowerShell window, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Start the complete Streamlit application

```powershell
streamlit run app.py
```

No separate ontology demo, MCP client demo, or MCP server terminal is required. The MCP Tool Explorer starts its local MCP server automatically when a tool is called.

## Optional webhook service

Only if teaching the webhook/event ingress separately, open a second PowerShell window, activate the same venv, and run:

```powershell
cd C:\AI-Projects\HR_Policy_Request_Resolution_True_MultiAgent
.\venv\Scripts\Activate.ps1
uvicorn webhook_service:app --reload --port 8000
```

## Suggested learner walkthrough

1. Open **Ontology Explorer**. Select `LeaveRequest`; review its attributes and relationships. Try the phrase `vacation` in term normalization.
2. Open **MCP Tools** and click **Discover MCP tools**. Select `describe_hr_concept`, then call it. Next call `get_hr_policy` for `Annual_Leave_Policy`.
3. Call `validate_leave_request` with a valid date range. Explain that this checks required fields/date ordering only; it does not decide eligibility.
4. Use **Employee Request** to submit a sample request.
5. Inspect the agent handoffs and shared state.
6. Use **MCP Tools** to call `get_request_status` for the created request and `list_pending_manager_approvals`.
7. Use **Manager Approval** to record a manager decision. Re-run the read-only MCP status/approval tools to observe the updated state.

## Included MCP tools

- `describe_hr_concept`
- `get_hr_ontology`
- `get_hr_policy`
- `validate_leave_request`
- `get_request_status`
- `list_pending_manager_approvals`

## Files and folders

- `app.py` — single Streamlit application (six tabs)
- `hr_agent/` — existing multi-agent workflow, database, worker, and LLM integration
- `ontology/` — HR ontology and lookup service
- `mcp_server/` — read-only MCP server
- `policies/` — fictional training policies
- `tests/` — existing multi-agent tests

## Important limitations and safe-use notes

Training-only fictional employee data and policies. Balances are hard-coded (EMP001=10, EMP002=2, EMP003=0). Retrieval is simple keyword ranking, not vector embeddings. SQLite is local training storage, not production. The webhook has no sender authentication/signature verification; do not expose it publicly. Webhook events are queued; the worker invokes the multi-agent orchestrator and records completion. Retry/DLQ fields are a local teaching example, not a production distributed queue. No leave balance deduction is implemented. The ontology is a lightweight semantic model, not a formal standards-based knowledge graph. MCP endpoints are local read-only demo tools. Do not use real employee data or production HR systems without security, privacy, authorization, audit, and governance review.

## Tests

```powershell
pytest -q
```
