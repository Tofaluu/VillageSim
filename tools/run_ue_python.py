"""
Run a Python script or command directly inside the running Unreal Editor instance.
Usage:
    python tools/run_ue_python.py tools/import_blacksmith_idle.py
    python tools/run_ue_python.py -c "import unreal; print(unreal.Paths.project_dir())"
"""

import sys
import os
import time

UE_PYTHON_PATH = r"C:\Program Files\Epic Games\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python"
if UE_PYTHON_PATH not in sys.path:
    sys.path.append(UE_PYTHON_PATH)

try:
    from remote_execution import RemoteExecution
except ImportError:
    print(f"Error: Could not import remote_execution from {UE_PYTHON_PATH}")
    sys.exit(1)


def format_result(res):
    """The text the CLI prints for one command result (test harnesses parse this)."""
    out = []
    if isinstance(res, dict):
        for entry in res.get("output", []):
            prefix = f"[{entry.get('type')}] " if entry.get("type") else ""
            out.append(f"{prefix}{entry.get('output', '')}".strip())
        if not res.get("success"):
            out.append(f"UE Execution Error: {res.get('result')}")
    return "\n".join(out) + ("\n" if out else "")


class NoEditor(Exception):
    pass


class UESession:
    """One editor connection kept open across many commands (a fresh one costs ~0.8 s, a reused one ~0.02 s).
    Reconnects once if the connection broke (e.g. the editor was restarted); a command still running after
    `timeout` seconds raises TimeoutError, as the old per-call subprocess did."""

    def __init__(self):
        self._rx = None

    def _connect(self):
        self.close()
        rx = RemoteExecution()
        rx.start()
        t0 = time.time()
        while not rx.remote_nodes and time.time() - t0 < 3:
            time.sleep(0.05)
        if not rx.remote_nodes:
            rx.stop()
            raise NoEditor("Error: No running Unreal Editor instance discovered with Python Remote Execution enabled.")
        rx.open_command_connection(rx.remote_nodes[0]["node_id"])
        self._rx = rx

    def close(self):
        if self._rx is not None:
            try:
                self._rx.stop()
            except Exception:
                pass
            self._rx = None

    def _run_once(self, code, timeout):
        import tempfile
        if self._rx is None:
            self._connect()
        self._rx._command_connection._command_channel_socket.settimeout(timeout)
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(code)
            temp_py = f.name
        try:
            return self._rx.run_command(temp_py, exec_mode="ExecuteFile")
        finally:
            os.remove(temp_py)

    def run(self, code, timeout=60):
        """Runs Python code in the editor; returns the same text the CLI would print."""
        for attempt in (0, 1):
            try:
                return format_result(self._run_once(code, timeout))
            except NoEditor as e:
                return str(e) + "\n"
            except TimeoutError:  # = socket.timeout
                self.close()  # a late reply must not be read as the next command's
                raise TimeoutError("editor command still running after %s s" % timeout)
            except (ConnectionError, AttributeError):
                self.close()  # dead connection (editor restarted): reconnect once
                if attempt:
                    raise
            except (OSError, RuntimeError) as e:
                self.close()  # e.g. a garbled reply: never resend (the command may have run), report it as the CLI did
                return "Error: %s\n" % e


def run_in_ue(command_or_file, is_command=False):
    remote_exec = RemoteExecution()
    remote_exec.start()
    time.sleep(0.5)

    nodes = remote_exec.remote_nodes
    if not nodes:
        print("Error: No running Unreal Editor instance discovered with Python Remote Execution enabled.")
        remote_exec.stop()
        sys.exit(1)

    node_id = nodes[0]["node_id"]
    remote_exec.open_command_connection(node_id)

    if is_command:
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(command_or_file)
            temp_py = f.name
        try:
            res = remote_exec.run_command(temp_py, exec_mode="ExecuteFile")
        finally:
            if os.path.exists(temp_py):
                os.remove(temp_py)
    else:
        abs_path = os.path.abspath(command_or_file)
        res = remote_exec.run_command(abs_path, exec_mode="ExecuteFile")

    remote_exec.close_command_connection()
    remote_exec.stop()

    if isinstance(res, dict):
        output_logs = res.get("output", [])
        for entry in output_logs:
            prefix = f"[{entry.get('type')}] " if entry.get("type") else ""
            print(f"{prefix}{entry.get('output', '')}".strip())
        if not res.get("success"):
            print(f"UE Execution Error: {res.get('result')}")
            sys.exit(1)
    return res


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python tools/run_ue_python.py <path_to_script.py> OR -c \"<python_code>\"")
        sys.exit(1)

    if sys.argv[1] == "-c" and len(sys.argv) > 2:
        run_in_ue(sys.argv[2], is_command=True)
    else:
        run_in_ue(sys.argv[1], is_command=False)
