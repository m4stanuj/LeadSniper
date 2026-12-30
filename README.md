# LeadSniper

[![CI Pipeline](https://github.com/m4stanuj/LeadSniper/actions/workflows/ci.yml/badge.svg)](https://github.com/m4stanuj/LeadSniper/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

LeadSniper is an experimental B2B project-research workspace. It contains a small, offline, review-first skill alongside older collection and outreach experiments. These are separate components and must not be treated as one marketplace-ready product.

## Agensi skill candidate

The standalone candidate is [skills/leadsniper-review](skills/leadsniper-review/):

- Accepts user-supplied project briefs (up to 500 rows); it does not discover or scrape contacts.
- Runs local keyword scoring and exact-text deduplication without network access, API keys or credentials.
- Returns row-level signals and limitations for human review.
- Can prepare a reply draft from capabilities supplied by the user; it does not send messages.
- Requires the reviewer to check false positives, unpaid work, negation, duplicates and service fit.

For an Agensi submission, package only the contents of `skills/leadsniper-review/` (the `SKILL.md`, `scripts/` and `references/` directories). Do not bundle the legacy scrapers, campaign sender, environment files, credentials or real prospect data. Submission remains subject to Agensi's creator and security review; this repository does not claim approval or marketplace availability.

### Offline skill demo

From the skill directory, run:

```bash
python scripts/rank.py references/sample.json
```

The sample contains synthetic records. No live source, account or API is contacted.

## Legacy experiments — not part of the Agensi package

The repository also contains older Reddit/GitHub collection and SMTP outreach experiments, including `github_lead_scraper.py` and `cold_email_engine.py`. They are not dependencies of the offline review skill and are not included in the Agensi candidate package.

In particular, public profile or commit metadata is not consent to harvest personal email addresses, and rate limiting alone does not make unsolicited bulk outreach appropriate. Do not use these experiments for personal-contact collection or unsolicited messaging. Any future source integration must use documented, authorized access, retain source context, minimize personal data, and leave contact or purchase actions to explicit human approval.

## Core Python workspace

```bash
git clone https://github.com/m4stanuj/LeadSniper.git
cd LeadSniper
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Tests and lint

```bash
pytest tests/ -v
ruff check .
```

The CI workflow tests Python 3.10 and 3.11. A green CI run verifies the checked-in test suite, not the quality of live-source collection, legal compliance, buyer intent, or production readiness.

## Architecture (offline skill)

```mermaid
graph LR
  A[User-supplied briefs] --> B[Local validation]
  B --> C[Keyword scoring and deduplication]
  C --> D[Evidence and limitations]
  D --> E[Human review]
  E --> F[Optional reply draft]
```

## Known limitations

- Scores are heuristic keyword matches, not proof of budget, buyer intent or project legitimacy.
- Phrases can overlap; for example, "how to automate" also matches "how to".
- "No budget" can still receive a high score unless a reviewer checks the source text.
- Non-English briefs need manual review.
- Exact-text deduplication does not detect semantic duplicates.
- The skill does not verify source freshness, employer identity, payment reliability or terms.

## License

MIT. See [LICENSE](LICENSE).
