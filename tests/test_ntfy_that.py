"""The station's word of its own silence, left with a real ntfy server: ``NTFY_THAT=http://127.0.0.1:8090`` (GitHub starts one; .github/workflows/tests.yml)."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from pathlib import Path
from uuid import uuid4

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beehive.station import ntfy  # noqa: E402

SERVER = os.environ.get("NTFY_THAT", "")


@pytest.mark.skipif(not SERVER, reason="NTFY_THAT names no server")
def test_a_real_server_holds_the_word_back_replaces_it_and_delivers_it():
    topic, word = f"trai-{uuid4().hex[:8]}", lambda n: {"title": f"Trạm im từ {n}", "text": f"Mất điện, mất mạng hoặc máy trạm đã tắt ({n}).", "link": "http://192.168.1.20:8000/#hom-nay"}
    way = ntfy(f"{SERVER}/{topic}")

    def there(waiting: bool) -> list[dict]:
        with urllib.request.urlopen(f"{SERVER}/{topic}/json?poll=1&since=all{'&scheduled=1' if waiting else ''}", timeout=20) as answer:
            return [m for line in answer.read().decode("utf-8").splitlines() if (m := json.loads(line))["event"] == "message"]

    for hour in (14, 15, 16):
        way.leave("tram-1", word(hour), 720)
    way.leave("tram-2", word("trại bên"), 720)                    # another yard on the same channel
    assert there(waiting=False) == []
    waiting = {m["title"]: m for m in there(waiting=True)}
    assert set(waiting) == {"Trạm im từ 16", "Trạm im từ trại bên"}   # each hour's word has taken the place of the one before
    last = waiting["Trạm im từ 16"]
    assert abs(last["time"] - time.time() - 720 * 60) < 120 and last["message"] == word(16)["text"] and last["click"] == word(16)["link"] and last["priority"] == 4
    way.leave("tram-1")                                           # stopped by hand
    assert [m["title"] for m in there(waiting=True)] == ["Trạm im từ trại bên"]

    way.leave("tram-1", word("17"), 1)                            # and one that nobody holds back
    for _ in range(24):
        time.sleep(5)
        if there(waiting=False):
            break
    assert [m["title"] for m in there(waiting=False)] == ["Trạm im từ 17"]
