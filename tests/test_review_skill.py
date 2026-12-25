import json
import subprocess
import sys
from pathlib import Path


def test_offline_skill_example():
    root = Path(__file__).resolve().parents[1] / "skills" / "leadsniper-review"
    rows = json.loads(subprocess.check_output(
        [sys.executable, "scripts/rank.py", "references/sample.json"], cwd=root
    ))
    assert [(r["row"], r["score"]) for r in rows] == [(2, 100), (3, 45), (1, 0)]
    assert rows[1]["duplicates"] == [4]
