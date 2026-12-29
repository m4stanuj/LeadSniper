# LeadSniper — commercial readiness review
**Review date:** 2026-12-29  
**Scope:** read-only review of `main`; this document is a proposal on `commercial-readiness/privacy-review-2026-12-29`. No release, listing, external contact, or production change has been made.

## Executive decision
**Not ready for commercial listing or customer deployment.** The repository is owned by `m4stanuj` (GitHub reports admin/maintain/push permissions) and includes an MIT license attributed to Mast Anuj (2026). The current implementation has useful offline scoring/export and a static demo, but it also contains personal-email extraction from GitHub profiles/public commit events and a bulk SMTP cold-email campaign runner. Those are material privacy, platform-policy, consent, abuse, and marketplace-review risks. Keep the product offline/review-first until these are removed or redesigned behind explicit, narrowly scoped, user-authorized workflows.

## Verified repository facts
- Repository: https://github.com/m4stanuj/LeadSniper — public; default branch `main`; GitHub connected account has admin, maintain, push permissions.
- License: root `LICENSE` says MIT and names Mast Anuj (m4stanuj), copyright 2026.
- README: describes public/authorized source collection, scoring, human review, JSON/CSV export; links a GIF and a static `index.html` demo; install uses `pip install -e .[dev]`; tests command is `pytest tests/ -v`.
- Packaging: `pyproject.toml` declares package `leadsniper` v2.1.0, Python `>=3.9`, setuptools, dependencies including requests, BeautifulSoup, dotenv, OpenAI, ChromaDB, PRAW and Groq; dev extras include pytest, Ruff, Flake8, Black and mypy. README badges say Python 3.10+ and CI matrix is 3.10/3.11: reconcile the supported-version contract.
- CI: `.github/workflows/ci.yml` runs Ruff and pytest on Python 3.10/3.11 for pushes to main/develop and PRs to main. Four test files were enumerated (`test_scraper.py`, `test_leadsniper.py`, `test_review_skill.py`, `test_email_engine.py`); they were not executed in this review. The scraper tests explicitly assert extraction of a non-noreply email from public GitHub commit events, and the email-engine tests exercise SMTP send behavior. A CI workflow definition is not evidence of a passing run.
- `leadsniper.py`: includes Reddit API and no-auth JSON scraping, intent scoring, template/LLM pitches, export, and optional M4ST/Groq integration.
- `github_lead_scraper.py`: reads GitHub public user profiles and public push-event commit metadata and returns non-noreply email addresses as leads.
- `cold_email_engine.py`: connects to Gmail SMTP using credentials from environment variables and can send up to 50 campaign emails with a configurable delay (default 5 seconds), with campaign logs. README says no sends without explicit user action, but this script implements bulk sends directly.

## Release blockers and required controls
1. **Personal data minimization:** remove email harvesting from GitHub profiles/commit events. Do not infer that a public commit email is a business contact or consent to marketing. Prefer organization-owned contact pages, opt-in form submissions, or user-supplied CRM records with documented lawful basis.
2. **Source compliance:** remove the unauthenticated Reddit JSON scraping fallback. Use only source APIs and permitted data access; record source, retrieval time, terms/policy basis, and retention. Add per-source rate limits and stop on 401/403/429 or policy notices.
3. **Outreach boundary:** exclude SMTP send/campaign execution from the marketplace package. If an export is needed, export only user-reviewed, minimized business context and no personal email by default. No auto-DM, auto-email, bulk send, or generated contact harvesting.
4. **Review-first guarantees:** make human approval a hard product boundary, not just a README note. Require explicit user action for each export; show source and score explanation; preserve opt-out/suppression lists without re-importing suppressed contacts.
5. **Secrets and network safety:** audit all scripts for credential access, outbound network destinations, environment harvesting, subprocess/shell use, and logging. Never include tokens, raw environment values, or unnecessary personal data in exports or logs.
6. **Scoring quality:** current keyword scoring can stack overlapping phrases and saturate at 100; add calibrated tests, evidence citations, false-positive examples, recency decay, and an explicit “insufficient evidence” state. Do not market it as predictive or guaranteed conversion.
7. **Packaging/tests:** enumerate test files; run full pytest and Ruff on Python 3.10 and 3.11; add tests for no network in offline mode, safe exports, malformed input, dedup collisions, rate-limit handling, source provenance, and prevention of unintended sends. Pin or bound dependencies and generate reproducible build artifacts/SBOM.
8. **Docs/demo:** demo should use synthetic records only; verify no real personal data, tokens, or external requests. Add threat model, data-flow diagram, deletion/retention behavior, source policy matrix, support matrix, changelog, install/uninstall instructions, and explicit non-affiliation statement for each source/platform.
9. **License/provenance:** MIT license is present, but verify authorship and third-party asset/dependency licenses, including GIF/dashboard assets and copied code. Add attribution and dependency license report before distribution.

## Agensi marketplace requirements (verified public docs)
- Creator quickstart: free listings can be submitted without paid payout setup; paid skills require an enabled payout route. Creator Mode/profile and a ZIP containing a valid `SKILL.md` are part of submission. New skills are security-scanned and manually reviewed.
- Agensi terms describe an eight-point scan: file structure, file type, dangerous command patterns, secrets, environment-variable harvesting, network access, obfuscation, and prompt injection.
- Public creator docs say listings are free and non-exclusive; creators keep 70% of each sale (Stripe fees apply). Paid listings require payout onboarding; do not begin KYC/payout setup without explicit approval.
- Pricing guidance: single-purpose skills commonly $3–$9; multi-file comprehensive skills $12–$25; a new creator is advised to publish one or two free skills first. These are marketplace suggestions, not guaranteed demand or revenue.
- References: https://www.agensi.io/docs/creator-quickstart  
  https://www.agensi.io/terms  
  https://www.agensi.io/learn/how-to-price-skill-md-skills  
  https://www.agensi.io/learn/how-to-sell-skills-on-agensi

## Best Agensi candidate: existing review-only skill
The repository already contains `skills/leadsniper-review/SKILL.md`, a much safer and narrower candidate than the broader application. It accepts user-supplied project briefs (up to 500), excludes names/email/private identifiers, uses a local Python 3.10+ scorer, requires manual review, drafts but never sends replies, and explicitly prohibits scraping contact information, uploading briefs, or sending outreach. Its package files are `SKILL.md`, `scripts/rank.py`, `references/method.md`, and synthetic `references/sample.json`.

**Known limitations:** keyword heuristics are not validated for conversion; phrase overlap and negation can inflate scores (e.g. “no budget” may still match “budget”); non-English briefs need manual review; result rows must be mapped back to original input. Existing tests include `tests/test_review_skill.py`, but were not run. Cross-agent compatibility is not yet verified.

A focused Agensi listing draft is saved at `docs/AGENSI_SKILL_LISTING_DRAFT.md` on this branch. Recommendation: free first, then consider $3–$5 one-time only after tests, Claude Code + one other agent validation, and real usage feedback. Do not list the broader LeadSniper app as-is: its legacy collection and SMTP modules have separate privacy/consent blockers.

## Founder reply status
A reply draft has been saved in Gmail to Samuel Rose's Dec 26 welcome thread. It accurately says the $0.99 API credit has not yet been used, asks for the current creator checklist/API sandbox guidance, and does not claim test results. It has not been sent.

## Acceptance gates before submission
- [ ] Remove/disable email harvesting and bulk-send paths from the product distribution.
- [ ] Replace unauthenticated scraping with approved source integrations and policy documentation.
- [ ] Confirm all included scripts and demo assets are safe and licensed.
- [ ] Enumerate and pass full tests + Ruff on Python 3.10 and 3.11.
- [ ] Build and inspect wheel/sdist; install in a clean environment.
- [ ] Package a valid SKILL.md ZIP and test with Claude Code plus one other agent.
- [ ] Complete Agensi automated security scan and human review.
- [ ] Obtain founder approval before any listing, pricing commitment, payout/KYC, or external publication.
