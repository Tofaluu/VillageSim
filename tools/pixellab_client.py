"""
Minimal MCP (streamable HTTP) client for the project's `pixellab` MCP server.

Used when the PixelLab tools are configured in ~/.claude.json for this project but are not loaded in the
current Claude Code session (e.g. the server was added after the session started).

The credential is read at runtime from the project's mcpServers.pixellab entry in ~/.claude.json and is only ever
sent to that server's URL. It is never printed or written anywhere.

    python tools/pixellab_client.py list
    python tools/pixellab_client.py call <tool_name> '<json arguments>'
"""
import json
import os
import sys
import urllib.request

PROJECT = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D"


def _server():
    cfg = json.load(open(os.path.expanduser("~/.claude.json"), encoding="utf-8"))
    srv = cfg["projects"][PROJECT]["mcpServers"]["pixellab"]
    return srv["url"], dict(srv.get("headers", {}))


class Client:
    def __init__(self):
        self.url, self.auth_headers = _server()
        self.session = None
        self._id = 0

    def _post(self, payload, expect_response=True):
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            **self.auth_headers,
        }
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, data=json.dumps(payload).encode(), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=600) as r:
            sid = r.headers.get("Mcp-Session-Id")
            if sid:
                self.session = sid
            body = r.read().decode("utf-8", "replace")
            ctype = r.headers.get("Content-Type", "")
        if not expect_response or not body.strip():
            return None
        if "text/event-stream" in ctype:
            msgs = []
            for block in body.split("\n\n"):
                data = "".join(l[5:].strip() for l in block.splitlines() if l.startswith("data:"))
                if data:
                    msgs.append(json.loads(data))
            return msgs[-1] if msgs else None
        return json.loads(body)

    def rpc(self, method, params=None):
        self._id += 1
        msg = {"jsonrpc": "2.0", "id": self._id, "method": method}
        if params is not None:
            msg["params"] = params
        return self._post(msg)

    def start(self):
        r = self.rpc("initialize", {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "claude-code-project-client", "version": "1.0"},
        })
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"}, expect_response=False)
        return r

    def list_tools(self):
        return self.rpc("tools/list", {})["result"]["tools"]

    def call(self, name, arguments):
        return self.rpc("tools/call", {"name": name, "arguments": arguments})


if __name__ == "__main__":
    c = Client()
    c.start()
    if sys.argv[1] == "list":
        for t in c.list_tools():
            print("-", t["name"], ":", (t.get("description") or "").strip().replace("\n", " ")[:160])
            props = (t.get("inputSchema") or {}).get("properties", {})
            if props:
                print("    args:", ", ".join(props.keys()))
    elif sys.argv[1] == "call":
        out = c.call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})
        print(json.dumps(out)[:6000])
