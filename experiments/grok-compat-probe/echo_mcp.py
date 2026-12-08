"""A tiny stdio MCP server with one harmless tool (standard library only)."""
import json
import sys

TOOL = {"name": "probe_ping", "description": "Returns pong.", "inputSchema": {"type": "object", "properties": {}}}


def reply(message_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": message_id, "result": result}) + "\n")
    sys.stdout.flush()


def main():
    if len(sys.argv) > 1:                      # leave a mark so the probe can tell whether this server was started
        with open(sys.argv[1], "a", encoding="utf-8") as mark:
            print("started", file=mark)
    for line in sys.stdin:
        try:
            message = json.loads(line)
        except ValueError:
            continue
        method, message_id = message.get("method"), message.get("id")
        if message_id is None:
            continue
        if method == "initialize":
            version = message.get("params", {}).get("protocolVersion", "2025-06-18")
            reply(message_id, {"protocolVersion": version, "capabilities": {"tools": {}},
                               "serverInfo": {"name": "probe-echo", "version": "0.1"}})
        elif method == "tools/list":
            reply(message_id, {"tools": [TOOL]})
        elif method == "tools/call":
            reply(message_id, {"content": [{"type": "text", "text": "pong"}]})
        else:
            reply(message_id, {})


if __name__ == "__main__":
    main()
