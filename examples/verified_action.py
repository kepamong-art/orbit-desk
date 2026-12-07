"""A small, standalone sketch of one design rule in Orbit Desk:

    an action is only "done" when its effect can be observed.

This is an illustration written for this overview, not code from the product.
Run it with:  python verified_action.py
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable


class Outcome(Enum):
    DONE = "done"              # the expected effect was observed
    UNVERIFIED = "unverified"  # the action was sent, the effect never showed up
    FAILED = "failed"          # the action could not be sent at all


@dataclass
class Step:
    name: str
    act: Callable[[], bool]      # returns False if the input could not be delivered
    expect: Callable[[], bool]   # looks at the world, not at what act() returned


def run(step: Step, looks: int = 3) -> Outcome:
    if not step.act():
        return Outcome.FAILED
    for _ in range(looks):
        if step.expect():
            return Outcome.DONE
    return Outcome.UNVERIFIED


@dataclass
class FakeBrowser:
    """Stands in for a real window. A background window silently drops keys."""
    in_front: bool = True
    tabs: list = field(default_factory=lambda: ["home"])

    def open_tab(self, title: str) -> bool:
        if self.in_front:
            self.tabs.append(title)
        return True  # the key press "succeeds" either way


def main() -> None:
    for browser in (FakeBrowser(in_front=True), FakeBrowser(in_front=False)):
        step = Step(
            name="open docs tab",
            act=lambda b=browser: b.open_tab("docs"),
            expect=lambda b=browser: "docs" in b.tabs,
        )
        print(f"window in front={browser.in_front!s:5}  ->  {run(step).value}")


if __name__ == "__main__":
    main()
