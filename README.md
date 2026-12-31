# sdlc

A small agent harness for software development, built from first principles in Python. It calls a
model API directly, with no agent framework, so every part of how it works is visible in this repo.

**Status: stage 1, in progress.** The scaffolding, a `list_files` tool and the tests are here. The
`read_file` tool and the agent loop are not written yet, so the agent does not run end to end.

## How it fits together

```mermaid
flowchart LR
    CLI[cli.py] --> Agent[agent.py: the loop]
    Agent -->|conversation + tool definitions| Model[model.py: model API]
    Model -->|text or tool requests| Agent
    Agent -->|run this tool| Tools[tools.py: registry]
    Tools -->|result or error| Agent
    Tools --> Workspace[(workspace folder)]
```

The model only asks for actions. The harness runs them, and it refuses paths outside the workspace.

## Roadmap

1. **Basic harness:** agent loop, and tools to read files, edit files and run commands *(in progress)*
2. **Safety and visibility:** sandbox, permissions, cost limits, a trace of every step
3. **Evals:** small coding tasks with automatic grading, run repeatedly
4. **Context:** repository search, memory, summarizing long runs
5. **Multi-agent:** planner, coder, tester and reviewer, measured against the single agent
6. **Real workflow:** GitHub issue to pull request with human approval, and MCP tools
7. **Results:** published measurements and an architecture write-up

## Set up

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), which manages Python and the
packages (think `dotnet` CLI plus NuGet). Then:

```
git clone https://github.com/munishgoyal1/sdlc
cd sdlc
uv sync
uv run pytest -m "not exercise1 and not exercise2"
```

The tests use a scripted fake model, so they need no account and cost nothing.

## Run the agent

This works once both exercises in [lesson 1](docs/lessons/01-agent-loop.md) are done. It makes real,
billed model calls, so set a low spending limit in the Claude Console first.

```
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
uv run sdlc "What does this project do?" --workspace .
```

Never put a key in a file in this repo. The default model is `claude-opus-5-6`, which requires
30-day data retention. Set `SDLC_MODEL` to use another one; `claude-haiku-5-5` is much cheaper.

The agent can send any file in the workspace to the model provider, so don't point it at a folder
that holds secrets.

## Checks

```
uv run ruff check .
uv run mypy
uv run pytest
```

## Docs

- [Lesson 1: the agent loop](docs/lessons/01-agent-loop.md)
- [Decision log](docs/decisions.md)
