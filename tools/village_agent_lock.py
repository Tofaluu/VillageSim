"""Coordinate access to the editor, Unreal builds and Ollama across cooperating tools."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from functools import wraps
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import local
from uuid import uuid4

if os.name == "nt":
    import msvcrt
else:
    import fcntl


_active = local()
_max_age = timedelta(hours=2)


def _lock_path():
    # One lock per machine, shared with a sibling project (its tools/agent_lock.py imports this module).
    override = os.environ.get("AGENT_LOCK_PATH")
    if override:
        return Path(override).resolve()
    if os.name == "nt":
        return Path(os.environ["LOCALAPPDATA"]) / "suite-lock" / "agent.lock"
    return Path.home() / ".suite-lock" / "agent.lock"


def _alive(pid):
    if os.name == "nt":
        # os.kill(pid, 0) would terminate the process on Windows.
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.restype = wintypes.HANDLE
        handle = kernel.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
        if not handle:
            return ctypes.get_last_error() != 87  # ERROR_INVALID_PARAMETER: no such process
        try:
            return kernel.WaitForSingleObject(wintypes.HANDLE(handle), 0) != 0  # 0: it has exited
        finally:
            kernel.CloseHandle(wintypes.HANDLE(handle))
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def _now():
    return datetime.now(timezone.utc)


@contextmanager
def _serialize_updates(path):
    # Keep the guard inode in place. The OS releases its lock even if this process dies.
    with path.with_suffix(".lock.guard").open("a+b", buffering=0) as guard:
        guard.seek(0)
        if os.name == "nt":
            msvcrt.locking(guard.fileno(), msvcrt.LK_LOCK, 1)
        else:
            fcntl.flock(guard.fileno(), fcntl.LOCK_EX)
        yield


def _read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (UnicodeError, ValueError) as error:
        raise SystemExit(f"Invalid agent lock {path}: {error}") from error


def _write(path, owner):
    pending = path.with_suffix(".lock.tmp")
    pending.write_text(json.dumps(owner, indent=2) + "\n", encoding="utf-8")
    pending.replace(path)


@contextmanager
def agent_lock(activity, *, agent=None):
    """Acquire the shared lease or exit before using the editor or model."""
    if getattr(_active, "held", False):
        yield  # A benchmark can invoke an eval's main() in the same thread.
        return

    path = _lock_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    token = uuid4().hex
    with _serialize_updates(path):
        now = _now()
        holder = _read(path)
        if holder is not None:
            try:
                started = datetime.fromisoformat(holder["started_at"])
                expired = now - started > _max_age
                # Records written before pids were recorded expire by age only.
                pids = [holder[key] for key in ("pid", "command_pid") if key in holder]
                dead = bool(pids) and not any(_alive(pid) for pid in pids)
                detail = f'{holder["agent"]} has held the lock since {holder["started_at"]} ({holder["activity"]})'
            except (KeyError, TypeError, ValueError) as error:
                raise SystemExit(f"Invalid agent lock {path}: {error}") from error
            if not expired and not dead:
                raise SystemExit(detail + ". Try again when their work finishes.")
            reason = "stale lock" if expired else "dead holder's lock (its processes are gone)"
            print(f"Taking {reason}: {detail}.", file=sys.stderr)

        _write(path, {
            "agent": agent or os.environ.get("AGENT_NAME") or os.environ.get("VILLAGE_AGENT") or getpass.getuser(),
            "pid": os.getpid(),
            "started_at": now.isoformat(),
            "activity": activity,
            "token": token,
        })

    _active.held = True
    _active.lease = path, token
    try:
        yield
    finally:
        _active.held = False
        _active.lease = None
        with _serialize_updates(path):
            holder = _read(path)
            if holder is not None and holder.get("token") == token:
                path.unlink()


def _record_command(pid):
    """Add the command's pid, so a lease outlives a killed launcher while its command still runs."""
    path, token = _active.lease
    with _serialize_updates(path):
        holder = _read(path)
        if holder is not None and holder.get("token") == token:
            _write(path, dict(holder, command_pid=pid))


def locked_suite(main):
    @wraps(main)
    def run(*args, **kwargs):
        with agent_lock(Path(main.__code__.co_filename).name):
            return main(*args, **kwargs)
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("activity")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command:
        parser.error("supply a command to run while holding the lock")
    with agent_lock(args.activity), subprocess.Popen(args.command) as command:
        try:
            _record_command(command.pid)
            return command.wait()
        except BaseException:
            # As subprocess.run does: never release the lease while the command still runs.
            command.kill()
            command.wait()
            raise


if __name__ == "__main__":
    raise SystemExit(main())
