# Orbit Desk

A voice-driven desktop assistant for Windows that can act on the PC and answer with spatial information panels.

This is a solo project in active development. This repository is an overview; the source is private for now.

[![Demo: asking about a stock and switching to another](demo.gif)](demo.mp4)

*Real recording of the current prototype (Korean market data and weather), trimmed for length, no audio.*

## What it does today

- **Voice conversation** with an always-on microphone and barge-in (you can interrupt it while it speaks).
- **Acts on the PC**: opens and controls apps and a browser, reads the screen, types and clicks.
- **Checks its own work** in several places, for example confirming that an app really launched before saying so.
- **Everyday help**: documents, reminders and scheduled jobs, media control, places and weather.
- **Memory** of facts the user shares, with the ability to forget them.

## What it is working toward

**Panels that carry real information.** Instead of a chat window, answers become translucent panels placed in 3D space: a map with a card per site, a price history with its turning points and the headline behind them, a dossier that gathers sources around one subject. Each panel is composed from real tool output, with no placeholder filler.

Rendering is moving to WebGL (three.js) for real glass transmission, bloom and depth of field, live on a mid-range GPU.

## How it is built

- An LLM agent (currently Claude) makes the decisions and calls tools.
- A Python core, with a Qt desktop shell and web-technology panels.
- Money, sign-in and captcha steps are deliberately gated.

## Status

Prototype. Things break, and some features are switched off until they are verified.
