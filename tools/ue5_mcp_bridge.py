"""
Bridge connecting Antigravity stdio MCP transport to Unreal Engine 5.8 HTTP MCP server.
Filters out unsupported notifications (such as notifications/roots/list_changed) so UE5
does not reject the connection with HTTP 400 Bad Request.
"""

import sys
import socket
import json
import re

HOST = "127.0.0.1"
PORT = 8000

class UE5McpBridge:
    def __init__(self, host=HOST, port=PORT):
        self.host = host
        self.port = port
        self.session_id = None

    def log(self, msg):
        sys.stderr.write(f"[UE5-MCP-Bridge] {msg}\n")
        sys.stderr.flush()

    def handle_request(self, req):
        method = req.get("method")
        req_id = req.get("id")
        is_notification = (req_id is None)

        if is_notification:
            # Only forward notifications supported by UE5 ModelContextProtocolServer
            if method in ("notifications/initialized", "notifications/cancelled"):
                self._send_http(req, is_notification=True)
            else:
                self.log(f"Swallowed unsupported notification: {method}")
            return None

        # Ping can be answered directly or forwarded
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        return self._send_http(req, is_notification=False)

    def _send_http(self, req, is_notification=False):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(60.0)
            s.connect((self.host, self.port))
        except Exception as e:
            self.log(f"Connection failed: {e}")
            if not is_notification:
                return {
                    "jsonrpc": "2.0",
                    "id": req.get("id"),
                    "error": {
                        "code": -32000,
                        "message": f"Cannot connect to UE5 MCP server on {self.host}:{self.port}. Is Unreal Editor running?"
                    }
                }
            return None

        body_bytes = json.dumps(req).encode("utf-8")
        headers = [
            "POST /mcp HTTP/1.1",
            f"Host: {self.host}:{self.port}",
            "Content-Type: application/json",
            f"Content-Length: {len(body_bytes)}"
        ]
        if self.session_id and req.get("method") != "initialize":
            headers.append(f"Mcp-Session-Id: {self.session_id}")

        request_data = "\r\n".join(headers).encode("utf-8") + b"\r\n\r\n" + body_bytes
        s.sendall(request_data)

        if is_notification:
            try:
                s.recv(1024)
            except Exception:
                pass
            s.close()
            return None

        buf = b""
        headers_parsed = False
        content_length = None
        is_sse = False

        try:
            while True:
                chunk = s.recv(4096)
                if not chunk:
                    break
                buf += chunk

                if not headers_parsed and b"\r\n\r\n" in buf:
                    header_bytes, body_bytes_initial = buf.split(b"\r\n\r\n", 1)
                    header_text = header_bytes.decode("iso-8859-1")
                    headers_parsed = True

                    # Extract session id if present
                    m_sess = re.search(r"Mcp-Session-Id:\s*([a-f0-9]+)", header_text, re.I)
                    if m_sess:
                        self.session_id = m_sess.group(1)

                    if "text/event-stream" in header_text.lower():
                        is_sse = True

                    m_len = re.search(r"Content-Length:\s*(\d+)", header_text, re.I)
                    if m_len:
                        content_length = int(m_len.group(1))

                if headers_parsed:
                    if is_sse:
                        body_text = buf.split(b"\r\n\r\n", 1)[1].decode("utf-8", errors="replace")
                        if "\n\n" in body_text or "\r\n\r\n" in body_text:
                            for part in re.split(r"\r?\n\r?\n", body_text):
                                for line in part.splitlines():
                                    if line.startswith("data:"):
                                        try:
                                            parsed = json.loads(line[5:].strip())
                                            if parsed.get("id") == req.get("id"):
                                                s.close()
                                                return parsed
                                        except Exception:
                                            pass
                    elif content_length is not None:
                        body_bytes = buf.split(b"\r\n\r\n", 1)[1]
                        if len(body_bytes) >= content_length:
                            s.close()
                            return json.loads(body_bytes.decode("utf-8"))
        except Exception as e:
            self.log(f"Error reading response: {e}")
        finally:
            try:
                s.close()
            except Exception:
                pass

        # Fallback parse if stream closed
        try:
            body_bytes = buf.split(b"\r\n\r\n", 1)[1]
            return json.loads(body_bytes.decode("utf-8"))
        except Exception:
            return {
                "jsonrpc": "2.0",
                "id": req.get("id"),
                "error": {
                    "code": -32603,
                    "message": "Failed to parse response from UE5 MCP server"
                }
            }

def main():
    bridge = UE5McpBridge()
    # Read newline-delimited JSON-RPC from stdin
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception as e:
            sys.stderr.write(f"[UE5-MCP-Bridge] JSON decode error: {e}\n")
            continue

        resp = bridge.handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
