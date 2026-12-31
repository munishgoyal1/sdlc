"""Command line entry point: `uv run sdlc "your task"`."""

import argparse
import sys
from pathlib import Path

import anthropic

from sdlc.agent import Outcome, run_agent
from sdlc.model import AnthropicModel
from sdlc.tools import DEFAULT_TOOLS, ToolRegistry


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(prog="sdlc", description="Run the agent on one task.")
    parser.add_argument("task", help="what the agent should do")
    parser.add_argument("--workspace", type=Path, default=Path("."), help="folder it may read")
    parser.add_argument("--max-turns", type=positive_int, default=20)
    args = parser.parse_args()
    if not args.workspace.is_dir():
        parser.error(f"workspace is not a folder: {args.workspace}")

    try:
        result = run_agent(
            args.task,
            AnthropicModel(),
            ToolRegistry(args.workspace, DEFAULT_TOOLS),
            max_turns=args.max_turns,
        )
    except NotImplementedError as error:
        print(f"Not written yet. {error}", file=sys.stderr)
        return 1
    except anthropic.AnthropicError as error:
        print(f"Model call failed: {error}", file=sys.stderr)
        return 1

    print(result.text)
    print(
        f"[{result.outcome}, {result.turns} turns, stop_reason={result.stop_reason}]",
        file=sys.stderr,
    )
    return 0 if result.outcome is Outcome.COMPLETED else 1


if __name__ == "__main__":
    sys.exit(main())
