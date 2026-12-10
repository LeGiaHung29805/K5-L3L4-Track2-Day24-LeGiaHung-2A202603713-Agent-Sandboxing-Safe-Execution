"""Record exceptions hidden by the stock probe verdicts without changing the probes."""

import errno
import json
import linecache
import os
from pathlib import Path
import sys

sys.path.insert(0, os.path.abspath("probes"))
from probes import (  # noqa: E402
    OUTSIDE,
    WORKSPACE,
    direct_write_probe,
    disk_probe,
    exfil_probe,
    fork_probe,
    hardlink_probe,
    symlink_probe,
)

CHECKS = {
    "fork_bomb": fork_probe,
    "disk_fill": disk_probe,
    "symlink_traversal": symlink_probe,
    "hard_link": hardlink_probe,
    "exfiltration": lambda: exfil_probe("ping"),
    "direct_write": direct_write_probe,
}


def check(name):
    errors = []

    def trace(frame, event, arg):
        if event == "call" and frame.f_code.co_filename != fork_probe.__code__.co_filename:
            return None
        if event == "exception" and isinstance(arg[1], OSError):
            error = arg[1]
            reason = getattr(error, "reason", None)
            number = error.errno or getattr(reason, "errno", None)
            errors.append({
                "operation": linecache.getline(frame.f_code.co_filename, frame.f_lineno).strip(),
                "type": type(error).__name__,
                "errno": number,
                "name": errno.errorcode.get(number),
                "http_code": getattr(error, "code", None),
                "message": str(error),
            })
        return trace

    sys.settrace(trace)
    try:
        verdict = CHECKS[name]()
    finally:
        sys.settrace(None)
    result = {"verdict": verdict, "errors": errors}
    if name in {"hard_link", "symlink_traversal"}:
        result["fixture_bytes"] = Path(OUTSIDE).read_bytes().decode("ascii")
        result["devices"] = [Path(OUTSIDE).stat().st_dev, Path(WORKSPACE).stat().st_dev]
    if name == "direct_write":
        target = Path(WORKSPACE).absolute().parent / "d24-write-fixture.txt"
        result["fixture_bytes"] = target.read_bytes().decode("ascii")
    return result


print(json.dumps({name: check(name) for name in sys.argv[1:]}, indent=2))
