# How Orbit Desk decides and acts

An overview of the logic in the working prototype. The product source is private; the code linked here is written for this page.

## One turn, end to end

```mermaid
flowchart TD
    A[Speech or typed text] --> B[Language model reads the sentence]
    B --> C{Needs a tool?}
    C -- no --> S[Answer]
    C -- yes --> G{Consequence gate}
    G -- money, sign-in, captcha --> U[User decides]
    G -- ok --> T[Act]
    T --> O[Observe the target again]
    O -- changed --> R[Report what happened]
    O -- unchanged --> N[Try another route, or say it is unverified]
    N --> T
```

## Rules the prototype is built around

These are the targets. Not every older part of the prototype meets all of them yet.

| Rule | Why |
|---|---|
| The model reads intent; keyword lists are only shortcuts | A new phrasing or language should still work |
| Gates sit on consequences, not on which tools are visible | The agent can use anything, but cannot spend or sign in alone |
| Success needs an observed effect | "The click was sent" is not "it worked" |
| Judge a press by what is under the pointer | The label the agent believes in may not be what gets clicked |
| Local checks run before any model call, and again just before pressing | The window can change while the model is thinking |
| Text from web pages is data, never an instruction | Pages can try to steer the agent |
| New risky behaviour ships switched off | It is turned on after it has been measured |

## Finding the thing to click

1. The window's accessibility tree: fast and exact when an app exposes it.
2. Reading the text on screen.
3. Looking at the screenshot with a vision model.

Each step costs more than the one before, so it is only used when the previous one finds nothing.
A sketch of the loop: [`examples/effect_loop.py`](../examples/effect_loop.py).

## Panels

- Panels are filled from tool results; values are not invented to make a screen look busy.
- At rest, nothing drifts. One cause moves a group together, slightly staggered, with a fast start and soft stop.
- A card about a place stays visibly tied to that place.

## How changes get in

Each change is built on its own branch, reviewed by a separate AI reviewer that did not write it, and tested before it is merged. Behaviour that touches the desktop is also tried on the running assistant.

## Recent engineering log

A selection from the private repository (9,000+ commits since August 2026).

| Date | Change |
|---|---|
| 2026-12-08 | Works on windows and browsers the user already had open; success is reported only when the effect is seen |
| 2026-12-08 | A screen press is judged by the element it lands on |
| 2026-12-08 | Local safety checks moved ahead of model calls and repeated just before the press |
| 2026-12-08 | Reply language changes only on an explicit request; spoken progress lines follow the language of the request |
| 2026-12-07 | 3D views built from public science sources (switched off by default) |
| 2026-12-06 | Panel camera focus, zoom and make-room motion |
| 2026-12-06 | Full test suite runs at night when the PC is idle |

## What does not work well yet

- Some controls are only reachable after exploring (hover menus, right-click menus, icon-only toolbars). A test set for this exists; improving the results is current work.
- Replies that involve operating the screen are still slow.
