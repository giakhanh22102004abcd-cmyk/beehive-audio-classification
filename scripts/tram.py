"""Trạm ở trại: nghe thư mục bản ghi của mọi tổ và tự gửi lời nhắc về điện thoại.

    python scripts/tram.py D:/trai                 cứ 5 phút xem một lần
    python scripts/tram.py D:/trai --mot-lan       xem một lần rồi thôi
    python scripts/tram.py D:/trai --web 8000      mở thêm trang Nghe Tổ cho điện thoại cùng mạng Wi-Fi

Nơi nhận tin đặt trong biến môi trường: NGHE_TO_NTFY, hoặc NGHE_TO_ZALO_TOKEN và NGHE_TO_ZALO_CHAT, hoặc
NGHE_TO_TELEGRAM_TOKEN và NGHE_TO_TELEGRAM_CHAT, hoặc NGHE_TO_WEBHOOK. Không đặt gì thì tin chỉ hiện trên màn hình. Đặt thêm NGHE_TO_GUI_TIENG=1 thì sau tin chữ có mười giây
tiếng để nghe thử: lúc khỏe rồi lúc máy báo. Đặt thêm NGHE_TO_KHOA thì máy ghi tự ráp nào nói đúng khóa ấy được gửi tiếng về
qua Wi-Fi (cần --web). Cách lắp từng bước: docs/tram_o_trai.md.

Trang mở bằng --web có khóa: mỗi điện thoại nhập mã sáu số một lần, mã hiện ở màn hình này. --doi-ma đặt mã mới, mọi điện thoại
phải nhập lại.
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import time
from pathlib import Path

import _bootstrap  # noqa: F401

from beehive import door, light
from beehive.alone import alone
from beehive.awake import stay_awake
from beehive.station import Station
from beehive.ways import screen, senders


def web(yard: Path, port: int, locked: bool = True, fresh: bool = False) -> str:
    """Open the page for the phones on this Wi-Fi; returns its address, which the messages then carry. ``locked``: a phone gives the yard's
    code once; ``fresh``: a new code."""
    import socket

    import uvicorn

    with socket.socket() as s:   # the server would say it in a thread of its own, and the station would go on without a page
        if sys.platform != "win32":
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("0.0.0.0", port))
        except OSError:
            raise SystemExit(f"Cổng {port} đang có chương trình khác dùng. Chọn cổng khác, ví dụ --web {port + 80}.") from None
    os.environ["NGHE_TO_TRAI"] = str(yard)
    code = ""
    if locked:
        kept = door.keys(yard, fresh)
        code, os.environ["NGHE_TO_MA"], os.environ["NGHE_TO_THE"] = door.spaced(kept["ma"]), kept["ma"], kept["the"]
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))
    from server import create_app

    threading.Thread(target=uvicorn.run, args=(create_app(),), kwargs={"host": "0.0.0.0", "port": port, "log_level": "warning"}, daemon=True).start()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))   # nothing is sent: this only asks which address the yard's network gave us
            address = s.getsockname()[0]
            os.environ["NGHE_TO_DIA_CHI"] = f"http://{address}:{port}"   # the page shows it as a code for the phones of the yard
        except OSError:
            address = "127.0.0.1"
    print(f"Trang của trại: http://{address}:{port}  " + (f"Mã vào: {code} (mỗi điện thoại nhập một lần)" if code else "(không khóa: ai cùng mạng Wi-Fi đều xem được sổ và nghe được tiếng)"), flush=True)
    return f"http://{address}:{port}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trai", type=Path, help="thư mục của trại: mỗi tổ một thư mục, có thể xếp các tổ vào thư mục của từng khu")
    ap.add_argument("--mot-lan", action="store_true", help="xem một lần rồi thôi")
    ap.add_argument("--phut", type=float, default=5, help="số phút giữa hai lần xem (mặc định 5)")
    ap.add_argument("--gio-sang", type=int, default=6, help="giờ gửi danh sách cả trại mỗi sáng (mặc định 6; -1 là không gửi)")
    ap.add_argument("--web", type=int, metavar="CỔNG", help="mở trang Nghe Tổ ở cổng này")
    lock = ap.add_mutually_exclusive_group()
    lock.add_argument("--doi-ma", action="store_true", help="đặt mã mới cho trang; mọi điện thoại phải nhập lại")
    lock.add_argument("--khong-khoa", action="store_true", help="mở trang không cần mã: ai cùng mạng Wi-Fi đều xem được sổ và nghe được tiếng")
    ap.add_argument("--ong-noi", action="store_true", help="cả trại nuôi ong nội: không thắp đèn, chỉ báo khi tổ im tiếng (trại nuôi hai giống thì đặt chữ “ong nội” vào tên khu)")
    a = ap.parse_args()
    if not a.trai.is_dir():
        print(f"Không thấy thư mục {a.trai}. Tạo thư mục này, mỗi tổ một thư mục con (hoặc mỗi khu một thư mục, trong đó mỗi tổ một thư mục).", file=sys.stderr)
        return 1
    held = alone(a.trai)   # until this program ends
    if held is None:
        print(f"Đã có một trạm đang nghe {a.trai}. Hai trạm cùng nghe thì mỗi tin tới hai lần, sổ thì ghi đè lên nhau. Đóng cửa sổ của trạm kia trước.", file=sys.stderr)
        return 1
    try:
        ways = senders()
    except ValueError as wrong:
        print(wrong, file=sys.stderr)
        return 1
    ear = light.analyzer()
    while True:
        try:
            station = Station(a.trai, ear, {"screen": screen, **ways}, morning=None if a.gio_sang < 0 else a.gio_sang, native=a.ong_noi)
            break
        except OSError as fault:   # held by another program, or a share that is slow to come up: never begun without its notebook
            print(f"Chưa đọc được sổ của trạm ({fault}). Nửa phút nữa thử lại.", flush=True)
            time.sleep(30)
    print(f"Trạm nghe {a.trai}; tin gửi tới màn hình{f' và {len(ways)} nơi khác' if ways else ''}.", flush=True)
    if a.web:
        station.page = web(a.trai, a.web, not a.khong_khoa, a.doi_ma)
        if os.environ.get("NGHE_TO_KHOA"):
            print(f"Nhận tiếng của máy ghi qua Wi-Fi. Dòng cần có trong may-ghi.txt:  tram = {station.page.removeprefix('http://')}", flush=True)
    if a.mot_lan:
        station.scan()
        print(station.letter())
        return 0
    if stay_awake():
        print("Trạm giữ cho máy không tự ngủ. Máy xách tay thì cắm điện và đừng gập lại.", flush=True)
    try:
        while True:
            station.turn()   # a share that is away, a full disk, a file that nobody foresaw: told, and tried again
            time.sleep(max(a.phut, 0.2) * 60)
    except KeyboardInterrupt:
        station.leave()
        print("\nĐã dừng trạm.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
