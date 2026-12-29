"""Tests for loading the cache when some project.json files are broken."""

import json
from pathlib import Path

import pytest

from uvlink.project import Project, Projects


def _make_cached_project(cache_root: Path, project_dir: Path) -> Project:
    project_dir.mkdir()
    project = Project(project_dir=project_dir, cache_root=cache_root)
    project.save_json_metadata_file()
    return project


@pytest.mark.parametrize(
    "broken_content",
    [
        "{",
        json.dumps({"venv_type": ".venv"}),
        json.dumps({"project_dir": "/somewhere", "venv_type": "../bad"}),
        json.dumps(["not", "a", "mapping"]),
    ],
)
def test_projects_skips_broken_metadata(
    tmp_path: Path, broken_content: str, capsys: pytest.CaptureFixture[str]
) -> None:
    cache_root = tmp_path / "cache"
    good = _make_cached_project(cache_root, tmp_path / "good")
    broken = _make_cached_project(cache_root, tmp_path / "broken")
    broken_file = broken.project_cache_dir / "project.json"
    broken_file.write_text(broken_content)

    projects = Projects(base_path=cache_root)

    assert [p.project_dir for p in projects] == [good.project_dir]
    err = capsys.readouterr().err
    assert "Skipping" in err
    assert broken_file.as_posix() in err
