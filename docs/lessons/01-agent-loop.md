# Lesson 1: the agent loop

By the end you will have written a working agent: one tool and the loop that drives it. The Python
notes assume you know C#.

## 1. The idea

A model API call is a stateless function: conversation in, one response out. An agent is that call
inside a loop, plus code that carries out what the model asks for.

```mermaid
sequenceDiagram
    participant H as Harness (your code)
    participant M as Model
    H->>M: task + tool definitions
    M-->>H: stop_reason "tool_use": please run list_files, id t1
    H->>H: runs list_files
    H->>M: the whole conversation so far + result for t1
    M-->>H: stop_reason "end_turn": final answer
```

Three consequences matter in practice:

- **The model has no memory between calls.** You resend the whole conversation every time, so input
  tokens, and cost, grow with each turn.
- **The model never executes anything.** It returns a request, and your code decides what happens.
  Every safety control you add later lives at that point.
- **The conversation is append-only.** Add the model's response content back exactly as it came,
  including block types you don't recognize. Models can return thinking blocks that the API expects
  back unchanged.

## 2. Tool calling

A tool has a name, a description, a JSON schema for its input, and a function. The model sees only
the first three, so the description is part of your prompt: write it for a reader who can't see the
code.

A response's `content` is a list of blocks. A request for a tool is a block like this:

```json
{"type": "tool_use", "id": "t1", "name": "list_files", "input": {"path": "src"}}
```

You answer in a **user** message whose content is a list of result blocks:

```json
{"type": "tool_result", "tool_use_id": "t1", "content": "main.py", "is_error": false}
```

- One response can hold several requests. Answer all of them in one message; a missing answer makes
  the next API call fail.
- A failed tool is still an answer. Send the error text with `is_error: true`, and the model can
  often correct itself. `ToolRegistry.run` already turns failures into results for you.

## 3. Stop conditions

Every response has a `stop_reason`. Treat the loop as a small state machine:

| `stop_reason` | Meaning | What the harness does |
|---|---|---|
| `tool_use` | It wants tools run | Run them, reply, continue |
| `end_turn` | It finished | Stop: `COMPLETED` |
| `max_tokens` | The output was cut off | Stop: `STOPPED_EARLY`. A tool request may be incomplete, so don't run it |
| `refusal` | It declined | Stop: `STOPPED_EARLY` |
| anything else | New or unexpected | Stop: `STOPPED_EARLY`. Never assume success |

The model decides all of those. The harness needs a limit of its own as well, because a confused
model can keep asking for tools indefinitely. Here that is `max_turns`. Cost and time limits come in
stage 2.

`COMPLETED` means only that the model *said* it was done. Whether the work is right is a separate
question, which stage 3 answers with evals.

## 4. The Python you need

| C# | Python | Watch out for |
|---|---|---|
| `{ }` blocks | `:` and indentation | Indentation is syntax |
| `string? Name` | `name: str \| None` | Type hints aren't enforced at run time; `mypy` checks them |
| `record Point(int X)` | `@dataclass(frozen=True) class Point:` | |
| `interface` | `Protocol` | Matched by shape; no `: IModel` needed |
| `Dictionary<K,V>` | `{"a": 1}` | `d["x"]` raises if missing, `d.get("x")` gives `None` |
| `items.Where(p).Select(f).ToList()` | `[f(x) for x in items if p(x)]` | |
| `string.Join(", ", names)` | `", ".join(names)` | The method is on the separator |
| `$"Hi {name}"` | `f"Hi {name}"` | |
| `s.Substring(0, 5)` | `s[:5]` | Never throws when `s` is shorter |
| `throw new X(...)` | `raise X(...)` | |
| `catch (X e)` | `except X as e:` | |
| inner exception | `raise New(...) from e` | |
| `for (int i = 0; i < n; i++)` | `for i in range(n):` | `i` runs from 0 to n-1 |
| `x == null` | `x is None` | |
| `Path.Combine(a, b)` | `a / b` with `pathlib.Path` | |

Three things that surprise C# developers:

```python
# 1. ** unpacks a dictionary into named arguments. This is how the registry calls tools.
def greet(name: str, polite: bool = False) -> str: ...
greet(**{"name": "Ada", "polite": True})   # same as greet(name="Ada", polite=True)

# 2. Default values are created once, not per call. Never use [] or {} as a default.
def bad(items: list[str] = []) -> None: ...

# 3. File text encoding can depend on the machine, so always say it.
Path("notes.txt").read_text(encoding="utf-8")
```

## 5. Exercises

Work on a branch, `git switch -c lesson-1`, and open a pull request for review.

### Exercise 1: `read_file` (about 1 to 2 hours)

In `src/sdlc/tools.py`, study `list_files` and `LIST_FILES`, then write `read_file` and `READ_FILE`
and add it to `DEFAULT_TOOLS`. The requirements are in the docstring.

```
uv run pytest -m exercise1
```

Hints: `resolve_in_workspace` already handles escapes. Ask what `pathlib` raises for text that isn't
valid UTF-8, and turn that into a `ToolError`.

### Exercise 2: `run_agent` (about half a day)

In `src/sdlc/agent.py`, write the loop. Sketch it on paper from the table in section 3 first.

```
uv run pytest -m exercise2 -x
```

`-x` stops at the first failure, and the tests go roughly from simple to hard. Hints: pass keyword
arguments, `model.complete(system=..., messages=..., tools=...)`. Tell block types apart with
`block.type`. Start with the case where the model uses no tools.

### Then run it for real

Follow "Run the agent" in the [README](../../README.md). Ask something it can only answer by reading
a file, and count the turns. Then try `--max-turns 1` and explain what you see.

When both exercises pass, remove their filter from the last line of `.github/workflows/ci.yml` so CI
protects your code.

## 6. Check yourself

Answer these out loud, without looking:

1. Why must all tool results from one response go back together?
2. What could go wrong if you ran a tool request from a `max_tokens` response?
3. Why return tool errors to the model instead of crashing? When should you crash?
4. The model asks to read `../../.ssh/id_rsa`. What stops it, and at which line?
5. A run costs more per turn as it goes on. Why?

Add one entry to the [decision log](../decisions.md) about a choice you made while writing the loop.

## Next

`edit_file` and `run_command` finish stage 1. They change things, so they start with a question:
which actions should need a human's approval?
