"""One small interface, one adapter per coding agent (the planned Grok Build / Claude Code choice).

A standalone sketch written for this page. It is not code from the product, and it starts no agent:
it only shows the command each adapter would run and how the choice is made.
Run: python examples/agent_adapters.py
"""
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Adapter:
    name: str
    base: List[str]
    stream_flags: List[str]

    def command(self, task: str) -> List[str]:
        # No auto-approve flag on purpose: approvals belong to the user.
        return [*self.base, "-p", task, *self.stream_flags]


ADAPTERS = {
    "grok": Adapter("Grok Build", ["grok"], ["--output-format", "streaming-json"]),
    "claude": Adapter("Claude Code", ["claude"], ["--output-format", "stream-json", "--verbose"]),
}


def choose(requested: Optional[str], default: str = "grok") -> Adapter:
    """`requested` comes from the language model's reading of the sentence, not from keyword matching."""
    if requested is None:
        return ADAPTERS[default]
    if requested not in ADAPTERS:
        raise ValueError(f"no adapter for {requested!r}")      # say so; never swap agents silently
    return ADAPTERS[requested]


if __name__ == "__main__":
    for requested in (None, "claude"):
        adapter = choose(requested)
        print(f"{adapter.name:12} {adapter.command('find why the date test fails')}")
