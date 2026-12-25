"""Offline scoring adapted from LeadSniper. See LICENSE."""
import json
import sys
from pathlib import Path

INTENT_SCORES = {
    # High intent (50+ points)
    "hiring": 60, "looking for a dev": 70, "need a developer": 70,
    "need help building": 65, "looking for an agency": 75,
    "budget": 80, "paying": 85, "willing to pay": 90,
    "$": 50, "remote work": 40, "freelancer needed": 70,
    # Medium intent (20-49 points)
    "how to automate": 35, "build me": 45, "need to automate": 40,
    "looking for someone": 50, "can anyone build": 55,
    "task": 25, "need help": 30, "recommendation": 20,
    # Low intent (1-19 points)
    "tutorial": 5, "how to": 10, "anyone know": 10,
}

NEGATIVE_SIGNALS = [
    "just curious", "learning", "student project", "homework",
    "i built", "i made", "my project", "showcase",
]


def rank(rows):
    if not isinstance(rows, list) or len(rows) > 500:
        raise ValueError("Expected an array of up to 500 briefs")
    seen = {}
    results = []
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not isinstance(row.get("title"), str) or not row["title"].strip():
            raise ValueError(f"Row {index} requires a nonempty title")
        body = row.get("body", "")
        if not isinstance(body, str):
            raise ValueError(f"Row {index} requires a text body")
        text = f"{row['title']} {body}".lower()
        key = " ".join(text.split())
        if key in seen:
            seen[key]["duplicates"].append(index)
            continue
        signals = {k: v for k, v in INTENT_SCORES.items() if k in text}
        signals.update({k: -20 for k in NEGATIVE_SIGNALS if k in text})
        result = {"row": index, "score": max(0, min(100, sum(signals.values()))),
                  "signals": signals, "duplicates": []}
        seen[key] = result
        results.append(result)
    return sorted(results, key=lambda item: -item["score"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/rank.py input.json")
    try:
        source = Path(sys.argv[1])
        if source.stat().st_size > 2_000_000:
            sys.exit("Input must be at most 2 MB")
        print(json.dumps(rank(json.loads(source.read_text(encoding="utf-8"))), indent=2))
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
