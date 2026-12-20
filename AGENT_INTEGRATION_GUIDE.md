# Integrating Ontology and MCP with the existing HR agents

## Recommended responsibilities

| Existing component | Recommended use |
|---|---|
| DomainRouterAgent / ClassifierAgent | Use shared ontology vocabulary to normalize HR request types and terms |
| PolicyAgent | Retrieve policy text through the `get_hr_policy` MCP tool |
| EligibilityAgent | Continue to evaluate eligibility using deterministic Python rules; do not delegate the decision to an LLM or ontology |
| RequestAgent | Use ontology concepts to structure request fields; optionally query request status through MCP |
| ApprovalAgent | Identify approval routing; do not approve or reject |
| OrchestratorAgent | Coordinate handoffs and preserve request ID / correlation ID |
| Manager UI | Human manager makes the final approve/reject decision |

## First integration milestone: PolicyAgent

Start by using MCP for policy retrieval only. Keep the current RAG or local policy retrieval path until the MCP path has been tested and compared.

Conceptual call:

```python
result = await mcp_session.call_tool(
    "get_hr_policy",
    {"policy_name": "Annual_Leave_Policy"}
)
```

The MCP client session is asynchronous. Do not paste this `await` call directly into a synchronous agent method. Wrap MCP calls in an async service/client or use the async orchestration pattern consistently.

## Second integration milestone: ontology service

Import the local ontology service in the existing agent code:

```python
from ontology.ontology_service import HROntologyService

ontology = HROntologyService()
concept = ontology.describe_concept("LeaveRequest")
```

Use it to standardize concept names and relationships. It is not an eligibility engine.

## Third integration milestone: read-only operations

Use MCP `get_request_status` and `list_pending_manager_approvals` for operational visibility. Keep the existing workflow and manager approval UI as the source of truth for decisions.

## Do not do these things

- Do not let MCP automatically approve or reject requests.
- Do not let ontology infer employee eligibility from incomplete facts.
- Do not replace deterministic eligibility rules with an LLM response.
- Do not expose all employee records through a broadly accessible MCP tool.
- Do not change your existing database schema just to fit this add-on.

## Database compatibility note

The status and approval tools are written for the existing demo schema described in the project:
- `tasks(id, employee, request, state, status, created)`
- `approvals(task_id, manager, decision, comments)`

If your actual schema differs, update only the SQL in `mcp_server/server.py` to match your `hr_agent/db.py` definitions. The server will not create or migrate your application database.
