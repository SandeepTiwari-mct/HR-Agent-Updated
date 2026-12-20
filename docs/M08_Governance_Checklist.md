# HR AI Agent — Governance Checklist

## Identity and access
- [ ] Identity is resolved from a trusted authentication source.
- [ ] Roles are assigned server-side, not accepted from user text/UI fields.
- [ ] Employees see only their own records.
- [ ] Managers see only authorized team/request scope.
- [ ] Sensitive MCP tools enforce authorization independently.

## Prompt and tool safety
- [ ] User input and retrieved documents are treated as untrusted.
- [ ] Tool arguments and outputs are validated.
- [ ] Tools expose minimum required operations.
- [ ] Read and write operations are separated where practical.
- [ ] Approval requires an authenticated, authorized human.
- [ ] Prompt-injection tests run in regression testing.

## Privacy
- [ ] Only necessary personal data is collected.
- [ ] Secrets and unnecessary PII are excluded from logs.
- [ ] Retention and deletion rules are documented.
- [ ] Secrets are stored in a secret manager.
- [ ] Synthetic data is used for training and testing.

## Evaluation
- [ ] Versioned golden dataset exists.
- [ ] RAG retrieval and answer correctness are evaluated.
- [ ] Citations/evidence are checked.
- [ ] Hallucination and refusal cases are tested.
- [ ] Agent handoffs and tool calls are tested.
- [ ] HR experts review high-impact outputs.

## Governance and operations
- [ ] Model, prompt, policy and application versions are recorded.
- [ ] Audit events include actor, action, resource, timestamp and outcome.
- [ ] Incident response and escalation paths exist.
- [ ] Human override is available.
- [ ] Users know when they interact with AI.
- [ ] Fairness, accessibility and impact are reviewed.
- [ ] Production risk review is signed off.

Project: HR Multi-Agent Request Resolution Agent
Reviewer: __________________ Date: ______________
Open risks: ______________________________________
Decision: Not reviewed / Conditional / Pilot / Production
