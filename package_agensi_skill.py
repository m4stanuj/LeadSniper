"""Build a minimal, review-first Agensi ZIP from the isolated LeadSniper skill."""
from __future__ import annotations

import argparse
import os
import tempfile
import zipfile
from pathlib import Path

ARCHIVE_ROOT = "leadsniper-review"
SOURCE_FILES = (
    "SKILL.md",
    "LICENSE",
    "scripts/rank.py",
    "references/sample.json",
    "references/example-output.json",
    "references/method.md",
)
PACKAGE_FILES = tuple((name, f"{ARCHIVE_ROOT}/{name}") for name in SOURCE_FILES)


def package_skill(skill_dir: Path, output: Path) -> tuple[str, ...]:
    """Create a ZIP with one top-level skill folder."""
    source = skill_dir.resolve()
    destination = output.resolve()
    if destination == source or source in destination.parents:
        raise ValueError("Output ZIP must be outside the source skill directory")
    files: list[tuple[Path, str]] = []
    for relative, archive_name in PACKAGE_FILES:
        candidate = source / relative
        if candidate.is_symlink() or not candidate.is_file():
            raise ValueError(f"Required regular file is missing: {relative}")
        files.append((candidate, archive_name))
    skill_text = (source / "SKILL.md").read_text(encoding="utf-8")
    if not skill_text.startswith("---\n") or "name:" not in skill_text or "description:" not in skill_text:
        raise ValueError("SKILL.md must contain name and description frontmatter")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_name = ""
    try:
        with tempfile.NamedTemporaryFile(
            prefix="leadsniper-", suffix=".zip", dir=destination.parent, delete=False
        ) as temporary:
            temporary_name = temporary.name
        with zipfile.ZipFile(temporary_name, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, archive_name in files:
                archive.write(path, archive_name)
        os.replace(temporary_name, destination)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)
    return tuple(name for _, name in files)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-dir", type=Path, default=Path("skills/leadsniper-review"))
    parser.add_argument("--output", type=Path, default=Path("dist/leadsniper-review-agensi.zip"))
    args = parser.parse_args()
    try:
        included = package_skill(args.skill_dir, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Created {args.output} with {len(included)} allowlisted files:")
    for name in included:
        print(f"- {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
