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
    (skill / "references" / "example-output.json").write_text("[]", encoding="utf-8")
    (skill / "references" / "method.md").write_text("# Method", encoding="utf-8")
    return skill


def assert_agensi_layout(archive: zipfile.ZipFile, included: tuple[str, ...]) -> None:
    assert archive.namelist() == list(included)
    assert all(name.startswith("leadsniper-review/") for name in archive.namelist())
    assert "leadsniper-review/SKILL.md" in archive.namelist()
    assert {name.split("/", 1)[0] for name in archive.namelist()} == {"leadsniper-review"}


def test_package_has_one_top_level_folder_and_only_allowlisted_files(tmp_path: Path) -> None:
    skill = make_skill(tmp_path)
    output = tmp_path / "dist" / "skill.zip"
    included = package_skill(skill, output)
    with zipfile.ZipFile(output) as archive:
        assert_agensi_layout(archive, included)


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
        assert_agensi_layout(archive, included)
        content = archive.read("leadsniper-review/SKILL.md")
        assert content.startswith(b"---\n")
        assert b"temporary file" in content
        assert b"scripts/rank.py references/sample.json" not in content
