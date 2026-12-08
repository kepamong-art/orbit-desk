"""Try the cheapest route first, believe only what can be observed, and stop at gates.

A standalone sketch written for this page. It is not code from the product.
Run: python examples/effect_loop.py
"""
from dataclasses import dataclass, field
from typing import Callable, List

GATED = {"pay", "sign_in", "captcha"}          # decided by the user, never by the agent


@dataclass
class Route:
    name: str                                  # e.g. accessibility tree, OCR, vision
    attempt: Callable[[], bool]                # True if it found something to act on


@dataclass
class Step:
    kind: str                                  # "open", "click", "type", "pay", ...
    routes: List[Route]
    observe: Callable[[], object]              # a cheap reading of the thing we expect to change
    reversible: bool = True


@dataclass
class Result:
    status: str                                # done / unverified / not_found / ask_user
    tried: List[str] = field(default_factory=list)


def run(step: Step) -> Result:
    if step.kind in GATED:
        return Result("ask_user")
    tried: List[str] = []
    for route in step.routes:
        before = step.observe()
        if not route.attempt():
            tried.append(route.name + ": no target")
            continue
        tried.append(route.name)
        if step.observe() != before:
            return Result("done", tried)
        if not step.reversible:                # never repeat something that cannot be undone
            return Result("unverified", tried)
    acted = any(":" not in name for name in tried)
    return Result("unverified" if acted else "not_found", tried)


if __name__ == "__main__":
    screen = {"menu": "closed"}

    def open_menu() -> bool:
        screen["menu"] = "open"
        return True

    hidden = Step(
        kind="click",
        routes=[Route("accessibility", lambda: False),     # control not exposed
                Route("hover then look", open_menu)],
        observe=lambda: screen["menu"],
    )
    silent = Step(kind="click", routes=[Route("vision", lambda: True)], observe=lambda: 0, reversible=False)
    money = Step(kind="pay", routes=[], observe=lambda: 0, reversible=False)

    for label, step in (("hidden menu", hidden), ("click with no effect", silent), ("payment", money)):
        result = run(step)
        print(f"{label:22} -> {result.status:11} {result.tried}")
