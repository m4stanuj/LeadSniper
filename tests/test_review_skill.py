import json
import subprocess
import sys
from pathlib import Path


def run_rank(rows, tmp_path):
    root = Path(__file__).resolve().parents[1] / "skills" / "leadsniper-review"
    source = tmp_path / "briefs.json"
    source.write_text(json.dumps(rows), encoding="utf-8")
    return json.loads(subprocess.check_output(
        [sys.executable, "scripts/rank.py", str(source)], cwd=root
    ))


def test_offline_skill_example():
    root = Path(__file__).resolve().parents[1] / "skills" / "leadsniper-review"
    rows = json.loads(subprocess.check_output(
        [sys.executable, "scripts/rank.py", "references/sample.json"], cwd=root
    ))
    expected = json.loads((root / "references" / "example-output.json").read_text(encoding="utf-8"))
    assert rows == expected
    assert [(r["row"], r["score"]) for r in rows] == [(2, 100), (3, 45), (1, 0)]
    assert rows[1]["duplicates"] == [4]


def test_duplicate_spacing_does_not_change_score(tmp_path):
    briefs = [{"title": "Need  help\nbuilding a CRM"}, {"title": "Need help building a CRM"}]
    for rows in (briefs, briefs[::-1]):
        result = run_rank(rows, tmp_path)
        assert len(result) == 1
        assert result[0]["duplicates"] == [2]
        assert result[0]["score"] == 95


def test_no_budget_is_negative_not_positive_budget(tmp_path):
    result = run_rank([{"title": "Need a developer, no budget"}], tmp_path)[0]
    assert "budget" not in result["signals"]
    assert result["signals"]["no budget"] == -60
    assert result["score"] == 10


def test_unpaid_work_is_penalized(tmp_path):
    result = run_rank([{"title": "Looking for someone, unpaid project"}], tmp_path)[0]
    assert result["signals"]["unpaid"] == -60
    assert result["score"] == 0
