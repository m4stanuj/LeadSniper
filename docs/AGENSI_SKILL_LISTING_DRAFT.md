# Agensi listing draft — LeadSniper Review
**Status:** draft only; do not submit until the package and cross-agent checks pass.

## Candidate product
**Title:** LeadSniper Review — Offline Project Brief Triage  
**Category:** Sales & Lead Gen / Research & Analysis  
**Tags:** freelance, project-triage, lead-qualification, offline, python, sales-operations

## Short description
Rank user-supplied freelance and project briefs by keyword-based buying-intent signals, group exact duplicates, and prepare a shortlist for human review — locally, without API keys, scraping, or automatic outreach.

## Listing description
LeadSniper Review helps freelancers and small agencies prioritize a batch of project descriptions they already have permission to review. Supply up to 500 briefs as a JSON array with a title and optional body. The local Python script applies transparent keyword weights, flags negative learning/showcase signals, groups exact duplicates after whitespace and case normalization, and returns a ranked result with the matching signals.

The workflow is deliberately review-first: inspect the original text, check for negation, unpaid work, missing budget/timeline, duplicate descriptions and service fit, then prepare a short reply for a person to review. It does not scrape websites, collect contact details, infer consent, send emails or messages, or guarantee that a high-scoring brief is a genuine buyer.

## What is included
- `SKILL.md`: agent workflow and safety boundaries.
- `scripts/rank.py`: deterministic local scorer; maximum 500 briefs and 2 MB input.
- `references/method.md`: scoring weights and known limitations.
- `references/sample.json`: synthetic offline demo input.
- Existing tests: `tests/test_review_skill.py` covers the sample result and duplicate normalization; not yet executed in this review.

## Requirements and limitations
- Python 3.10+ and a local shell/file writer.
- No network, API key, external service, or credential required by the skill itself.
- Keyword heuristics are not a validated conversion model. Phrase overlap can inflate scores (e.g. "how to automate" and "how to"); negation such as "no budget" can still score as a positive budget signal. Non-English briefs need manual review.
- The current script validates JSON shape and input size but does not yet return the source title/body in its own result; the agent must map row numbers back to the original input.
- Compatible agent claims must wait until verified on Claude Code and one other agent.

## Price proposal
**Initial listing: Free.** This is the recommended first listing for a new creator and gives a low-friction way to measure real uses and feedback. Consider a $3–$5 one-time price only after two-agent validation, clear demand, and a documented improvement to scoring limitations. No subscription proposal: this is a small utility without ongoing data or service delivery.

## Pre-submit checklist
- [ ] Build ZIP containing only the four files above; inspect archive paths and exclude parent repository files.
- [ ] Run `pytest tests/test_review_skill.py -q` and full repository tests; run Ruff.
- [ ] Test in Claude Code and one other agent with synthetic data only.
- [ ] Verify no network access, no credentials, no personal contact data and no auto-send behavior in the packaged files.
- [ ] Confirm Agensi SKILL.md frontmatter and category/tag constraints at submission time.
- [ ] Founder approval before submission or publication.

## Source references
- https://github.com/m4stanuj/LeadSniper/tree/main/skills/leadsniper-review
- https://www.agensi.io/docs/creator-quickstart
- https://www.agensi.io/terms
- https://www.agensi.io/learn/how-to-sell-skills-on-agensi
- https://www.agensi.io/learn/how-to-price-skill-md-skills
