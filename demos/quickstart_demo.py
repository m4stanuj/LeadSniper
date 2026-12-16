#!/usr/bin/env python3
"""Offline quickstart demo for LeadSniper: scoring, template pitches, and export."""
from __future__ import annotations

import csv
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import leadsniper  # noqa: E402


MOCK_LEADS = [
    {
        "platform": "reddit",
        "title": "[Hiring] Need a developer to automate our CRM and Slack reporting ($500 budget)",
        "body": "Looking for someone who can build Python workflows. Willing to pay for a clean MVP.",
        "author": "ops_founder",
        "subreddit": "forhire",
        "url": "https://reddit.com/r/forhire/comments/demo1",
    },
    {
        "platform": "github",
        "username": "maya_devtools",
        "email": "maya@devtools.example",
        "company": "DevTools Labs",
        "website": "https://devtools.example",
        "github_url": "https://github.com/maya_devtools",
        "followers": 28,
        "title": "Workflow automation & CLI tooling",
    },
    {
        "platform": "reddit",
        "title": "Just curious: how to learn Python for a student project?",
        "body": "Working on homework and tutorial exercises.",
        "author": "student_curious",
        "subreddit": "learnpython",
        "url": "https://reddit.com/r/learnpython/comments/demo2",
    },
    {
        "platform": "reddit",
        "title": "[Hiring] Duplicate post from ops_founder",
        "body": "Need help building automation.",
        "author": "ops_founder",
        "subreddit": "slavelabour",
        "url": "https://reddit.com/r/slavelabour/comments/demo3",
    },
]


def run_demo() -> None:
    # Force offline template mode so no external LLM API keys are required
    original_llm_module = leadsniper._LLM_MODULE
    leadsniper._LLM_MODULE = None
    try:
        print("=" * 60)
        print("  LeadSniper Offline Quickstart Demo")
        print("=" * 60)

        deduped = leadsniper.dedup_leads(MOCK_LEADS)
        print(f"[1/3] Deduplicated {len(MOCK_LEADS)} raw leads -> {len(deduped)} unique leads")

        scored_leads = []
        for lead in deduped:
            entry = dict(lead)
            if "score" not in entry:
                entry["score"] = leadsniper.score_lead(entry.get("title", ""), entry.get("body", ""))
            entry["suggested_pitch"] = leadsniper.generate_pitch(entry)
            scored_leads.append(entry)
            handle = entry.get("author") or entry.get("username")
            print(f"  - [{entry['platform']}] {handle} | score={entry['score']}")
            print(f"    pitch: {entry['suggested_pitch']}")

        print("\n[2/3] Exporting mixed-schema leads (Reddit + GitHub) to temp directory...")
        with tempfile.TemporaryDirectory() as tmpdir:
            base_path = os.path.join(tmpdir, "demo_leads")
            json_path, csv_path = leadsniper.export_leads(scored_leads, base_name=base_path)

            with open(json_path, "r", encoding="utf-8") as jf:
                exported_json = json.load(jf)
            with open(csv_path, "r", encoding="utf-8", newline="") as cf:
                exported_csv = list(csv.DictReader(cf))

            print(f"  - JSON exported: {json_path} ({len(exported_json)} records)")
            print(f"  - CSV exported:  {csv_path} ({len(exported_csv)} rows, {len(exported_csv[0])} columns)")

        print("\n[3/3] Offline demo complete! Temp files cleaned up automatically.")
    finally:
        leadsniper._LLM_MODULE = original_llm_module


if __name__ == "__main__":
    run_demo()
