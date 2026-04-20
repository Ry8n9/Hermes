"""Skill loader — reads SKILL.md files from config/skills/."""

import pathlib

SKILLS_DIR = pathlib.Path(__file__).parents[3] / "config" / "skills"


def list_skills() -> None:
    skills = [d.name for d in SKILLS_DIR.iterdir() if d.is_dir() and (d / "SKILL.md").exists()]
    if not skills:
        print("No skills found in config/skills/")
        return
    print("Available skills:")
    for name in sorted(skills):
        print(f"  {name}")


def load_skill(name: str) -> str:
    path = SKILLS_DIR / name / "SKILL.md"
    if not path.exists():
        raise FileNotFoundError(f"Skill '{name}' not found at {path}")
    return path.read_text(encoding="utf-8")
