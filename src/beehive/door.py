"""Who may look into the yard: six digits, asked once on every phone.

The station's page shows the notebook of every hive and plays what the microphones have heard, voices beside the box included, and it takes
down what was found in a hive. So on the yard's Wi-Fi it opens only to phones that have given the yard's code once; the computer that runs
the station needs none. A phone that has given it keeps a ticket (a cookie) and is not asked again.

Code and ticket lie in one file in the yard's folder: whoever can read that folder has the recordings already. The code travels over the
Wi-Fi as it is, like everything on a page without https: it keeps the curious out, not somebody who taps the network. Standard library only.
"""

from __future__ import annotations

import hmac
import json
import secrets
import time
from collections import deque
from collections.abc import Callable
from pathlib import Path

from .openings import text_of, whole

FILE = "so-khoa.json"
DIGITS = 6
TRIES, WINDOW = 10, 600.0   # wrong codes in so many seconds, from all visitors together: going through a million codes takes nearly two years


def keys(yard: Path, fresh: bool = False) -> dict[str, str]:
    """The yard's code and ticket, made at the first call. ``fresh``: new ones, so that every phone is asked again. A file that is there and
    cannot be read raises ``OSError``: a new code would shut out every phone."""
    path = Path(yard) / FILE
    if not fresh:
        try:
            kept = json.loads(text_of(path) or "{}")
            if str(kept["ma"]).isdigit() and len(kept["ma"]) == DIGITS and len(kept["the"]) >= 32:
                return {"ma": kept["ma"], "the": kept["the"]}
        except (ValueError, KeyError, TypeError):
            pass
    made = {"ma": f"{secrets.randbelow(10 ** DIGITS):0{DIGITS}d}", "the": secrets.token_urlsafe(32)}
    whole(path, json.dumps(made, indent=1) + "\n")
    return made


def spaced(code: str) -> str:
    """As people read it out: 482 913."""
    return f"{code[:3]} {code[3:]}"


class TooMany(Exception):
    """Too many wrong codes: nobody new is let in for ``wait`` seconds."""

    def __init__(self, wait: float):
        super().__init__(wait)
        self.wait = max(1, round(wait))


class Door:
    def __init__(self, code: str, ticket: str, clock: Callable[[], float] = time.monotonic):
        self.code, self.ticket, self.clock = code, ticket, clock
        self.wrong: deque[float] = deque(maxlen=TRIES)

    def knows(self, ticket: str) -> bool:
        return hmac.compare_digest(ticket.encode(), self.ticket.encode())

    def let_in(self, given: str) -> bool:
        """Is this the yard's code? Blanks do not count. Raises ``TooMany`` once ``TRIES`` wrong ones have come within ``WINDOW``."""
        now = self.clock()
        if len(self.wrong) == TRIES and now - self.wrong[0] < WINDOW:
            raise TooMany(WINDOW - (now - self.wrong[0]))
        if hmac.compare_digest("".join(given.split()).encode(), self.code.encode()):
            return True
        self.wrong.append(now)
        return False
