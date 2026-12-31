"""The only module that talks to a model provider.

The agent depends on the `Model` protocol, not on a vendor client, so tests can
pass in a scripted fake: no network, no key, no cost.
"""

import os
from typing import Protocol

import anthropic
from anthropic.types import Message, MessageParam, ToolParam

DEFAULT_MODEL = "claude-opus-5-6"
MAX_OUTPUT_TOKENS = 16_000


class Model(Protocol):
    """Like a C# interface, except that classes match it by shape, without declaring it."""

    def complete(
        self, *, system: str, messages: list[MessageParam], tools: list[ToolParam]
    ) -> Message: ...


class AnthropicModel:
    def __init__(self, name: str | None = None) -> None:
        self.name = name or os.environ.get("SDLC_MODEL", DEFAULT_MODEL)
        # Finds credentials in the environment. Never pass a key in code.
        self._client = anthropic.Anthropic()

    def complete(
        self, *, system: str, messages: list[MessageParam], tools: list[ToolParam]
    ) -> Message:
        return self._client.messages.create(
            model=self.name,
            max_tokens=MAX_OUTPUT_TOKENS,
            system=system,
            messages=messages,
            tools=tools,
            output_config={"effort": "medium"},
        )
