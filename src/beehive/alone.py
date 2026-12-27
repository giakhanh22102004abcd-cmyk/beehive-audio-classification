"""One station for one yard.

Two of them would send every message twice and write over each other's notebook. It happens by a second start by hand while the
station that starts with the computer already runs, or by two computers that share the yard's folder. The lock is the operating
system's own: it is gone with the program, however that ended, so nobody ever has to take it away.
"""

from __future__ import annotations

import errno
import os
import sys
from pathlib import Path
from typing import IO

FILE = ".tram-dang-chay"


def alone(yard: Path) -> IO[str] | None:
    """The lock of a yard, held until it is closed; None when another station holds it."""
    try:
        held = (yard / FILE).open("a", encoding="utf-8")
    except OSError:   # a disk that cannot be written to: the station has its own words for that
        return Path(os.devnull).open(encoding="utf-8")
    try:
        if sys.platform == "win32":
            import msvcrt

            held.seek(0)
            msvcrt.locking(held.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as refused:
        if refused.errno in (errno.EAGAIN, errno.EACCES):
            held.close()
            return None
    return held   # also on a share that knows no locks: better two stations than none
