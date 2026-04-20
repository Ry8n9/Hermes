"""Tests for the skill loader."""

import pathlib
import pytest
from hermes.skills import load_skill, SKILLS_DIR


def test_load_skill_missing_raises():
    with pytest.raises(FileNotFoundError):
        load_skill("__nonexistent__")


def test_load_skill_returns_content(tmp_path, monkeypatch):
    skill_dir = tmp_path / "my-skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("# My Skill\nDoes things.")

    monkeypatch.setattr("hermes.skills.SKILLS_DIR", tmp_path)
    content = load_skill("my-skill")
    assert "My Skill" in content
