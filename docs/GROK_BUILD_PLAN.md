# Orbit Desk × Grok Build: integration plan

> **Status: planned, not built.** Nothing on this page ships today. This is an independent solo project, not affiliated with or endorsed by xAI.

## The idea

[Grok Build](https://github.com/xai-org/grok-build) is very good at working inside a repository and a terminal. Orbit Desk works on the other side of the screen: voice, desktop windows, a browser, and spatial panels.

Put together:

- **You talk**, instead of typing into a terminal.
- **You choose who does the coding work:** Grok Build or Claude Code, per task or as a default.
- **Orbit Desk shows it as it happens** on panels, and lets you interrupt by voice.
- **Grok Build can reach past the terminal** and ask Orbit Desk to check something on the real desktop.

```mermaid
flowchart LR
    U[You, by voice] --> O[Orbit Desk]
    O -- "task (headless / ACP)" --> G[Grok Build]
    G -- progress events --> O
    O --> P[Panels]
    G -- "desktop tools (MCP)" --> O
    O --> W[Windows apps and browser]
```

## Choose your coding agent

Orbit Desk will treat the coding agent as a swappable part. "Use Grok for this one" or "ask Claude" picks it; otherwise your default is used.

One small interface (start, stream progress, interrupt, ask for approval), one adapter per agent:

| What Orbit Desk needs | Grok Build | Claude Code |
|---|---|---|
| One-shot task | `grok -p` with `--output-format streaming-json` | `claude -p` with `--output-format stream-json` |
| Live, interruptible session | ACP (`grok agent stdio`) | Claude Agent SDK |
| Desktop tools | `grok mcp add` | `claude mcp add` |
| Verify-before-done workflow | `SKILL.md` skill | `SKILL.md` skill |

Panels, voice, approvals and the safety gates stay the same whichever agent is running. The phases below are written for Grok Build; the Claude Code adapter follows the same tests.

## Phases

Each phase uses an interface that Grok Build already documents, and has a test that decides whether it is done.

### 1. Voice hands off a task (headless mode)

- Orbit Desk runs `grok -p "<task>" --output-format streaming-json` in the project folder you name.
- Events become a progress panel: what it is doing, which files changed, what it is waiting on.
- Starts read-only: no `--always-approve`.

**Done when:** a spoken request such as "find why the date test fails" ends with a spoken summary and a panel that matches the terminal output.

### 2. A live session you can interrupt (ACP)

- Replace one-shot runs with `grok agent stdio` and keep one session open.
- `session/update` chunks drive the panels; barge-in ("stop, try the other file") becomes the next prompt.
- Approval requests are read out and answered by the user, never by Orbit Desk on its own.

**Done when:** a task can be redirected mid-way by voice without losing the session.

### 3. Desktop tools for Grok Build (MCP)

- Orbit Desk exposes a small local MCP server, added the usual way:

```
grok mcp add orbit-desk -- <command that starts the local server>
```

| Tool (draft) | What it returns |
|---|---|
| `look` | what is on the chosen window, as text and structure |
| `act` | performs one click or keystroke |
| `confirm_effect` | `done` or `unverified`, based on what actually changed |
| `show_panel` | puts a result in front of the user |

- Use case: after a UI change, Grok Build opens the app, tries the button, and reports what really happened.
- Money, sign-in and captcha steps stay gated on the desktop side, whoever is asking.

**Done when:** Grok Build can change a small web page and verify the result in a real browser window without a human describing the screen.

### 4. Share the workflow (skills and plugins)

- A `SKILL.md` that teaches when to use `confirm_effect` instead of assuming success.
- Package the MCP server and skill as a plugin, if the result is useful to others.

## How I will judge it

- **Obstacle tasks:** a set of 23 small desktop and web tasks (cookie walls, hover-only menus, icon-only buttons, right-click menus). Pass means the page or window reports the right end state.
- **Same tasks, both agents:** each task is run with either one, so the choice can rest on results.
- **Honesty:** how often something is reported done when it was not. The target is zero.
- **Effort:** time and number of turns from spoken request to verified result.

## What I would bring back

- **Native Windows feedback:** headless, ACP and MCP behaviour on a real Windows desktop, with reproducible reports.
- **Voice-first use:** what breaks when approvals, interruptions and long tasks are spoken rather than typed.
- **Verification cases:** places where "the command succeeded" and "it actually worked" disagree.

## Open questions

- Which event fields in `streaming-json` and ACP updates are stable enough to build panels on?
- How should approvals work when the user is across the room?
- Which hooks are the right place to mirror tool activity to a panel?
