"""Transparent, offline scoring for user-supplied freelance project briefs."""
import json
import re
import sys
from pathlib import Path

INTENT_HIGH = (
    "looking for a developer", "need a developer", "hire a developer", "hiring a developer", "hiring a python developer",
    "freelancer needed", "looking for an agency", "paid project",
    "need help building", "contractor needed", "seeking a developer",
)
INTENT_MEDIUM = ("looking for someone", "need help", "can anyone build", "hiring")
NEED_TERMS = ("build", "develop", "create", "integrate", "automate", "migrate",
              "fix", "implement", "design", "analyze", "deploy", "maintain", "automation", "integration", "built")
BUDGET_TERMS = ("budget", "paid", "paying", "rate", "compensation", "stipend")
URGENCY_TERMS = ("urgent", "asap", "immediately", "this week", "next week",
                 "deadline", "by tomorrow", "by monday", "by friday")
AUTHORITY_TERMS = ("founder", "owner", "ceo", "decision maker", "hiring manager",
                   "product lead", "team lead", "head of")
NEGATIVE_TERMS = ("just curious", "learning", "student project", "homework",
                  "i built", "i made", "my project", "showcase", "unpaid", "free work")
STOP_WORDS = {"the", "and", "for", "with", "from", "that", "this", "your",
              "you", "our", "are", "can", "will", "need", "help", "looking",
              "someone", "want", "have", "has", "who", "what", "how", "into"}
SHORT_TECH_TERMS = {"ai", "ml", "ui", "ux", "mcp", "rag", "qa", "llm"}


def _tokens(value: str) -> set[str]:
    words = re.findall(r"[a-z0-9+#.]+", value.lower())
    return {w for w in words if (len(w) >= 3 or w in SHORT_TECH_TERMS) and w not in STOP_WORDS}


def _matches(text: str, phrases: tuple[str, ...]) -> list[str]:
    return [phrase for phrase in phrases if phrase in text]


def _has_budget_amount(text: str) -> bool:
    return bool(re.search(
        r"(?:₹|\$|\bINR\b|\bUSD\b)\s?\d[\d,]*(?:\.\d+)?|"
        r"\d[\d,]*(?:\.\d+)?\s?(?:INR|USD|rupees|dollars)\b",
        text, re.IGNORECASE
    ))


def rank(payload):
    """Accept {profile:{services:[]}, briefs:[]} or a legacy briefs array."""
    if isinstance(payload, list):
        profile, briefs = {}, payload
    elif isinstance(payload, dict):
        profile = payload.get("profile", {})
        briefs = payload.get("briefs")
    else:
        raise ValueError("Expected an object with profile and briefs, or a briefs array")

    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    services = profile.get("services", [])
    if not isinstance(services, list) or any(not isinstance(x, str) for x in services):
        raise ValueError("profile.services must be an array of text values")
    if not isinstance(briefs, list) or len(briefs) > 500:
        raise ValueError("Expected an array of up to 500 briefs")

    profile_tokens = set().union(*(_tokens(s) for s in services)) if services else set()
    seen = {}
    results = []

    for index, row in enumerate(briefs, 1):
        if not isinstance(row, dict) or not isinstance(row.get("title"), str) or not row["title"].strip():
            raise ValueError(f"Brief {index} requires a nonempty title")
        body = row.get("body", "")
        if not isinstance(body, str):
            raise ValueError(f"Brief {index} body must be text")
        source_url = row.get("source_url", "")
        if source_url and not isinstance(source_url, str):
            raise ValueError(f"Brief {index} source_url must be text")

        text = f"{row['title']} {body}".lower()
        key = " ".join(text.split())
        if key in seen:
            seen[key]["duplicates"].append(index)
            continue

        intent_high = _matches(text, INTENT_HIGH)
        intent_medium = _matches(text, INTENT_MEDIUM)
        need = _matches(text, NEED_TERMS)
        budget_terms = _matches(text, BUDGET_TERMS)
        has_amount = _has_budget_amount(text)
        urgency = _matches(text, URGENCY_TERMS)
        authority = _matches(text, AUTHORITY_TERMS)
        negative = _matches(text, NEGATIVE_TERMS)
        brief_tokens = _tokens(text)
        matched_tokens = sorted(profile_tokens & brief_tokens)
        fit = round(20 * len(matched_tokens) / len(profile_tokens)) if profile_tokens else 0

        intent_score = min(25, 25 if intent_high else (15 if intent_medium else 0))
        need_score = min(20, len(set(need)) * 4)
        budget_score = 15 if has_amount else (4 if budget_terms else 0)
        urgency_score = min(10, 10 if urgency else 0)
        authority_score = min(10, 10 if authority else 0)
        penalty = min(45, len(negative) * 15)
        total = max(0, min(100, intent_score + need_score + budget_score
                           + urgency_score + authority_score + fit - penalty))

        evidence = {
            "buyer_intent": intent_high or intent_medium,
            "delivery_need": need,
            "budget": (["numeric budget or compensation found"] if has_amount else budget_terms),
            "timing": urgency,
            "authority": authority,
            "service_fit": matched_tokens,
            "negative": negative,
        }
        missing = []
        if not has_amount:
            missing.append("budget")
        if not urgency:
            missing.append("timeline")
        if not authority:
            missing.append("decision-maker")
        risks = list(negative)
        if not profile_tokens:
            risks.append("service profile not supplied; fit score is zero")
        if not intent_high and not intent_medium:
            risks.append("no explicit buyer-intent phrase detected")

        result = {
            "row": index,
            "title": row["title"].strip(),
            "score": total,
            "breakdown": {
                "buyer_intent": intent_score,
                "delivery_need": need_score,
                "budget": budget_score,
                "timing": urgency_score,
                "authority": authority_score,
                "service_fit": fit,
                "negative_penalty": penalty,
            },
            "evidence": evidence,
            "matched_services": matched_tokens,
            "missing_information": missing,
            "risks": risks,
            "source_url": source_url,
            "duplicates": [],
        }
        seen[key] = result
        results.append(result)

    return sorted(results, key=lambda item: (-item["score"], item["row"]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/rank.py input.json")
    try:
        source = Path(sys.argv[1])
        if source.stat().st_size > 2_000_000:
            sys.exit("Input must be at most 2 MB")
        print(json.dumps(rank(json.loads(source.read_text(encoding="utf-8"))), indent=2))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        sys.exit(str(exc))
