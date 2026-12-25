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


def test_duplicate_spacing_does_not_change_score(tmp_path):
    root = Path(__file__).resolve().parents[1] / "skills" / "leadsniper-review"
    briefs = [{"title": "Need  help\nbuilding a CRM"}, {"title": "Need help building a CRM"}]
    source = tmp_path / "briefs.json"
    for rows in (briefs, briefs[::-1]):
        source.write_text(json.dumps(rows), encoding="utf-8")
        result = json.loads(subprocess.check_output(
            [sys.executable, "scripts/rank.py", str(source)], cwd=root
        ))
        assert len(result) == 1
        assert result[0]["duplicates"] == [2]
        assert result[0]["score"] == 95
