from pathlib import Path

import pytest

from sdlc.tools import DEFAULT_TOOLS, MAX_READ_CHARS, ToolError, ToolRegistry, read_file

pytestmark = pytest.mark.exercise1


def test_reads_utf8_text(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("naïve ✓\nline 2\n", encoding="utf-8")
    assert read_file(tmp_path, "a.txt") == "naïve ✓\nline 2\n"


def test_missing_file_names_the_path(tmp_path: Path) -> None:
    with pytest.raises(ToolError, match="missing.txt"):
        read_file(tmp_path, "missing.txt")


def test_folder_is_refused(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    with pytest.raises(ToolError, match="src"):
        read_file(tmp_path, "src")


def test_binary_file_is_refused(tmp_path: Path) -> None:
    (tmp_path / "image.bin").write_bytes(b"\xff\xfe\x00\x81")
    with pytest.raises(ToolError, match="image.bin"):
        read_file(tmp_path, "image.bin")


def test_outside_workspace_is_refused(tmp_path: Path) -> None:
    workspace = tmp_path / "work"
    workspace.mkdir()
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    with pytest.raises(ToolError, match="outside"):
        read_file(workspace, "../secret.txt")


def test_long_file_is_truncated_and_says_so(tmp_path: Path) -> None:
    (tmp_path / "big.txt").write_text("x" * (MAX_READ_CHARS + 1), encoding="utf-8")
    result = read_file(tmp_path, "big.txt")
    kept, note = result[:MAX_READ_CHARS], result[MAX_READ_CHARS:]
    assert kept == "x" * MAX_READ_CHARS
    assert "truncated" in note


def test_file_at_the_limit_is_returned_whole(tmp_path: Path) -> None:
    (tmp_path / "edge.txt").write_text("x" * MAX_READ_CHARS, encoding="utf-8")
    assert read_file(tmp_path, "edge.txt") == "x" * MAX_READ_CHARS


def test_registered_for_the_model(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
    registry = ToolRegistry(tmp_path, DEFAULT_TOOLS)
    definition = next(d for d in registry.definitions() if d["name"] == "read_file")
    assert definition["input_schema"]["required"] == ["path"]
    assert registry.run("read_file", {"path": "a.txt"}).content == "hello"
