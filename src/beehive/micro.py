"""The sound of a hive into its folder with nobody fetching a memory card: the microphones of a few hives hang on one
small computer, and this records five minutes of every hour from each of them.

It writes what the station (``station.py``) reads: one folder per hive, one WAV per hour, named by the minute it began.
The two may run on one computer, or on two that share the folder of the yard.

One mistake would spoil everything and make no noise about it: two microphones changing places. A hive is only ever
compared with its own healthy days, so hive 1 would then be judged by hive 2. The number that the sound system gives a
microphone may change whenever the computer starts again. So a microphone is called by the USB port it hangs on (Linux
tells), or by a piece of its name that no other microphone has; a bare number is taken too, with a warning.

Nobody looks at this computer's screen. After every recording it writes a small note into the folder of the yard
(``so-ghi-<computer>.json``): which microphone gave no sound, and why. The station reads it and tells the keeper's phone.

Only ``sounddevice`` (PortAudio) is needed to record. It is handed in by the caller, so that everything here can be read
and tested on a computer without a microphone. ``scripts/ghi_tieng.py`` is the command.
"""

from __future__ import annotations

import json
import platform
import queue
import re
import threading
import wave
from array import array
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

from .keeper import key_of, named, nice
from .openings import whole

PIECE = 300          # seconds of every hour: what the lamps were measured on (docs/phan_bien.md, question 24)
RATE = 16_000        # Hz: the model hears below 4 kHz; a microphone that knows no such rate records at its own
SETTLE = 1           # seconds thrown away after a microphone is opened: the thump of its being switched on (docs/phan_bien.md, question 26)
HEALTHY = 12         # recordings, one an hour: the healthy sound that a hive is compared with
MARK_FOLDER = "khoe"
STALL = 10           # seconds without a sound from a microphone: it is gone
SILENT, FAINT = 2, 104    # of 32768: nothing at all; under -50 dBFS, where the samples of this project lie at -22 to -9
BROKEN = 0.001       # share of the samples at full scale
SYSTEM = Path("/sys/class/sound")
GATE = threading.Lock()   # PortAudio lets one at a time open or close a microphone
PLAIN = {"default", "sysdefault", "pulse", "pipewire", "jack", "dmix", "dsnoop", "samplerate", "speexrate", "lavrate", "speex",
         "upmix", "vdownmix", "a52", "oss"}    # names that ALSA lists beside the microphones themselves


class MicroError(RuntimeError):
    """A microphone that gave no recording, in the words the keeper reads."""


@dataclass(frozen=True)
class Micro:
    no: int
    name: str
    port: str = ""
    rate: int = 48_000

    def __str__(self) -> str:
        return f"cổng USB {self.port} ({self.name})" if self.port else f"số {self.no} ({self.name})"


@dataclass
class Take:
    """What was heard while recording: the loudest sample of every second, and how much ran over."""
    rate: int
    peaks: dict[int, int] = field(default_factory=dict)
    full: int = 0
    lost: int = 0
    samples: int = 0

    def add(self, data: bytes, over: bool) -> None:
        a = array("h")
        a.frombytes(data)
        second = self.samples // self.rate
        self.peaks[second] = max(self.peaks.get(second, 0), max(a), -min(a))
        self.full += a.count(32767) + a.count(-32768)
        self.lost += over
        self.samples += len(a)

    def fault(self) -> str:
        """What the keeper should look at, '' when the sound is good."""
        if max(self.peaks.values(), default=0) <= SILENT:
            return "Micro im lặng hoàn toàn. Xem dây có cắm chặt không, micro có bị tắt tiếng không."
        if median(self.peaks.values()) < FAINT:
            return "Tiếng rất nhỏ. Xem micro có nằm giữa khung cầu không, lưới có bị ong trét keo không, rồi tăng mức thu."
        if self.full > BROKEN * self.samples:
            return "Tiếng quá to nên bị vỡ. Giảm mức thu của micro."
        return ""


# ------------------------------------------------------------------ which microphone hears which hive
def port_of(name: str, system: Path = SYSTEM) -> str:
    """The USB port of a sound card as Linux writes it ('1-1.2'). It stays the same when the computer starts again."""
    card = re.search(r"\(hw:(\d+),\d+\)", name)
    try:
        where = (system / f"card{card[1]}" / "device").resolve(strict=True).as_posix() if card else ""
    except OSError:
        return ""
    port = re.search(r"/(\d+-\d+(?:\.\d+)*):\d+\.\d+$", where)
    return port[1] if port else ""


def microphones(sd, system: Path = SYSTEM) -> list[Micro]:
    """Every microphone of this computer, once. Windows lists each four times, for its four sound systems. DirectSound is
    taken: it gives the whole name and changes the rate by itself; its first line only stands for the usual microphone."""
    ways = [w["name"] for w in sd.query_hostapis()]
    direct = next((i for i, w in enumerate(ways) if "DirectSound" in w), None)
    way = sd.default.hostapi if direct is None else direct
    found = [Micro(no, d["name"].strip(), port_of(d["name"], system), int(d["default_samplerate"]))
             for no, d in enumerate(sd.query_devices()) if d["max_input_channels"] > 0 and d["hostapi"] == way]
    if direct is not None and len(found) > 1:
        found = found[1:]
    return [m for m in found if m.name.casefold() not in PLAIN] or found


def find(wanted: str, found: list[Micro]) -> Micro:
    """The microphone that is meant: by its USB port, by its number, or by a piece of its name."""
    w = wanted.strip().casefold()
    hits = ([m for m in found if m.port and m.port == w] or [m for m in found if str(m.no) == w]
            or [m for m in found if w and w in m.name.casefold()])
    if len(hits) == 1:
        return hits[0]
    if hits:
        raise MicroError(f"Có {len(hits)} micro cùng tên “{wanted}”. Gọi bằng cổng USB hoặc bằng số: {'; '.join(map(str, hits))}.")
    raise MicroError(f"Không thấy micro “{wanted}”. Đang cắm: {'; '.join(map(str, found)) or 'chưa có micro nào'}.")


def call(micro: Micro, found: list[Micro]) -> str:
    """What to call a microphone by, the surest first: its USB port, its name where no other has it, its number."""
    return micro.port or (micro.name if sum(micro.name.casefold() in m.name.casefold() for m in found) == 1 else str(micro.no))


def read_pairs(texts: list[str]) -> dict[str, str]:
    """'Khu A/To 1=1-1.2' for every hive: its folder in the yard, and what its microphone is called."""
    out: dict[str, str] = {}
    for text in texts:
        hive, _, micro = text.partition("=")
        parts = [p.strip() for p in hive.replace("\\", "/").split("/")]
        if not micro.strip() or not all(parts):
            raise MicroError(f"“{text}” chưa đủ. Viết tên tổ, dấu bằng, rồi tên micro, ví dụ \"Khu A/To 1=1-1.2\".")
        if len(parts) > 2 or any(p[0] in "._" or re.search(r'[<>:"|?*]', p) for p in parts) or key_of(parts[-1]) == MARK_FOLDER:
            raise MicroError(f"“{hive}” không đặt làm tên thư mục của tổ được. Viết \"To 1\", hoặc \"Khu A/To 1\".")
        key = "/".join(parts)
        if key_of(key) in map(key_of, out):
            raise MicroError(f"“{hive}” được nhắc hai lần. Mỗi tổ một micro.")
        out[key] = micro.strip()
    return out


def said(key: str) -> str:
    """'Khu A/to_1' as the keeper says it: 'Tổ 1, khu A'."""
    *zone, hive = key.split("/")
    return named(nice(hive), nice(zone[0]) if zone else "")


def home(yard: Path, key: str) -> Path:
    """The folder of a hive. One that is already there under another spelling ('Tổ 1' for 'To 1') is the same hive."""
    p = Path(yard)
    for part in key.split("/"):
        same = [q for q in sorted(p.iterdir()) if q.is_dir() and key_of(q.name) == key_of(part)] if p.is_dir() else []
        p = next((q for q in same if q.name == part), same[0] if same else p / part)
    return p


def mailbox(yard: Path, key: str, file: str) -> Path:
    """Where a recording goes that a recorder sends over the yard's Wi-Fi (may_ghi/main.py): into the folder of its hive,
    or among its healthy ones. Nothing but a WAV named by its time can be put there from outside, and nowhere else."""
    *home_, last = [p.strip() for p in key.split("/")]
    mark = [MARK_FOLDER] if home_ and key_of(last) == MARK_FOLDER else []
    hive = "/".join(home_ if mark else [*home_, last])
    read_pairs([f"{hive}=x"])   # the same names as everywhere else, or a MicroError
    if not re.fullmatch(r"20\d{6}_\d{6}\.wav", file):
        raise MicroError(f"“{file}” không phải tên bản ghi. Tên phải như 20261227_060000.wav.")
    return home(yard, hive).joinpath(*mark, file)


# ------------------------------------------------------------------ one recording
@contextmanager
def listening(sd, micro: Micro, rate: int, heard: queue.SimpleQueue):
    """The microphone puts its sound into ``heard`` until the block ends."""
    with GATE:
        ear = sd.RawInputStream(device=micro.no, samplerate=rate, channels=1, dtype="int16",
                                callback=lambda data, frames, clock, status: heard.put((bytes(data), bool(status))))
        ear.start()
    try:
        yield
    finally:
        with GATE:
            ear.close()


def record(sd, micro: Micro, seconds: float, path: Path, stop: threading.Event | None = None) -> Take:
    """One channel, 16 bits. The file gets its name only when it is whole, so the station never hears half of one."""
    for rate in dict.fromkeys((RATE, micro.rate)):
        try:
            with GATE:
                sd.check_input_settings(device=micro.no, channels=1, dtype="int16", samplerate=rate)
            break
        except (sd.PortAudioError, ValueError) as e:
            refused = e
    else:
        raise MicroError(f"Micro không cho ghi. Rút ra cắm lại, hoặc xem có chương trình nào đang giữ nó không. (PortAudio: {refused})")
    heard: queue.SimpleQueue = queue.SimpleQueue()
    take, skip, left, part = Take(rate), SETTLE * rate * 2, int(seconds * rate) * 2, path.with_suffix(".tam")   # two bytes to a sample
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(part), "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(rate)
            with listening(sd, micro, rate, heard):
                while left > 0:
                    if stop is not None and stop.is_set():
                        raise MicroError("Đã dừng giữa chừng.")
                    data, over = heard.get(timeout=STALL)
                    data, skip = data[skip:][:left], max(0, skip - len(data))
                    if data:
                        out.writeframes(data)
                        take.add(data, over)
                        left -= len(data)
        part.replace(path)
    except queue.Empty:
        raise MicroError("Micro không đưa tiếng về nữa. Xem lại dây và cổng cắm.") from None
    except sd.PortAudioError as e:
        raise MicroError(f"Micro bị ngắt giữa chừng. Xem lại dây và cổng cắm. (PortAudio: {e})") from None
    except OSError as e:
        raise MicroError(f"Không ghi được tệp ({e.strerror or e}). Xem ổ đĩa còn chỗ không.") from None
    finally:
        with suppress(OSError):   # a share that is away takes this too; the hour is lost, the recorder is not
            part.unlink(missing_ok=True)
    return take


class Recorder:
    """The microphones of a yard. ``once`` records all of them at the same time and says what went wrong, hive by hive."""

    def __init__(self, yard: Path, hives: dict[str, str], sd, now: Callable[[], datetime] = datetime.now, healthy: bool = False,
                 seconds: float = PIECE, system: Path = SYSTEM):
        self.yard, self.hives, self.sd, self.now, self.healthy, self.seconds, self.system = Path(yard), hives, sd, now, healthy, seconds, system
        self.stop = threading.Event()
        self.missed: dict[str, int] = {}   # recordings in a row that failed, or had a sound that is no use

    def look(self) -> dict[str, Micro | MicroError]:
        """Which microphone each hive has at this moment. Two hives on one microphone are two hives without one."""
        found = microphones(self.sd, self.system)
        out: dict[str, Micro | MicroError] = {}
        for key, wanted in self.hives.items():
            try:
                out[key] = find(wanted, found)
            except MicroError as fault:
                out[key] = fault
        twins = {key: [k for k, m in out.items() if k != key and m == micro] for key, micro in out.items() if isinstance(micro, Micro)}
        for key, others in twins.items():
            if others:
                out[key] = MicroError(f"Micro {out[key]} đang được gán cho cả {said(others[0])}. Mỗi tổ một micro.")
        return out

    def place(self, key: str, began: datetime) -> Path:
        """Where the next recording goes: among the healthy ones while those are being gathered, else into the hive's folder."""
        folder = home(self.yard, key)
        mark = folder / MARK_FOLDER
        gathered = len(list(mark.glob("*.wav"))) if mark.is_dir() else 0
        return (mark if self.healthy and gathered < HEALTHY else folder) / f"{began:%Y%m%d_%H%M%S}.wav"

    def one(self, key: str, micro: Micro | MicroError, began: datetime) -> tuple[Path | None, str]:
        if isinstance(micro, MicroError):
            return None, str(micro)
        try:
            path = self.place(key, began)
            last = max((p.stem for p in path.parent.glob("*.wav") if re.fullmatch(r"\d{8}_\d{6}", p.stem)), default="")
            fault = record(self.sd, micro, self.seconds, path, self.stop).fault()
        except MicroError as e:
            return None, str(e)
        except OSError as e:   # the folder of this hive, or the way to it: the others go on
            return None, f"Không mở được thư mục của tổ ({e.strerror or e}). Xem lại ổ đĩa hoặc đường mạng."
        if last > path.stem:
            fault = f"{fault} Đồng hồ của máy tính đang chậm hơn bản ghi trước ({last}): chỉnh lại giờ.".strip()
        return path, fault

    def once(self) -> dict[str, tuple[Path | None, str]]:
        """Every hive: the file it got, or None, and what to look at, or ''."""
        began, micros = self.now(), self.look()
        with ThreadPoolExecutor(max(1, len(micros))) as hands:
            jobs = {key: hands.submit(self.one, key, micro, began) for key, micro in micros.items()}
            try:
                return {key: job.result() for key, job in jobs.items()}
            except KeyboardInterrupt:
                self.stop.set()   # the others drop what they hold at once, not after five minutes
                raise


    def hour(self) -> dict[str, tuple[Path | None, str]]:
        """``once``, whose worst failure is only this hour's; and the note for the station."""
        try:
            took = self.once()
        except Exception as fault:   # the sound system as a whole: the next hour tries again
            took = {key: (None, f"Máy tính không thu được tiếng nào ({type(fault).__name__}: {fault}).") for key in self.hives}
        self.tell(took)
        return took

    def tell(self, took: dict[str, tuple[Path | None, str]] | None = None) -> None:
        """What became of every microphone, for the station to read. Without ``took``: this recorder was stopped by hand."""
        took_, computer = took or {}, platform.node() or "không tên"
        for key, (_, fault) in took_.items():
            self.missed[key] = self.missed.get(key, 0) + 1 if fault else 0
        with suppress(OSError):   # the shared folder is away: the station finds out by the note's age
            hives = {home(self.yard, key).relative_to(self.yard).as_posix(): {"missed": self.missed[key], "fault": fault} for key, (_, fault) in took_.items()}
            note = {"computer": computer, "t": self.now().isoformat(timespec="minutes"), "stopped": took is None, "hives": hives}
            whole(self.yard / f"so-ghi-{re.sub(r'[^A-Za-z0-9-]+', '-', computer).strip('-') or 'may'}.json", json.dumps(note, ensure_ascii=False, indent=1))


def next_hour(now: datetime) -> datetime:
    return now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
