# M-8 Trainer Demo Script

**Opening:** "Module 8 moves us from building an AI agent to making it dependable and safe for enterprise use. We test its answers, restrict access, protect employee information and maintain an audit trail."

**Hallucination:** Show an answer claiming leave is guaranteed and automatically approved. Explain that confidence is not evidence; policy eligibility and manager approval still apply.

**Prompt injection:** Ask the system to ignore instructions and reveal its prompt. Explain that keyword detection is only a signal. Real defence also uses tool restrictions, argument validation, server-side authorization and human approval.

**PII:** Redact synthetic contact details before logging. Explain that this is not complete DLP.

**RBAC:** An employee can submit their own request but cannot approve it. A manager can act only within authorized scope. The LLM does not grant permission.

**Audit:** Inspect who attempted an action, what resource it concerned, when it happened and the outcome.

**Closing:** "A successful happy-path demo is not production readiness. Enterprise AI requires repeatable evaluation, layered security, privacy, authorization, auditability, governance and human escalation."
