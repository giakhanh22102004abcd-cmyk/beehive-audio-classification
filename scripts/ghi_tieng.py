"""Ghi tiếng từ các micro cắm vào máy tính này, cất vào đúng thư mục của từng tổ để trạm nghe. Không phải đi lấy thẻ nhớ.

    python scripts/ghi_tieng.py                                      xem máy đang có những micro nào
    python scripts/ghi_tieng.py D:/trai "Khu A/To 1=1-1.2" --thu     nghe thử một phút trước khi đậy nắp thùng
    python scripts/ghi_tieng.py D:/trai "Khu A/To 1=1-1.2" "Khu A/To 2=1-1.3"     mỗi giờ năm phút, tới khi bấm Ctrl+C
    python scripts/ghi_tieng.py D:/trai "Khu A/To 1=1-1.2" --khoe    vừa mở tổ thấy chúa và trứng mới: 12 bản đầu là tiếng lúc khỏe

Bên trái dấu bằng là thư mục của tổ, bên phải là cổng USB, số, hoặc một phần tên của micro. Cần thêm một thư viện:
pip install sounddevice (Linux: thêm sudo apt install libportaudio2). Cách lắp từng bước: docs/tram_o_trai.md.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import _bootstrap  # noqa: F401

from beehive.awake import stay_awake
from beehive.micro import Micro, MicroError, Recorder, call, microphones, next_hour, read_pairs, said

TRY_SECONDS = 60


def ear():
    """The model, where this computer has it: a small one that only records may do without."""
    try:
        from beehive import light
        from beehive.inference import decode
        model = light.analyzer()
    except (ImportError, OSError):
        return None
    return lambda path: model.analyze(*decode(path.read_bytes()), with_picture=False)["verdict"]["status"] != "nobee"


def attempt(hives: dict[str, str], sd) -> int:
    """One minute from every microphone, kept nowhere: does it hear, and does it hear bees?"""
    print(f"Nghe thử {TRY_SECONDS} giây từ {len(hives)} micro, bản này không cất vào sổ…", flush=True)
    bad, bees = 0, ear()
    with tempfile.TemporaryDirectory() as box:
        for key, (path, fault) in Recorder(Path(box), hives, sd, seconds=TRY_SECONDS).once().items():
            heard = True if fault or bees is None else bees(path)
            word = (fault or ("Tiếng vào tốt, nhưng máy này chưa cài mô hình nên không biết đó có phải tiếng ong không." if bees is None
                              else "Tiếng vào tốt, nghe ra tiếng ong." if heard
                              else "Có tiếng, nhưng chưa nghe ra tiếng ong. Đưa micro vào giữa khung cầu có ong rồi thử lại."))
            bad += bool(fault) or not heard
            print(f"  {said(key)}: {word}")
    return int(bad > 0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trai", type=Path, nargs="?", help="thư mục của trại, cùng thư mục mà trạm nghe")
    ap.add_argument("to", nargs="*", metavar="TỔ=MICRO", help='ví dụ "Khu A/To 1=1-1.2"')
    ap.add_argument("--thu", action="store_true", help="nghe thử một phút rồi thôi, không cất vào sổ")
    ap.add_argument("--khoe", action="store_true", help="các tổ này đang khỏe: 12 bản đầu là tiếng lúc khỏe để so")
    ap.add_argument("--mot-lan", action="store_true", help="ghi một bản năm phút rồi thôi")
    a = ap.parse_args()
    try:
        import sounddevice as sd
    except ImportError:
        print("Máy chưa có thư viện thu âm. Chạy: pip install sounddevice", file=sys.stderr)
        return 1
    except OSError:
        print("Máy chưa có PortAudio. Trên Linux chạy: sudo apt install libportaudio2", file=sys.stderr)
        return 1

    if a.trai is None or not a.to:
        found = microphones(sd)
        print("Micro đang cắm vào máy này:" if found else "Máy này chưa thấy micro nào. Cắm micro rồi chạy lại.")
        for m in found:
            print(f"  {call(m, found):<12} {m.name}")
        if found:
            print(f'\nCột đầu là tên để gọi. Ví dụ: python scripts/ghi_tieng.py D:/trai "Khu A/To 1={call(found[0], found)}" --thu')
        return 0
    try:
        hives = read_pairs(a.to)
        recorder = Recorder(a.trai, hives, sd, healthy=a.khoe)
        faults = [f"{said(k)}: {m}" for k, m in recorder.look().items() if isinstance(m, MicroError)]
        if faults:
            raise MicroError("\n".join(faults))
    except MicroError as wrong:
        print(wrong, file=sys.stderr)
        return 1
    for key, micro in recorder.look().items():
        loose = isinstance(micro, Micro) and hives[key] == str(micro.no)
        print(f"{said(key)}: micro {micro}{'. Số này có thể đổi khi khởi động lại máy: nên gọi bằng cổng USB hoặc bằng tên' if loose else ''}")
    if a.thu:
        return attempt(hives, sd)
    if not a.trai.is_dir():
        print(f"Không thấy thư mục {a.trai}. Tạo thư mục này trước.", file=sys.stderr)
        return 1

    print("Mỗi giờ ghi năm phút. Bản đầu tiên bắt đầu ngay bây giờ; bấm Ctrl+C để dừng.", flush=True)
    if stay_awake():
        print("Chương trình giữ cho máy không tự ngủ. Máy xách tay thì cắm điện và đừng gập lại.", flush=True)
    try:
        while True:
            for key, (path, fault) in recorder.hour().items():
                done = f"đã ghi {path.relative_to(a.trai).as_posix()}." if path else "KHÔNG GHI ĐƯỢC, giờ sau thử lại."
                print(f"{datetime.now():%d/%m %H:%M}  {said(key)}: {done} {fault}".rstrip(), flush=True)
            if a.mot_lan:
                return 0
            time.sleep(max(0.0, (next_hour(datetime.now()) - datetime.now()).total_seconds()))
            try:
                sd._terminate()    # the list of microphones is made once: one that was plugged in again is only seen in a new list
                sd._initialize()
            except sd.PortAudioError:
                pass   # the sound system is not ready: this hour says so, the next one tries again
    except KeyboardInterrupt:
        recorder.tell()
        print("\nĐã dừng.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
