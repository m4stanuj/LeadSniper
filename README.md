# LeadSniper

[![CI Pipeline](https://github.com/m4stanuj/LeadSniper/actions/workflows/ci.yml/badge.svg)](https://github.com/m4stanuj/LeadSniper/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Workflow: Review First](https://img.shields.io/badge/workflow-review--first-00FF9D.svg)]()

<div align="center">
  <img src="assets/leadsniper-pipeline-demo.gif" alt="LeadSniper Signal Collection & Review-First Scoring Pipeline" width="95%" />
</div>

LeadSniper is a B2B lead research workspace for collecting public signals, scoring prospects, reviewing context, and exporting clean lead batches.

Dashboard demo: open [`index.html`](index.html) for a static workspace with a sample lead queue, filters, workflow notes, and export preview.

## What It Does

- Collects lead candidates from public and authorized sources.
- Keeps source context attached to each lead.
- Scores prospects by fit, recency, and evidence strength.
- Supports review-first filtering before export.
- Exports reviewed batches for downstream outreach tools.

## Architecture

```mermaid
graph LR
    A[Public Sources] --> B[Lead Collector]
    B --> C[Signal Normalizer]
    C --> D[Score + Reason]
    D --> E[Review Queue]
    E --> F[JSON / CSV Export]
```

## Installation

```bash
git clone https://github.com/m4stanuj/LeadSniper.git
cd LeadSniper

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -e .[dev]
```

## Local Demo

### 1. Offline Python Quickstart Demo

Run the offline scoring, template pitch generation, and mixed-schema JSON/CSV export demo (writes to a temporary directory, no API keys required):

```bash
python demos/quickstart_demo.py
```

### 2. Static Review Dashboard

```bash
python -m http.server 8765
```

Then open:

```text
http://127.0.0.1:8765/index.html
```

## Python Scripts

| Script | Purpose |
|---|---|
| `leadsniper.py` | Full pipeline: Reddit/GitHub scanning, intent scoring (`0-100`), AI/template pitch generation, dedup, and JSON/CSV export |
| `leadsniper_fast.py` | Zero-key no-auth Reddit scanner writing `fast_leads.json` |
| `github_lead_scraper.py` | GitHub public profile metadata (no personal email harvesting) |
| `fresh_gig_scanner.py` | Targeted freelance/gig subreddit keyword scanner |
| `cold_email_engine.py` | SMTP outreach engine with AI/template personalization and rate limiting |
| `revenue_blitz.py` | Opens configured gig target URLs in browser for rapid bidding |
| `convert_leads.py` | Converts/normalizes exported lead batches |

## Security Notes

- Keep API keys in `.env`; never commit secrets.
- Use public or explicitly authorized data sources only.
- Review lead context before exporting or using a list.
- Outbound email is disabled by default. The campaign engine requires `M4ST_ENABLE_OUTBOUND_EMAIL=true`, explicit per-row `outreach_consent=true` and non-empty `consent_evidence`; rows marked `do_not_contact` are excluded. Never use scraped personal contact details or send unsolicited bulk outreach.

## Example Batch Metrics

| Metric | Value |
|---|---:|
| Prospects collected | 184 |
| Qualified leads | 37 |
| Needs review | 12 |
| Exported automatically | 0 |

## Tests

```bash
pytest tests/ -v
```

## License

MIT. See [LICENSE](LICENSE).

