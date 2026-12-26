"""Make ``src/`` importable when a script is run directly (``python scripts/xx.py``)."""

import io
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

for stream in (sys.stdout, sys.stderr):   # a Windows console may not know Vietnamese letters by itself
    if isinstance(stream, io.TextIOWrapper) and not stream.closed:
        stream.reconfigure(encoding="utf-8")
