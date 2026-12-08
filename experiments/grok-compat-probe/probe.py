"""Which Claude Code project files does Grok Build pick up? No account or API key needed.

Plants marked files in a throwaway project and a throwaway user profile, then asks `grok inspect --json`
and `grok mcp doctor` what they found. Your real profile is not read: grok gets a minimal environment
whose home folder is the throwaway one.

    python probe.py --grok /path/to/grok
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

HOOK = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "echo {mark}"}]}]}}


def skill(name):
    return f"---\nname: {name}\ndescription: probe skill {name}\n---\nDo nothing.\n"


def agent(name):
    return f"---\nname: {name}\ndescription: probe agent {name}\n---\nDo nothing.\n"


def mcp(name, mark=None):
    args = [str(HERE / "echo_mcp.py")] + ([str(mark)] if mark else [])
    return {"mcpServers": {name: {"command": sys.executable, "args": args}}}


# (label, where, relative path, file text, marker to look for, section of the inspect report)
def planted(mark=None):
    hook = lambda mark: json.dumps(HOOK).replace("{mark}", mark)
    return [
        ("CLAUDE.md", "project", "CLAUDE.md", "rule\n", "CLAUDE.md", "projectInstructions"),
        ("CLAUDE.local.md", "project", "CLAUDE.local.md", "rule\n", "CLAUDE.local.md", "projectInstructions"),
        (".claude/CLAUDE.md", "project", ".claude/CLAUDE.md", "rule\n", ".claude/CLAUDE.md", "projectInstructions"),
        ("AGENTS.md", "project", "AGENTS.md", "rule\n", "AGENTS.md", "projectInstructions"),
        (".claude/rules/*.md", "project", ".claude/rules/zz-probe-rule.md", "rule\n", "zz-probe-rule", "projectInstructions"),
        (".claude/skills", "project", ".claude/skills/zz-proj-skill/SKILL.md", skill("zz-proj-skill"), "zz-proj-skill", "skills"),
        (".claude/commands", "project", ".claude/commands/zz-proj-cmd.md", "Do nothing.\n", "zz-proj-cmd", "skills"),
        (".claude/agents", "project", ".claude/agents/zz-proj-agent.md", agent("zz-proj-agent"), "zz-proj-agent", "agents"),
        (".claude/settings.json hooks", "project", ".claude/settings.json", hook("zz-proj-hook"), "zz-proj-hook", "hooks"),
        (".mcp.json", "project", ".mcp.json", json.dumps(mcp("zz-proj-mcp", mark)), "zz-proj-mcp", "mcpServers"),
        ("~/.claude/CLAUDE.md", "home", ".claude/CLAUDE.md", "rule\n", "zz-home", "projectInstructions"),
        ("~/.claude/skills", "home", ".claude/skills/zz-home-skill/SKILL.md", skill("zz-home-skill"), "zz-home-skill", "skills"),
        ("~/.claude/agents", "home", ".claude/agents/zz-home-agent.md", agent("zz-home-agent"), "zz-home-agent", "agents"),
        ("~/.claude/settings.json hooks", "home", ".claude/settings.json", hook("zz-home-hook"), "zz-home-hook", "hooks"),
        ("~/.claude.json MCP", "home", ".claude.json", json.dumps(mcp("zz-home-mcp")), "zz-home-mcp", "mcpServers"),
    ]


def clean_env(home, trust_off):
    keep = ("SystemRoot", "SystemDrive", "COMSPEC", "PATHEXT", "PATH", "LANG")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP", "TMPDIR"):
        env[key] = str(home)
    env["GROK_HOME"] = str(home / ".grok")
    if trust_off:
        env["GROK_FOLDER_TRUST"] = "0"         # only ever used on the throwaway project made here
    return env


def run(grok, args, cwd, env):
    done = subprocess.run([grok, *args], cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)
    return done.returncode, done.stdout, done.stderr


def found(report, section, marker, label):
    """'-' not listed, 'listed', or 'listed, waits for trust' (the report's own flag)."""
    for item in report.get(section) or []:
        text = json.dumps(item, ensure_ascii=False).replace("\\\\", "/")
        if section == "projectInstructions":
            path = str(item.get("path", "")).replace("\\", "/").lower()      # Windows may report another letter case
            wanted = {"CLAUDE.md": "/project/claude.md", ".claude/CLAUDE.md": "/project/.claude/claude.md",
                      "~/.claude/CLAUDE.md": "/home/.claude/claude.md", "AGENTS.md": "/project/agents.md",
                      "CLAUDE.local.md": "/project/claude.local.md"}.get(label, marker.lower())
            hit = wanted in path
        else:
            hit = marker in text
        if hit:
            return "listed, waits for trust" if item.get("waitsForFolderTrust") else "listed"
    return "-"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--grok", default=shutil.which("grok"), help="path to the grok binary")
    parser.add_argument("--dump", help="also write the raw JSON reports into this folder")
    args = parser.parse_args()
    if not args.grok:
        sys.exit("grok not found: pass --grok /path/to/grok")
    grok = str(Path(args.grok).resolve())

    root = Path(tempfile.mkdtemp(prefix="grok_probe_"))
    try:
        project, home = root / "project", root / "home"
        project.mkdir()
        home.mkdir()
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        mark = root / "mcp_started.txt"
        for _, where, rel, text, _, _ in planted(mark):
            path = (project if where == "project" else home) / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")

        reports = {}
        for mode, trust_off in (("untrusted", False), ("trusted", True)):
            code, out, err = run(grok, ["inspect", "--json"], project, clean_env(home, trust_off))
            if code != 0:
                sys.exit(f"grok inspect failed ({code}): {err.strip()[:500]}")
            reports[mode] = json.loads(out)

        version = reports["trusted"].get("grokVersion", "?")
        print(f"grok {version} on {sys.platform}\n")
        print("| Claude Code file | untrusted folder | trusted folder |")
        print("|---|---|---|")
        for label, _, _, _, marker, section in planted():
            cells = [found(reports[m], section, marker, label) for m in ("untrusted", "trusted")]
            print(f"| `{label}` | {cells[0]} | {cells[1]} |")

        print()
        for mode, trust_off in (("untrusted", False), ("trusted", True)):
            mark.unlink(missing_ok=True)
            code, out, err = run(grok, ["mcp", "doctor", "zz-proj-mcp", "--json"], project, clean_env(home, trust_off))
            started = "yes" if mark.exists() else "no"
            print(f"mcp doctor, {mode} folder: exit {code}, project server process started: {started}")
            try:
                for server in json.loads(out).get("servers", []):
                    for check in server.get("checks", []):
                        detail = check.get("detail", "").replace(sys.executable, "python")
                        print(f"  {'ok ' if check.get('passed') else 'no '} {check.get('label')}  {detail}")
            except ValueError:
                print(" ", (out or err).strip()[:300])
        if args.dump:
            out_dir = Path(args.dump)
            out_dir.mkdir(parents=True, exist_ok=True)
            for mode, report in reports.items():
                (out_dir / f"inspect_{mode}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
