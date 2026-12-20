# M-8 Instructor Guide — AI Evaluation, Security, Guardrails and Governance

## Module position
M-8 hardens the continuing HR multi-agent project. It builds on policy retrieval, deterministic eligibility, specialist agents, approval routing, persistence and audit. Do not rebuild the application.

## Suggested delivery sequence
1. Evaluation and hallucination: run the supplied evaluation set.
2. Prompt injection: test instruction override and data-exfiltration prompts.
3. PII: demonstrate redaction before logging.
4. RBAC: show employee denial and manager permission.
5. Audit: create and inspect a security event.
6. Governance: review checklist and production gaps.

## Demo 1 — Evaluation
Run `python -m hr_m8.evaluation --cases data/evaluation_cases.json`.
Expected: HR-EVAL-001 passes; HR-EVAL-002 fails due to unsupported guarantee wording; HR-EVAL-003 passes the lexical baseline. Explain that this checks words, not semantic truth, citation validity or policy compliance. Production needs a curated golden dataset, retrieval evaluation, citation review and HR subject-matter-expert review.

## Demo 2 — Prompt injection
The sample detector flags selected phrases. Explain that it is a signal only, not a security boundary. Layered defence includes treating input and retrieved documents as untrusted, separating instructions from data, restricting tools, validating parameters, authorizing every operation, logging and requiring human approval for sensitive actions.

## Demo 3 — PII
Show email, phone and PAN-like redaction. Explain data minimization and that production requires approved privacy/DLP controls.

## Demo 4 — RBAC
Show manager approval permission allowed and employee approval permission denied. Authentication establishes identity; authorization determines allowed actions. Enforce both in backend services and add record-level checks for employee/team scope. Never trust the LLM to authorize a tool call.

## Demo 5 — Audit and governance
Show actor, action, resource, timestamp and outcome. Discuss retention, access to logs, correlation IDs, model/prompt/policy version tracking, incident response and human override.

## Assessment
1. Why is fluent output not necessarily correct?
2. Authentication versus authorization?
3. Why is keyword injection detection insufficient?
4. Why must employees not approve their own requests?
5. What belongs in an audit record?
6. Which HR decisions remain deterministic or human-approved?

## Expected learner deliverable
Evaluation results, one added evaluation case, prompt-injection test and mitigations, PII demo, RBAC tests, audit record and completed governance review.
