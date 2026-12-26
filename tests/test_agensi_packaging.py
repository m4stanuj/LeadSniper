import zipfile
from pathlib import Path

import pytest

from package_agensi_skill import package_skill


def make_skill(root: Path) -> Path:
    skill = root / "skill"
    (skill / "scripts").mkdir(parents=True)
    (skill / "references").mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: sample\ndescription: Sample skill\n---\n", encoding="utf-8"
    )
    (skill / "LICENSE").write_text("MIT", encoding="utf-8")
    (skill / "scripts" / "rank.py").write_text("print('ok')", encoding="utf-8")
    (skill / "references" / "sample.json").write_text("[]", encoding="utf-8")
    (skill / "references" / "method.md").write_text("# Method", encoding="utf-8")
    return skill


def test_package_has_skill_at_zip_root_and_only_allowlisted_files(tmp_path: Path) -> None:
    skill = make_skill(tmp_path)
    output = tmp_path / "dist" / "skill.zip"
    included = package_skill(skill, output)
    assert included[0] == "SKILL.md"
    with zipfile.ZipFile(output) as archive:
        assert archive.namelist() == list(included)
        assert "SKILL.md" in archive.namelist()
        assert not any(name.startswith("skills/") for name in archive.namelist())


def test_package_refuses_missing_required_file(tmp_path: Path) -> None:
    skill = make_skill(tmp_path)
    (skill / "LICENSE").unlink()
    with pytest.raises(ValueError, match="LICENSE"):
        package_skill(skill, tmp_path / "out.zip")


def test_package_refuses_output_inside_source(tmp_path: Path) -> None:
    skill = make_skill(tmp_path)
    with pytest.raises(ValueError, match="outside"):
        package_skill(skill, skill / "out.zip")


def test_real_leadsniper_skill_packages_successfully(tmp_path: Path) -> None:
    skill = Path(__file__).resolve().parents[1] / "skills" / "leadsniper-review"
    output = tmp_path / "real-skill.zip"
    included = package_skill(skill, output)
    with zipfile.ZipFile(output) as archive:
        assert archive.namelist() == list(included)
        assert archive.namelist()[0] == "SKILL.md"
        assert archive.read("SKILL.md").startswith(b"---\n")
