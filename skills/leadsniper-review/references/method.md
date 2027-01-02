# Scoring method and limits

The scorer is deterministic and offline. It reads only the user-supplied title, body and service profile. It never follows source URLs or makes network requests.

## 100-point rubric

- Buyer intent: up to 25. Explicit phrases such as “looking for a developer”, “freelancer needed” or “paid project”.
- Delivery need: up to 20. Concrete verbs such as build, integrate, automate, fix or deploy.
- Budget: up to 15. A numeric currency amount receives the full component; a budget-related word without an amount receives only 4.
- Timing: up to 10. Explicit urgency or deadline language.
- Decision authority: up to 10. Explicit role phrases such as founder, owner, CEO or hiring manager.
- Service fit: up to 20. Exact token overlap between the supplied service profile and brief text.
- Negative signals: subtract 15 per phrase such as “homework”, “student project”, “unpaid” or “just curious”, capped at 45.

Scores are clamped to 0–100. Exact duplicate title/body text after lowercasing and whitespace normalization is grouped under its first row. Results sort by score descending, then original row.

## Limitations

This is a keyword heuristic, not an ML model and not a buyer-verification service. It can miss synonyms, negation, sarcasm and non-English context. A numeric budget can be fictional. A role phrase does not prove that the author controls a budget. Profile overlap is token-based, not semantic. Always inspect the original public source yourself and verify that the opportunity is still open. Do not infer missing fields or treat a score as a probability of winning work.
