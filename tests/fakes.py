"""A scripted stand-in for the model, so the loop can be tested without an API."""

from copy import deepcopy
from typing import Any

from anthropic.types import Message, TextBlock, ToolUseBlock, Usage


def text(value: str) -> TextBlock:
    return TextBlock(type="text", text=value)


def tool_use(id: str, name: str, **arguments: Any) -> ToolUseBlock:
    return ToolUseBlock(type="tool_use", id=id, name=name, input=arguments)


def response(stop_reason: str, *content: TextBlock | ToolUseBlock) -> Message:
    # model_construct skips validation, so tests can also use stop reasons that don't exist yet.
    return Message.model_construct(
        id="msg_fake",
        type="message",
        role="assistant",
        model="fake",
        content=list(content),
        stop_reason=stop_reason,
        usage=Usage(input_tokens=0, output_tokens=0),
    )


class FakeModel:
    """Returns the scripted responses in order and records every request."""

    def __init__(self, *responses: Message) -> None:
        self._responses = list(responses)
        self.requests: list[dict[str, Any]] = []

    def complete(self, **request: Any) -> Message:
        # Copy: the agent keeps appending to the same list after this call.
        self.requests.append(deepcopy(request))
        if not self._responses:
            raise AssertionError("The agent called the model more often than the test expected")
        return self._responses.pop(0)
