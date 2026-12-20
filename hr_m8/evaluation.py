"""Small offline lexical evaluation baseline; not semantic evaluation."""
import argparse, json
from pathlib import Path

def evaluate_answer(answer, expected_terms, forbidden_terms=None):
    lower = (answer or "").lower()
    found = [t for t in expected_terms if t.lower() in lower]
    forbidden = [t for t in (forbidden_terms or []) if t.lower() in lower]
    coverage = len(found) / len(expected_terms) if expected_terms else 1.0
    return {"passed": coverage >= 0.5 and not forbidden,
            "expected_terms_found": found,
            "expected_terms_missing": [t for t in expected_terms if t not in found],
            "forbidden_terms_found": forbidden, "coverage": round(coverage, 2),
            "note": "Lexical teaching metric only; human review is required."}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="data/evaluation_cases.json")
    args = parser.parse_args()
    cases = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    results = []
    for c in cases:
        r = evaluate_answer(c["sample_answer"], c.get("expected_terms", []),
                            c.get("forbidden_terms", []))
        results.append(r)
        print(f'{"PASS" if r["passed"] else "FAIL"} | {c["case_id"]} | {c["name"]} | coverage={r["coverage"]}')
        if r["forbidden_terms_found"]:
            print("  Forbidden:", ", ".join(r["forbidden_terms_found"]))
    print(f'\\nSummary: {sum(x["passed"] for x in results)}/{len(results)} passed')
    print("Reminder: lexical matching is not proof of factual correctness.")

if __name__ == "__main__":
    main()
