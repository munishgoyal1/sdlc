"""Tools: what the model may ask the harness to do.

The model never runs anything. It sees each tool's name, description and input
schema, and replies with a request. The harness decides whether and how to run it.
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from anthropic.types import ToolParam

MAX_READ_CHARS = 20_000


class ToolError(Exception):
    """An expected failure, worded so the model can read it and try something else."""


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_schema: dict[str, Any]
    # Called as func(workspace, **arguments_from_the_model).
    func: Callable[..., str]


@dataclass(frozen=True)
class ToolResult:
    content: str
    is_error: bool = False


class ToolRegistry:
    def __init__(self, workspace: Path, tools: list[Tool]) -> None:
        self.workspace = workspace.resolve()
        self._tools = {tool.name: tool for tool in tools}

    def definitions(self) -> list[ToolParam]:
        """The tool descriptions in the format the model API expects."""
        return [
            {"name": t.name, "description": t.description, "input_schema": t.input_schema}
            for t in self._tools.values()
        ]

    def run(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        """Run one tool. Failures become results, because the model can often recover."""
        tool = self._tools.get(name)
        if tool is None:
            return ToolResult(f"Unknown tool: {name}", is_error=True)
        try:
            return ToolResult(tool.func(self.workspace, **arguments))
        except NotImplementedError:
            raise  # An unfinished exercise is our bug, not something for the model to fix.
        except ToolError as error:
            return ToolResult(str(error), is_error=True)
        except Exception as error:  # Arguments come from a model, so anything can be wrong.
            return ToolResult(f"{type(error).__name__}: {error}", is_error=True)


def resolve_in_workspace(workspace: Path, path: str) -> Path:
    """Turn a model-supplied path into a real one, refusing to leave the workspace.

    `resolve()` follows `..` and symlinks first, so neither can be used to escape.
    """
    root = workspace.resolve()
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise ToolError(f"Path is outside the workspace: {path}")
    return target


# --- Worked example -----------------------------------------------------------


def list_files(workspace: Path, path: str = ".") -> str:
    directory = resolve_in_workspace(workspace, path)
    if not directory.is_dir():
        raise ToolError(f"Not a directory: {path}")
    names = [
        entry.name + ("/" if entry.is_dir() else "")
        for entry in directory.iterdir()
        if entry.name != ".git"
    ]
    return "\n".join(sorted(names)) or "(empty directory)"


LIST_FILES = Tool(
    name="list_files",
    description="List the files and folders directly inside a folder. Folders end with '/'.",
    input_schema={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Folder path relative to the workspace. Defaults to its root.",
            }
        },
        "additionalProperties": False,
    },
    func=list_files,
)


# --- Exercise 1 ---------------------------------------------------------------


def read_file(workspace: Path, path: str) -> str:
    """Return the text of one file.

    Requirements (tests/test_read_file.py checks each one):
      * Refuse paths outside the workspace.
      * Read the file as UTF-8 on every operating system.
      * Raise ToolError, naming the path, if it is missing, is a folder, or isn't UTF-8 text.
      * If the text is longer than MAX_READ_CHARS, return the first MAX_READ_CHARS
        characters followed by a note containing the word "truncated".
    """
    raise NotImplementedError("Exercise 1: write read_file in src/sdlc/tools.py")


# TODO(exercise 1): define READ_FILE here, then add it to DEFAULT_TOOLS.

DEFAULT_TOOLS: list[Tool] = [LIST_FILES]
