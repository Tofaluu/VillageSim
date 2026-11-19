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
    root = Path(__file__).resolve().parents[1]
    if (root / ".git").is_file():  # Git worktree: share the main checkout's lock.
        worktrees = subprocess.check_output(
            ["git", "-C", str(root), "worktree", "list", "--porcelain", "-z"]
        )
        main = worktrees.split(b"\0", 1)[0].removeprefix(b"worktree ")
        root = Path(os.fsdecode(main))
    return root / "Saved" / "agent.lock"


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
                detail = f'{holder["agent"]} has held the lock since {holder["started_at"]} ({holder["activity"]})'
            except (KeyError, TypeError, ValueError) as error:
                raise SystemExit(f"Invalid agent lock {path}: {error}") from error
            if not expired:
                raise SystemExit(detail + ". Try again when their work finishes.")
            print(f"Taking stale lock: {detail}.", file=sys.stderr)

        owner = {
            "agent": agent or os.environ.get("VILLAGE_AGENT") or getpass.getuser(),
            "started_at": now.isoformat(),
            "activity": activity,
            "token": token,
        }
        pending = path.with_suffix(".lock.tmp")
        pending.write_text(json.dumps(owner, indent=2) + "\n", encoding="utf-8")
        pending.replace(path)

    _active.held = True
    try:
        yield
    finally:
        _active.held = False
        with _serialize_updates(path):
            holder = _read(path)
            if holder is not None and holder.get("token") == token:
                path.unlink()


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
    with agent_lock(args.activity):
        return subprocess.run(args.command).returncode


if __name__ == "__main__":
    raise SystemExit(main())
