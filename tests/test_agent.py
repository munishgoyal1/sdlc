from pathlib import Path

import pytest
from fakes import FakeModel, response, text, tool_use

from sdlc.agent import SYSTEM_PROMPT, Outcome, run_agent
from sdlc.tools import LIST_FILES, Tool, ToolRegistry

pytestmark = pytest.mark.exercise2


@pytest.fixture
def tools(tmp_path: Path) -> ToolRegistry:
    (tmp_path / "README.md").touch()
    return ToolRegistry(tmp_path, [LIST_FILES])


def test_finishes_without_tools(tools: ToolRegistry) -> None:
    model = FakeModel(response("end_turn", text("Hello")))
    result = run_agent("Say hello", model, tools)

    assert result.outcome is Outcome.COMPLETED
    assert (result.text, result.turns, result.stop_reason) == ("Hello", 1, "end_turn")
    [request] = model.requests
    assert request["system"] == SYSTEM_PROMPT
    assert request["tools"] == tools.definitions()
    assert request["messages"] == [{"role": "user", "content": "Say hello"}]


def test_sends_the_tool_result_back(tools: ToolRegistry) -> None:
    asked = response("tool_use", text("Let me look."), tool_use("t1", "list_files"))
    model = FakeModel(asked, response("end_turn", text("One file.")))
    result = run_agent("What is here?", model, tools)

    assert (result.outcome, result.text, result.turns) == (Outcome.COMPLETED, "One file.", 2)
    _, assistant, answer = model.requests[1]["messages"]
    assert assistant == {"role": "assistant", "content": asked.content}
    assert answer["role"] == "user"
    [block] = answer["content"]
    assert (block["type"], block["tool_use_id"]) == ("tool_result", "t1")
    assert block["content"] == "README.md"
    assert not block.get("is_error", False)


def test_answers_parallel_requests_in_one_message(tools: ToolRegistry) -> None:
    model = FakeModel(
        response("tool_use", tool_use("t1", "list_files"), tool_use("t2", "nope")),
        response("end_turn", text("Done")),
    )
    run_agent("Look", model, tools)

    messages = model.requests[1]["messages"]
    assert len(messages) == 3
    results = {block["tool_use_id"]: block for block in messages[2]["content"]}
    assert results.keys() == {"t1", "t2"}
    assert results["t2"]["is_error"] is True


def test_stops_at_the_turn_limit(tools: ToolRegistry) -> None:
    model = FakeModel(*[response("tool_use", tool_use(f"t{i}", "list_files")) for i in range(5)])
    result = run_agent("Loop forever", model, tools, max_turns=3)

    assert (result.outcome, result.turns) == (Outcome.MAX_TURNS, 3)
    assert len(model.requests) == 3


def test_can_finish_on_the_last_allowed_turn(tools: ToolRegistry) -> None:
    model = FakeModel(response("end_turn", text("Just in time")))
    assert run_agent("Quick", model, tools, max_turns=1).outcome is Outcome.COMPLETED


@pytest.mark.parametrize("reason", ["max_tokens", "refusal", "something_new"])
def test_other_stops_are_not_success_and_run_no_tools(tmp_path: Path, reason: str) -> None:
    calls: list[str] = []

    def spy(workspace: Path) -> str:
        calls.append("ran")
        return "ok"

    registry = ToolRegistry(tmp_path, [Tool("spy", "Test tool", {"type": "object"}, spy)])
    model = FakeModel(response(reason, tool_use("t1", "spy")))
    result = run_agent("Go", model, registry)

    assert (result.outcome, result.stop_reason) == (Outcome.STOPPED_EARLY, reason)
    assert result.text == ""
    assert calls == []


def test_returns_the_whole_conversation(tools: ToolRegistry) -> None:
    model = FakeModel(
        response("tool_use", tool_use("t1", "list_files")), response("end_turn", text("Done"))
    )
    roles = [message["role"] for message in run_agent("Go", model, tools).messages]
    assert roles == ["user", "assistant", "user", "assistant"]
