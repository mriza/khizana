"""Unit tests untuk khizana.resources."""

from pathlib import Path

from khizana.resources import get_resource_path


def test_get_resource_path_returns_path():
    result = get_resource_path()
    assert isinstance(result, Path)


def test_get_resource_path_with_relative():
    result = get_resource_path("pyproject.toml")
    assert isinstance(result, Path)
    assert result.name == "pyproject.toml"


def test_get_resource_path_points_to_project_root_in_source_mode():
    result = get_resource_path()
    assert (result / "pyproject.toml").exists()
    assert (result / "PLAN.md").exists()
