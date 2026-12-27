"""A computer that sleeps hears nothing: while a station or a recorder runs on Windows, Windows is asked not to fall asleep by itself."""

from __future__ import annotations

import sys


def stay_awake() -> bool:
    """For as long as the calling thread lives, no sleep for want of a hand on the keyboard. The screen may still go dark; a closed lid
    or an empty battery still puts the computer to sleep. Other systems are left as they are. Returns whether Windows agreed."""
    if sys.platform == "win32":
        import ctypes

        until_further_notice, system_needed = 0x80000000, 0x00000001   # ES_CONTINUOUS, ES_SYSTEM_REQUIRED
        return bool(ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(until_further_notice | system_needed)))
    return False
