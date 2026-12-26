# LeadSniper Review

Offline, explainable triage for freelance project briefs you already have.

## What it does
- Scores up to 500 user-supplied briefs against your service profile.
- Shows a transparent 100-point breakdown for buyer intent, delivery need, budget, timing, decision authority and service fit.
- Groups exact duplicate briefs and flags missing information and negative signals.
- Helps prepare a human-reviewed shortlist and an unsent reply draft.

## Run
Requires Python 3.10+ and a local agent environment with file-write and shell permissions.

```bash
python scripts/rank.py references/sample.json
```

Input schema: see `references/sample.json`. Scoring details and limitations: `references/method.md`.

## Privacy and safety
The script uses only the Python standard library and makes no network requests. It never follows source URLs, scrapes contact details, uploads input, or sends messages. Do not include names, emails, phone numbers or sensitive personal information. The score is a heuristic, not a buyer-verification result.
