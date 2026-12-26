"""Thử trọn đường, từ micro tới tin nhắn, trên một máy tính bất kỳ và không cần phần cứng nào.

    python scripts/thu_tron_duong.py            chạy thử chừng hai phút, rồi mở trang của trại cho xem
    python scripts/thu_tron_duong.py --thoi     chạy thử xong thì thôi, không mở trang

Bốn máy ghi giả lập chạy đúng chương trình nạp vào bo thật (may_ghi/main.py), nghe tiếng ong thật có trong kho, gửi về trạm
qua HTTP thật. Trạm nghe bằng mô hình phát hành rồi nhắn. Mỗi bản ghi mẫu dài một phút được phát lặp lại, nên đây là phép
thử đường đi, không phải phép đo độ chính xác. Trong bốn tổ có một tổ mà máy bỏ sót: nhóm để nguyên cho thấy.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import os
import socket
import sys
import tempfile
import threading
import time
from array import array
from datetime import datetime, timedelta
from pathlib import Path

import _bootstrap  # noqa: F401
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "may_ghi"), str(ROOT / "web")]
EPOCH = datetime(1970, 1, 1)
KEY, WIFI = "thu-tron-duong", ("Trai ong", "mat ong")
HEALTHY = 12   # hours: the sound that each hive is compared with
# the hive as the keeper calls it, its zone, the real hive whose sound is played: while it was in order, and from then on
HIVES = [
    ("Tổ 1", "Khu Đồi", "s1-queenright0", "s1-queenright3", "có chúa, đàn yên"),
    ("Tổ 2", "Khu Đồi", "s3-queenright0", "s3-queenless1", "mất chúa"),
    ("Tổ 3", "Khu Vườn", "s4-queenright0", "s4-rejecting2", "chúa mới chưa được nhận"),
    ("Tổ 4", "Khu Vườn", "s4-queenright0", "s4-queenless1", "mất chúa"),
]
LAMP = {"ok": "xanh", "watch": "vàng", "alarm": "đỏ", "none": "chưa có"}


def played(name: str) -> np.ndarray:
    """The two sample minutes of a hive in one state, one after the other, as the microphone of a recorder gives them."""
    import soundfile as sf
    from scipy.signal import resample_poly

    minutes = []
    for path in sorted((ROOT / "web" / "static" / "samples").glob(f"{name}-*.ogg")):
        y, rate = sf.read(str(path), always_2d=True)
        minutes.append(resample_poly(y[:, 0], 16_000, rate)[:60 * 16_000])
    return np.round(np.clip(np.concatenate(minutes), -1, 1) * 32767).astype("<i4") << 12


class Hive:
    """One hive with its recorder: a made-up board, a real card in a folder."""

    def __init__(self, name: str, zone: str, well: str, later: str, truth: str, card: Path, address: str, now: float):
        from gia_lap import World, quickly

        self.name, self.zone, self.truth, self.card = name, zone, truth, card
        self.well, self.later = played(well), played(later)
        card.mkdir(parents=True)
        (card / "may-ghi.txt").write_text(f"to = {name}\nkhu = {zone}\nkhoe = 1\nphut = 1\nwifi = {WIFI[0]}\nmatkhau = {WIFI[1]}\ntram = {address}\nkhoa = {KEY}\n", encoding="utf-8")
        self.changed = now + HEALTHY * 3600
        self.world = World(now, sound=self.sound, viper=quickly)
        self.world.wifi = WIFI

    def sound(self, first: int, n: int) -> array:
        """A minute of one sample, then a minute of the other: what a recording holds depends on the hour, as in a real hive."""
        bees = self.well if self.world.now < self.changed else self.later
        hour = int(self.world.now // 3600)
        return array("i", bees[(np.arange(first, first + n) % (60 * 16_000) + hour * 60 * 16_000) % len(bees)].tobytes())

    def until(self, program: str, moment: float) -> None:
        while self.world.now < moment:
            with contextlib.redirect_stdout(io.StringIO()):   # its own notes go to nhat-ky.txt on its card
                self.world.start(program, str(self.card))


def serve(yard: Path, clock: dict, port: int) -> str:
    """The station's web server, as scripts/tram.py --web opens it, with a key for the recorders."""
    import uvicorn
    from server import create_app

    os.environ.update(NGHE_TO_TRAI=str(yard), NGHE_TO_KHOA=KEY)
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(create_app(now=lambda: EPOCH + timedelta(seconds=int(clock["now"]))), host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    return f"127.0.0.1:{port}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thoi", action="store_true", help="chạy thử xong thì thôi, không mở trang")
    ap.add_argument("--to", type=int, default=4, choices=range(1, 5), help="số tổ (mặc định 4)")
    ap.add_argument("--gio", type=int, default=24, help="số giờ sau khi có chuyện (mặc định 24, ít nhất 8)")
    a = ap.parse_args()
    from beehive.inference import HiveAnalyzer
    from beehive.station import Station

    hours = max(8, a.gio)
    folder = Path(tempfile.mkdtemp(prefix="nghe-to-"))
    yard = folder / "trai"
    yard.mkdir()
    end = datetime.now().replace(minute=0, second=0, microsecond=0)
    clock = {"now": (end - EPOCH).total_seconds() - (HEALTHY + hours) * 3600 + 1200}
    say = lambda text: print(f"[{EPOCH + timedelta(seconds=clock['now']):%d/%m %H:%M}] {text}", flush=True)
    program = (ROOT / "may_ghi" / "main.py").read_text(encoding="utf-8")
    print("Thử trọn đường: máy ghi giả lập, tiếng ong thật, mạng thật, trạm và mô hình thật. Thời gian được tua nhanh.\n", flush=True)
    address = serve(yard, clock, 8010)
    hives = [Hive(*h, folder / f"the-{i + 1}", address, clock["now"]) for i, h in enumerate(HIVES[:a.to])]
    station = Station(yard, HiveAnalyzer.load(), {}, now=lambda: EPOCH + timedelta(seconds=clock["now"]), morning=None, page=f"http://{address}")
    say(f"Bật {len(hives)} máy ghi. Mười hai giờ đầu là tiếng lúc khỏe của từng tổ.")
    for hour in range(HEALTHY + hours):
        if hour == HEALTHY:
            say("Từ giờ này: " + "; ".join(f"{h.name.lower()} {h.truth}" for h in hives) + ".")
        clock["now"] += 3600
        for h in hives:
            h.until(program, clock["now"])
        came = (EPOCH + timedelta(seconds=clock["now"])).timestamp() - 600
        for path in yard.rglob("*.wav"):   # the disk knows the true time, the station waits until a file has lain still for a while
            os.utime(path, (came, came))
        for message in station.turn():
            say("TIN NHẮN  " + message["title"] + "".join(f"\n{'':14}{line}" for line in message["text"].split("\n")))
    kept, came = (len(list(where.rglob("*.wav"))) for where in (folder, yard))
    print(f"\nSau {HEALTHY + hours} giờ: {kept - came} bản ghi nằm trên thẻ, {came} bản đã về tới trạm.\n")
    print(f"{'':2}{'Tổ':22}{'Sổ của bộ dữ liệu ghi':28}{'Đèn':10}Đúng không")
    for h in hives:
        lamp = station.book["hives"][f"{h.zone}/{h.name}"]["now"]["lamp"]
        right = (lamp == "ok") == (h.truth == HIVES[0][4])
        print(f"{'':2}{h.name + ', khu' + h.zone[3:]:22}{h.truth:28}{LAMP[lamp]:10}{'đúng' if right else 'máy bỏ sót' if lamp == 'ok' else 'máy báo nhầm'}")
    print("\nMột tổ bị bỏ sót là chuyện có thật: máy bỏ sót 35 trong 100 giờ có vấn đề (README, phần Giới hạn)." if a.to == 4 else "")
    if a.thoi:
        return 0 if kept == 2 * came else 1
    print(f"Trang của trại: http://{address}   Mở bằng trình duyệt, bấm Trại của tôi. Bấm Ctrl+C để thôi.", flush=True)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
