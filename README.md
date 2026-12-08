<p align="center">
  <img src="media/orb.gif" alt="The assistant's orb, recorded from the running prototype" width="640">
</p>

<h1 align="center">Orbit Desk</h1>

<p align="center">
  A voice-driven desktop assistant for Windows that can act on your PC<br>
  and answer with spatial information panels instead of a chat window.
</p>

<p align="center"><em>Solo project · working prototype · source is private</em></p>

---

## Demo

[![Asking about a stock, then switching to another](media/demo.gif)](media/demo.mp4)

Real recording of the current prototype (Korean market data and weather), trimmed for length, no audio. [Watch the MP4](media/demo.mp4).

## What it does today

| | |
|---|---|
| **Talk** | Always-on microphone with barge-in: interrupt it while it speaks. |
| **Act** | Opens and controls apps and a browser, reads the screen, types and clicks. |
| **Show** | Answers with visual panels built from tool results. |
| **Help** | Documents, reminders and scheduled jobs, media control, places and weather. |
| **Remember** | Keeps facts you share, and can forget them. |

## How it works

```mermaid
flowchart LR
    V[Voice or typed request] --> B[LLM agent decides]
    B --> T[Tools: apps, browser, files, data]
    T --> C{Effect observed?}
    C -- yes --> P[Speak and show panels]
    C -- no --> B
    B -. money, sign-in, captcha .-> G[Gated: the user decides]
```

- An LLM agent (currently Claude) makes the decisions and calls tools.
- A Python core, with a Qt desktop shell and web-technology panels.
- Money, sign-in and captcha steps are deliberately gated.

## One design rule, in code

An action is only "done" when its effect can be observed. [`examples/verified_action.py`](examples/verified_action.py) is a small standalone sketch of that idea (written for this page, not taken from the product).

```
python examples/verified_action.py
window in front=True   ->  done
window in front=False  ->  unverified
```

The prototype does not meet this rule everywhere yet; closing those gaps is current work.

## Under the hood

- [How it decides and acts](docs/DESIGN.md): the turn loop, the rules it is built around, and a recent engineering log.
- [`examples/effect_loop.py`](examples/effect_loop.py): try the cheapest route first, believe only observed effects, stop at gates.
- [`examples/agent_adapters.py`](examples/agent_adapters.py): the planned Grok Build / Claude Code choice behind one interface.

## Roadmap

- [ ] **Operate any window the user already has open**, not only ones the assistant launched.
- [ ] **Panels that carry real information**: a map with a card per site, a price history with its turning points and the headline behind them, a dossier that gathers sources around one subject.
- [ ] **WebGL rendering (three.js)** for glass transmission, bloom and depth of field on a mid-range GPU.
- [ ] A 3D space where panels can be moved, enlarged and linked.

## Tried now: Grok Build compatibility

I ran Grok Build 1.0.106 on Windows against Claude Code project files, without an account: all 15 file types I planted were picked up in a trusted folder, and an MCP server registered through `.mcp.json` connected. The run also turned up five concrete issues to report.

[Probe script and results →](experiments/grok-compat-probe/)

## Next: working with Grok Build

*Planned, not built yet.* Talk to Orbit Desk, choose who does the coding (Grok Build or Claude Code), watch it on panels, and give the agent a way to check results on a real desktop.

| Phase | Interface | Outcome |
|---|---|---|
| 1 | Headless mode | Hand off a task by voice, see progress on a panel |
| 2 | ACP | Redirect a running session mid-task |
| 3 | MCP server | Grok Build verifies its change in a real window |
| 4 | Skill / plugin | Share the verify-before-done workflow |

[Read the full plan →](docs/GROK_BUILD_PLAN.md)

## Status

Prototype. Things break, and some features are switched off until they are verified.

---

© 2026. All rights reserved. This repository is an overview of a private project; no license to reuse its contents is granted, except for `experiments/grok-compat-probe`, which is MIT licensed.
