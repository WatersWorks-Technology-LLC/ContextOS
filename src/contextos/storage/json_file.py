"""Shared JSON loading for small file-backed stores."""
import contextlib
import fcntl
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, Optional


def load_json_dict(path: Path) -> Dict[str, Any]:
    """Load a JSON object; move a corrupt file aside instead of letting the
    next save silently overwrite (and thereby destroy) it."""
    data = load_json_typed(path, dict)
    return data if data is not None else {}


def load_json_typed(path: Path, expected: type) -> Optional[Any]:
    """Load JSON of type ``expected`` (dict/list). Returns None when the file is
    absent; a corrupt or wrong-typed file is moved aside and None returned."""
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, expected):
            return data
    except (OSError, ValueError):
        pass
    try:
        os.replace(path, path.with_name(f"{path.name}.corrupt-{int(time.time() * 1000)}"))
    except OSError:
        pass
    return None


def atomic_write_json(path: Path, data: Any) -> None:
    """Write JSON via a unique temp file + atomic replace so readers never see
    a half-written file."""
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=f"{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


@contextlib.contextmanager
def file_lock(path: Path):
    """Exclusive inter-process lock on ``<path>.lock`` for read-modify-write cycles."""
    lock_path = path.with_name(path.name + ".lock")
    with open(lock_path, "w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)
