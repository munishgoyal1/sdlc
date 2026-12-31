from pathlib import Path

import pytest

from sdlc.tools import LIST_FILES, ToolError, ToolRegistry, resolve_in_workspace


def test_list_files_marks_folders(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "README.md").touch()
    result = ToolRegistry(tmp_path, [LIST_FILES]).run("list_files", {})
    assert result.content == "README.md\nsrc/"
    assert not result.is_error


@pytest.mark.parametrize(
    ("name", "arguments", "expected"),
    [
        ("nope", {}, "Unknown tool"),
        ("list_files", {"path": "missing"}, "Not a directory"),
        ("list_files", {"wrong": 1}, "TypeError"),
    ],
)
def test_failures_become_error_results(
    tmp_path: Path, name: str, arguments: dict[str, object], expected: str
) -> None:
    result = ToolRegistry(tmp_path, [LIST_FILES]).run(name, arguments)
    assert result.is_error
    assert expected in result.content


@pytest.mark.parametrize("path", ["../secret.txt", "a/../../secret.txt"])
def test_paths_cannot_leave_the_workspace(tmp_path: Path, path: str) -> None:
    with pytest.raises(ToolError, match="outside"):
        resolve_in_workspace(tmp_path, path)


def test_absolute_paths_cannot_leave_the_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "work"
    workspace.mkdir()
    with pytest.raises(ToolError, match="outside"):
        resolve_in_workspace(workspace, str(tmp_path / "secret.txt"))
