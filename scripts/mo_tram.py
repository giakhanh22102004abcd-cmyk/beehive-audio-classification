"""Đặt trạm ở trại bằng ba câu hỏi, rồi chạy. Trên Windows chỉ cần bấm đúp mo-tram.cmd; máy khác:

    python scripts/mo_tram.py                 lần đầu hỏi ba câu, những lần sau chạy luôn
    python scripts/mo_tram.py --hoi-lai       đổi thư mục của trại, kênh nhận tin, hay việc tự chạy
    python scripts/mo_tram.py --khong-hoi     chạy luôn như lần trước, không mở trang

Câu trả lời nằm trong một tệp của riêng tài khoản này trên máy này, không nằm trong kho mã hay thư mục của trại, vì ai biết
tên kênh đều đọc được tin. Trạm nghe gì, nhắn gì, khi nào: docs/tram_o_trai.md.
"""

from __future__ import annotations

import argparse
import http.client
import importlib.util
import json
import os
import secrets
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path
from urllib.error import HTTPError

import _bootstrap  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = sys.platform == "win32"
NEEDS = ("numpy", "soundfile", "fastapi", "uvicorn", "python_multipart")   # what requirements-tram.txt brings
NEWEST = (3, 15)   # the last Python for which all of them come ready made; mo-tram.cmd takes no later one
LETTERS = "abcdefghjkmnpqrstuvwxyz23456789"   # none that is taken for another when typed from a screen into a phone


def home() -> Path:
    """Where this account keeps the settings of its programs."""
    if os.environ.get("NGHE_TO_CAI_DAT"):
        return Path(os.environ["NGHE_TO_CAI_DAT"])
    if WINDOWS:
        return Path(os.environ["APPDATA"]) / "Nghe To"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "nghe-to"


def kept() -> dict:
    try:
        return json.loads((home() / "tram.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def keep(settings: dict) -> None:
    home().mkdir(parents=True, exist_ok=True)
    path = home() / "tram.json"
    path.write_text(json.dumps(settings, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if not WINDOWS:
        path.chmod(0o600)


def libraries() -> bool:
    """Everything the station needs, put in once: only into an environment of its own, never into the computer's Python."""
    if all(importlib.util.find_spec(n) for n in NEEDS):
        return True
    needed = ROOT / "requirements-tram.txt"
    if sys.prefix == sys.base_prefix:
        print(f"Cần cài thư viện trước: python -m pip install -r {needed}", file=sys.stderr)
        return False
    print("\n  Đang tải thư viện cho trạm, 71 MB. Chỉ một lần này.", flush=True)
    if subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", str(needed)]).returncode:
        if sys.version_info[:2] > NEWEST:
            print("\n  Bản Python này mới quá, thư viện chưa có. Cài Python 3.13, xóa thư mục .venv-tram, rồi chạy lại.", file=sys.stderr)
        else:
            print("\n  Chưa tải được. Xem lại mạng rồi chạy lại.", file=sys.stderr)
        return False
    importlib.invalidate_caches()
    return True


# ---------------------------------------------------------------- the three questions
def ask(question: str, usual: str = "") -> str:
    try:
        return input(f"\n  {question}{f' (Enter là {usual})' if usual else ''}: ").strip() or usual
    except EOFError:
        return usual


def yes(question: str, usual: bool = True) -> bool:
    return ask(f"{question} Gõ c là có, k là không", "c" if usual else "k").lower()[:1] in ("c", "y")


def the_yard(before: str) -> Path:
    """The folder of the yard, made if it is not there yet, with a folder for every hive."""
    usual = before or str(Path("D:/trai") if WINDOWS and Path("D:/").exists() else Path.home() / "trai")
    while True:
        yard = Path(ask("1/3. Thư mục của trại ở đâu? Kéo thư mục thả vào đây cũng được", usual).strip("\"'")).expanduser()
        try:
            yard.mkdir(parents=True, exist_ok=True)
            break
        except OSError as fault:
            print(f"  Không dùng được thư mục này: {fault}")
    if any(p.is_dir() and not p.name.startswith((".", "_")) for p in yard.iterdir()):
        return yard
    many = ask("     Thư mục còn trống. Trại có mấy tổ?", "5")
    for k in range(1, min(int(many) if many.isdecimal() else 5, 500) + 1):
        (yard / f"To {k}" / "khoe").mkdir(parents=True, exist_ok=True)
    print(f"     Đã tạo thư mục cho từng tổ trong {yard}. Bản ghi của tổ nào bỏ vào thư mục của tổ đó; mười hai bản đầu, ngày khô ráo, tắt máy nổ và loa ở gần, lúc vừa"
          "\n     mở tổ thấy chúa và trứng mới, bỏ vào thư mục khoe. Không muốn chép thì mở trang của trạm trên điện thoại: Mở tổ, bấm"
          "\n     Thấy chúa hoặc trứng mới, rồi Lưu, lấy tiếng khỏe từ giờ. Trại chia khu thì tạo thư mục Khu A, Khu B rồi kéo các tổ vào.")
    return yard


TEST = {"title": "Nghe Tổ: tin thử", "text": "Trạm đã nối với điện thoại này. Tổ nào cần mở, tin sẽ tới đây.", "lamp": "ok"}


def the_way(before: dict) -> dict:
    """Where the messages go: an ntfy channel, the phones that have written to the keeper's own Zalo bot, or nowhere yet."""
    print("""
  2/3. Nhận tin trên điện thoại bằng gì? Cả hai đều miễn phí.
       1. ntfy: cài thêm một ứng dụng. Trạm mất điện, mất mạng thì điện thoại cũng có tin.
       2. Zalo: không phải cài gì, nhưng phải tự tạo một bot, chừng năm phút. Trạm mất điện thì Zalo không báo được.
       0. Chưa cần tin.""")
    choice = ask("     Gõ 1, 2 hoặc 0", "2" if before.get("zalo") and not before.get("kenh") else "1")
    if choice == "0":
        return {"kenh": "", "zalo": {}}
    if choice != "2":
        if before.get("zalo"):
            print(f"       Zalo đã đặt trước đây vẫn giữ: {', '.join(before['zalo']['may'].values())}.")
        return {"kenh": the_phone(before.get("kenh", "")), "zalo": before.get("zalo") or {}}
    zalo = the_zalo(before.get("zalo") or {})
    if zalo and not yes("     Trạm mất điện thì Zalo không báo được, ntfy thì có. Nhận tin ở cả ntfy?", bool(before.get("kenh"))):
        return {"kenh": "", "zalo": zalo}
    return {"kenh": the_phone(before.get("kenh", "")), "zalo": zalo}


def the_zalo(before: dict) -> dict:
    """The key of the keeper's own bot and the phones that take its messages; empty when nothing came of it. A bot may only write to
    somebody who has written to it, so each phone sends it a word first."""
    from beehive.ways import ask_zalo, zalo, zalo_writer

    print("""
       - Trên máy tính này, mở chat.zalo.me rồi đăng nhập Zalo của bạn, để lát nữa chép mã khỏi phải gõ tay.
       - Trên điện thoại, mở Zalo, tìm Zalo Bot Manager, vào menu của khung chat, bấm Tạo bot.
       - Đặt tên, phải bắt đầu bằng chữ Bot, ví dụ: Bot Trại Ong. Zalo nhắn lại cho bạn mã của bot (Bot Token).
       Ai có mã này gửi tin được thay bot, nên đừng đưa cho ai.""")
    while True:
        token = ask("     Dán mã của bot vào đây. Không dùng Zalo nữa thì gõ 0" + (". Giữ mã cũ thì bấm Enter" if before else "")) or before.get("ma", "")
        if token == "0" or not token:
            return {}
        try:
            ask_zalo(token, "getMe", {})
            break
        except HTTPError as fault:
            print(f"     Zalo không nhận mã này ({fault.code}: {fault.reason}). Chép lại cho đủ cả dòng, cả phần trước dấu hai chấm.")
        except (OSError, ValueError) as fault:
            print(f"     Chưa tới được Zalo: {fault}. Xem lại mạng của máy này rồi dán lại mã.")
    phones: dict[str, str] = {}
    for _ in range(20):
        print("\n     Bây giờ, trên điện thoại sẽ nhận tin, mở khung chat với bot đó, nhắn cho nó một chữ, ví dụ: alo. Đang chờ...", flush=True)
        who, why = None, "Hai phút rồi chưa thấy tin nào."
        try:
            who = next((w for _ in range(4) if (w := zalo_writer(token))), None)
        except (OSError, ValueError) as fault:
            why = f"Chưa hỏi được Zalo: {fault}."
        if who:
            chat, name = who
            try:
                zalo(token, chat)(TEST)
            except (OSError, ValueError) as fault:
                print(f"     Thấy {name} rồi, nhưng chưa gửi được tin thử: {fault}.")
            else:
                if yes(f"     Đã gửi tin thử cho {name}. Điện thoại hiện chưa?"):
                    phones[chat] = name
        else:
            print(f"     {why}")
        if not yes("     Thêm một điện thoại nữa?" if phones else "     Thử lại?", not phones):
            break
    return {"ma": token, "may": phones} if phones else {}


def the_phone(before: str) -> str:
    """The address the messages go to; empty for none. A test message goes out until the keeper has seen it."""
    from beehive.ways import ntfy

    address = before or f"https://ntfy.sh/trai-ong-{''.join(secrets.choice(LETTERS) for _ in range(10))}"
    server, name = address.rsplit("/", 1)
    print(f"""
       - Trên điện thoại, cài ứng dụng ntfy (App Store hoặc Google Play).
       - Mở ntfy, bấm dấu cộng, gõ đúng tên kênh:

             {name}
{'' if server == 'https://ntfy.sh' else f'''
         và máy chủ {server}
'''}
       Ai biết tên này đều đọc được tin, nên đừng đưa cho người ngoài trại.""")
    while ask("     Xong thì bấm Enter để gửi một tin thử. Chưa muốn nhận tin thì gõ 0") != "0":
        try:
            ntfy(address)(TEST)
        except OSError as fault:
            print(f"     Chưa gửi được: {fault}. Xem lại mạng của máy này.")
            continue
        if yes("     Đã gửi. Điện thoại hiện tin thử chưa?"):
            print("     Từ nay máy này mất điện, mất mạng hay bị tắt quá 12 giờ thì điện thoại cũng có tin “Trạm im”.")
            return address
        print("     Xem lại: tên kênh gõ đúng từng chữ chưa; điện thoại có cho ntfy hiện thông báo không.")
    return ""


def by_itself(on: bool) -> None:
    """The station starts with Windows: a small file in the account's own Startup folder, which anybody can see and delete."""
    path = Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / "Nghe To tram.cmd"
    if on:
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = "@echo off", "chcp 65001 >nul", f'start "Nghe To" /min "{ROOT / "mo-tram.cmd"}" --khong-hoi', ""
        path.write_bytes("\r\n".join(lines).encode("utf-8"))
        print("     Xong. Máy xách tay thì cắm điện và đừng gập lại: máy ngủ là trạm không nghe được.")
    else:
        path.unlink(missing_ok=True)


# ---------------------------------------------------------------- and off it goes
def already(port: int) -> str:
    """What stands at the door: nothing, a station that runs already, or something else."""
    with socket.socket() as s:
        s.settimeout(2)
        if s.connect_ex(("127.0.0.1", port)):
            return ""
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{port}/api/health", timeout=5) as answer:
            said = json.load(answer)
            return "station" if isinstance(said, dict) and said.get("ok") else "other"
    except (OSError, ValueError, http.client.HTTPException):   # whatever it is, it is no station
        return "other"


def show(port: int) -> None:
    for _ in range(120):
        if already(port) == "station":
            webbrowser.open(f"http://127.0.0.1:{port}/")
            return
        time.sleep(0.5)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    how = ap.add_mutually_exclusive_group()
    how.add_argument("--hoi-lai", action="store_true", help="hỏi lại ba câu")
    how.add_argument("--khong-hoi", action="store_true", help="không hỏi gì, không mở trang")
    ap.add_argument("--mot-lan", action="store_true", help="xem trại một lần rồi thôi")
    ap.add_argument("--cong", type=int, default=8000, help="cổng của trang (mặc định 8000)")
    a = ap.parse_args()
    if not libraries():
        return 1
    settings = kept()
    if a.khong_hoi and not settings:
        print("Chưa đặt trạm trên máy này: chạy một lần không có --khong-hoi để trả lời ba câu.", file=sys.stderr)
        return 1
    if not settings or a.hoi_lai:
        print("\n  Đặt trạm Nghe Tổ: ba câu hỏi, vài phút. Không chắc câu nào thì bấm Enter, sau này đổi lại được.")
        settings = {**settings, "trai": str(the_yard(settings.get("trai", ""))), **the_way(settings)}
        if WINDOWS:
            by_itself(yes("3/3. Mỗi lần bật máy thì trạm tự chạy?"))
            print("     Windows hỏi có cho Python dùng mạng không thì bấm Cho phép: nhờ vậy điện thoại cùng Wi-Fi mở được trang.")
        else:
            print("\n  3/3. Muốn trạm tự chạy khi bật máy: xem mục 6 của docs/tram_o_trai.md.")
        keep(settings)
        print("\n  Đã nhớ. Lần sau chạy là trạm nghe luôn; muốn đổi thì chạy lại với --hoi-lai.\n", flush=True)
    there = already(a.cong)
    if there == "station":
        print(f"Trạm đang chạy rồi, ở http://127.0.0.1:{a.cong}/")
        if not a.khong_hoi:
            show(a.cong)
        return 0
    if there:
        print(f"Cổng {a.cong} đang có chương trình khác dùng. Nếu đang mở trang bằng mo-trang.cmd thì đóng cửa sổ đó, rồi chạy lại trạm.", file=sys.stderr)
        return 1
    if settings.get("kenh"):
        os.environ.setdefault("NGHE_TO_NTFY", settings["kenh"])
    if settings.get("zalo"):
        os.environ.setdefault("NGHE_TO_ZALO_TOKEN", settings["zalo"]["ma"])
        os.environ.setdefault("NGHE_TO_ZALO_CHAT", ",".join(settings["zalo"]["may"]))
    if not a.khong_hoi and not a.mot_lan:
        threading.Thread(target=show, args=(a.cong,), daemon=True).start()
    import tram

    sys.argv = ["tram.py", settings["trai"], "--web", str(a.cong), *(["--mot-lan"] if a.mot_lan else [])]
    return tram.main()


if __name__ == "__main__":
    sys.exit(main())
