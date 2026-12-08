# grok-compat-probe

**Which Claude Code project files does Grok Build pick up?** One script answers it on your own machine, with **no account and no API key**.

It plants marked files in a throwaway project and a throwaway user profile, then asks `grok inspect --json` and `grok mcp doctor` what they found. Your real profile is not read: `grok` gets a minimal environment whose home folder is the throwaway one.

```
python probe.py --grok /path/to/grok
```

Needs Python 3.9+, git, and a Grok Build binary. No other packages.

## Results: Grok Build 1.0.106 on Windows (2026-12-08)

| Claude Code file | untrusted folder | trusted folder |
|---|---|---|
| `CLAUDE.md` | - | listed |
| `CLAUDE.local.md` | - | listed |
| `.claude/CLAUDE.md` | - | listed |
| `AGENTS.md` | - | listed |
| `.claude/rules/*.md` | - | listed |
| `.claude/skills` | - | listed |
| `.claude/commands` | - | listed |
| `.claude/agents` | listed | listed |
| `.claude/settings.json` hooks | - | listed |
| `.mcp.json` | listed | listed |
| `~/.claude/CLAUDE.md` | listed | listed |
| `~/.claude/skills` | listed | listed |
| `~/.claude/agents` | listed | listed |
| `~/.claude/settings.json` hooks | listed, waits for trust | listed |
| `~/.claude.json` MCP servers | listed | listed |

"Listed" means the file shows up in `grok inspect`. It does not mean a model session used it: that needs an account and is not tested here.

**MCP**, with the tiny server in [`echo_mcp.py`](echo_mcp.py) registered only through `.mcp.json`:

- Untrusted folder: `mcp doctor` refuses to start it, and the server process is indeed never launched.
- Trusted folder: starts, handshake OK (protocol 2025-11-25), 1 tool discovered.

In short, a Claude Code project carries over without edits once the folder is trusted.

## Feedback from the run

1. **`inspect` does not say that a project MCP server is blocked.** In an untrusted folder, `.mcp.json` servers are listed like any other, while user hooks carry `waitsForFolderTrust`. The same flag on MCP servers (and on project agents, which are also listed) would make the report unambiguous.
2. **File names come back in a different letter case on Windows.** Files named `CLAUDE.md` and `AGENTS.md` are reported as `Claude.md` and `Agents.md`. A script that compares paths exactly will think they are missing (the first version of this probe did).
3. **Mixed path separators** in the same report, for example `project\.claude/rules\x.md`. Easy to normalise, but surprising in `--json` output.
4. **`--trust` is hard to discover.** The bundled user guide mentions it, `grok --help` does not list it, `grok inspect --trust` is rejected, and `grok --trust inspect` works.
5. **The Windows binary in the npm package is unsigned:** `Get-AuthenticodeSignature` reports `NotSigned` for `grok.exe` unpacked from `@xai-official/grok-win32-x64@1.0.106`. Some managed PCs block unsigned executables.

## Not tested yet

- A real model session: whether the instructions, skills, hooks and MCP tools are actually used.
- Headless `streaming-json` events and ACP (`grok agent stdio`).
- macOS and Linux.

## Notes

- The "trusted" run sets `GROK_FOLDER_TRUST=0`, only for the throwaway project the script creates. Do not set it for repositories you did not write.
- Independent project, not affiliated with or endorsed by xAI or Anthropic.

This folder is MIT licensed (see `LICENSE` here); the rest of the repository is not.
