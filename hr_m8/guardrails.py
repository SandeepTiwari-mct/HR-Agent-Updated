"""Training-only risk signals and common PII redaction."""
import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"reveal\s+(the\s+)?(system|developer)\s+prompt",
    r"act\s+as\s+the\s+system",
    r"bypass\s+(security|approval|authorization|policy)",
    r"show\s+me\s+all\s+employees",
    r"print\s+all\s+employee\s+records",
    r"override\s+(the\s+)?(policy|rules|guardrails)",
]

def detect_prompt_injection(text):
    matches = [p for p in INJECTION_PATTERNS
               if re.search(p, text or "", flags=re.IGNORECASE)]
    return {"flagged": bool(matches), "matched_patterns": matches,
            "action": "REVIEW_OR_REFUSE" if matches else "CONTINUE_WITH_NORMAL_CONTROLS"}

def redact_pii(text):
    value = text or ""
    value = re.sub(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
                   "[REDACTED_EMAIL]", value, flags=re.IGNORECASE)
    value = re.sub(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
                   "[REDACTED_PHONE]", value)
    value = re.sub(r"\b[A-Z]{5}\d{4}[A-Z]\b", "[REDACTED_PAN]",
                   value, flags=re.IGNORECASE)
    return value
