"""Three ways to get a reply from a language model.

Every backend has the same single method:

    reply_text = backend.complete(system, messages)

where `system` is the instruction text and `messages` is the conversation so
far as a list of {"role": "user" or "assistant", "content": "..."}.

    ClaudeCLI     uses the `claude` command line tool (Claude Code login, no API key)
    AnthropicAPI  uses the official Anthropic Python SDK (needs credentials)
    FakeLLM       returns replies from a list; used by the tests, costs nothing
"""

import json
import subprocess


class ClaudeCLI:
    """Calls `claude -p` once per turn.

    The command line tool takes one prompt, not a list of messages, so the
    conversation so far is written out as one text block.
    """

    def __init__(self, model: str):
        self.model = model          # for example "haiku" or "sonnet"
        self.model_id = None        # the exact model id, reported by the tool

    def complete(self, system: str, messages: list[dict]) -> str:
        lines = []
        for m in messages:
            who = "EXPERIMENTER" if m["role"] == "user" else "YOU (earlier)"
            lines.append(f"{who}: {m['content']}")
        prompt = "\n\n".join(lines) + "\n\nReply now with your next JSON object only."

        cmd = ["claude", "-p", prompt,
               "--model", self.model,
               "--system-prompt", system,      # replace the default system prompt
               "--tools", "",                  # no tools: the model can only write text
               "--strict-mcp-config",          # no MCP servers
               "--setting-sources", "",        # ignore user and project settings
               "--disable-slash-commands",
               "--no-session-persistence",     # do not save these calls as sessions
               "--output-format", "json"]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        data = json.loads(out.stdout)
        if data.get("is_error"):
            raise RuntimeError(f"claude CLI error: {str(data.get('result'))[:200]}")
        if self.model_id is None and data.get("modelUsage"):
            self.model_id = next(iter(data["modelUsage"]))
        return data["result"]


class AnthropicAPI:
    """Calls the Anthropic Messages API through the official SDK.

    Setup: `pip install anthropic`, then either run `ant auth login`
    or set the ANTHROPIC_API_KEY environment variable.
    """

    def __init__(self, model: str):
        import anthropic                      # imported here so the tests run without it
        self.client = anthropic.Anthropic()   # finds credentials on its own
        self.model = model                    # for example "claude-haiku-5-5"
        self.model_id = model

    def complete(self, system: str, messages: list[dict]) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            system=system,
            messages=messages,
        )
        # A reply is a list of blocks; we want the text blocks.
        return "".join(block.text for block in response.content if block.type == "text")


class FakeLLM:
    """Returns prepared replies one after another. Used only in tests."""

    def __init__(self, replies: list[str]):
        self.replies = list(replies)
        self.model_id = "fake"

    def complete(self, system: str, messages: list[dict]) -> str:
        return self.replies.pop(0)


def make_backend(kind: str, model: str):
    if kind == "cli":
        return ClaudeCLI(model)
    if kind == "api":
        return AnthropicAPI(model)
    raise ValueError(f"unknown backend: {kind}")
