"""The agent loop: the heart of the harness."""

from dataclasses import dataclass
from enum import StrEnum

from anthropic.types import MessageParam

from sdlc.model import Model
from sdlc.tools import ToolRegistry

SYSTEM_PROMPT = """\
You are a software engineering agent working in a code repository.
Use the tools to look at the repository instead of guessing what it contains.
When you have finished, reply with a short summary of what you found or did."""


class Outcome(StrEnum):
    COMPLETED = "completed"  # The model finished its turn.
    MAX_TURNS = "max_turns"  # The harness stopped it.
    STOPPED_EARLY = "stopped_early"  # Anything else, such as "max_tokens" or "refusal".


@dataclass(frozen=True)
class AgentResult:
    outcome: Outcome
    text: str  # The text of the last model response, or "" if it had none.
    turns: int  # How many times the model was called.
    stop_reason: str | None  # The last stop_reason, exactly as the API gave it.
    messages: list[MessageParam]  # The full conversation, for debugging.


def run_agent(task: str, model: Model, tools: ToolRegistry, max_turns: int = 20) -> AgentResult:
    """Exercise 2: work on `task` until the model finishes or a limit is hit.

    Requirements (tests/test_agent.py checks each one):
      * Start the conversation with `task` as a user message.
      * One turn is one call to `model.complete`. Never make more than `max_turns`.
      * Keep every model response in the conversation, with its content unchanged.
      * When the model asks for tools, run every request and answer them all in a
        single user message. Match each answer to its request by id, and pass on is_error.
      * Run tools only when stop_reason is "tool_use".
      * Report how the run ended with the right Outcome.
    """
    raise NotImplementedError("Exercise 2: write run_agent in src/sdlc/agent.py")
