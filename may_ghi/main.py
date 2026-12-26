"""Nghe Tổ, the recorder: five minutes of every hour from one hive onto a memory card, with nobody near.

An ESP32 board runs this file as main.py under MicroPython, with an INMP441 microphone, a card slot and a DS3231 clock.
It writes what the page and the station read: a folder per hive, one WAV an hour, named by the minute it began.
Parts, wiring, and what has not been tried yet: docs/may_ghi_tu_rap.md.

The board wakes a minute before the hour, takes the time from its clock, records, adds a line to nhat-ky.txt and sleeps
again. Where the yard has a station and Wi-Fi, it also sends the recording there and takes the station's time; without
them the card keeps everything. Whatever goes wrong is written down, shown by the lamp and tried again an hour later. It
never stops.
"""

import gc
import machine
import micropython
import os
import struct
import time
from array import array
from machine import Pin

try:
    import vfs
except ImportError:   # before MicroPython 1.23 these calls lived in os
    vfs = os

SCK, WS, SD = 33, 25, 32          # the microphone; its L/R leg goes to GND
CARD_PINS = 18, 19, 23, 5         # the card slot: SCK, MISO, MOSI, CS, as slot 2 of an ESP32 has them
SCL, SDA = 22, 21                 # the clock
LAMP, BUTTON = 2, 0               # both are on the board already; the button is the one marked BOOT

CARD = "/sd"
RATE = 16000                      # Hz, 16 bits, one channel: as the station's own microphones record (src/beehive/micro.py)
SETTLE = 1                        # seconds thrown away: the thump of a microphone being switched on
HEALTHY = 12                      # recordings, one an hour: the healthy sound that a hive is compared with
SILENT, FAINT = 2, 104            # of 32768, the loudest sample of a recording: nothing at all; hardly anything
BROKEN = 0.001                    # share of the samples that were too loud
LOST = 300                        # milliseconds missing from a recording before it is said
HOUR, EARLY, LATE = 3600, 60, 600   # seconds: wake before the hour; begin at once when woken after it by no more than this
BLOCK = 2048                      # samples handled at a time, an eighth of a second
DOG = 120000                      # milliseconds without a sign of life before the board starts itself again
MOST = 12                         # recordings sent in one waking: after a week without Wi-Fi the rest goes little by little

FOLD = {
    "a": "àáảãạăằắẳẵặâầấẩẫậÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬ", "e": "èéẻẽẹêềếểễệÈÉẺẼẸÊỀẾỂỄỆ", "i": "ìíỉĩịÌÍỈĨỊ", "d": "đĐ", "y": "ỳýỷỹỵỲÝỶỸỴ",
    "o": "òóỏõọôồốổỗộơờớởỡợÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢ", "u": "ùúủũụưừứửữựÙÚỦŨỤƯỪỨỬỮỰ",
}


class Fault(Exception):
    """What the keeper has to look at: how often the lamp blinks for it, and the words for nhat-ky.txt."""

    def __init__(self, blinks, words):
        super().__init__(words)
        self.blinks, self.words = blinks, words


# ------------------------------------------------------------------ the clock
class Clock:
    """A DS3231: keeps the time on a coin cell for years, two decimal digits to a byte."""

    AT = 0x68

    def __init__(self):
        self.bus = machine.SoftI2C(scl=Pin(SCL), sda=Pin(SDA))

    def read(self):
        """Year, month, day, hour, minute, second; None where there is no such clock, or it has stood still."""
        try:
            if self.bus.readfrom_mem(self.AT, 0x0F, 1)[0] & 0x80:
                return None
            raw = self.bus.readfrom_mem(self.AT, 0, 7)
        except OSError:
            return None
        s, mi, h, _, d, mo, y = [(b >> 4) * 10 + (b & 15) for b in (r & m for r, m in zip(raw, (0x7F, 0x7F, 0x3F, 7, 0x3F, 0x1F, 0xFF)))]
        return 2000 + y, mo, d, h, mi, s

    def set(self, t):
        y, mo, d, h, mi, s = t
        try:
            self.bus.writeto_mem(self.AT, 0, bytes(n // 10 << 4 | n % 10 for n in (s, mi, h, 1, d, mo, y - 2000)))
            self.bus.writeto_mem(self.AT, 0x0F, b"\x00")   # it runs again: take back the mark that it stood still
        except OSError:
            pass   # no such clock: the board's own one goes on until the power is cut


def take_time(t):
    y, mo, d, h, mi, s = t
    machine.RTC().datetime((y, mo, d, 0, h, mi, s, 0))


def moment(text):
    """'2026-12-27 06:30' as six numbers; None for anything else."""
    n = [int(x) for x in "".join(c if c in "0123456789" else " " for c in text).split()]
    ok = len(n) in (5, 6) and 2026 <= n[0] < 2100 and 1 <= n[1] <= 12 and 1 <= n[2] <= 31 and n[3] < 24 and n[4] < 60
    return tuple((n + [0])[:6]) if ok else None


# ------------------------------------------------------------------ the card
def settings():
    """may-ghi.txt on the card, 'name = value' on each line; a line that cannot be read is as good as none."""
    try:
        with open(CARD + "/may-ghi.txt", "rb") as f:
            raw = f.read(2000)
    except OSError:
        return {}
    try:
        text = raw.decode()
    except (UnicodeError, ValueError):
        text = "".join(chr(b) if b < 128 else "" for b in raw)
    out = {}
    for line in text.replace("\ufeff", "").split("\n"):
        name, _, value = line.partition("=")
        if value.strip() and not name.strip().startswith("#"):   # only a whole line is a note: a password may hold a #
            out[plain(name).lower()] = value.strip()
    return out


def forget_time():
    """The line 'gio' was for this start only; at the next one it would set the clock back."""
    with open(CARD + "/may-ghi.txt", "rb") as f:
        lines = f.read().split(b"\n")
    with open(CARD + "/may-ghi.txt", "wb") as f:
        f.write(b"\n".join(line for line in lines if line.split(b"=")[0].strip() != b"gio"))


def plain(name):
    """A name without marks, which every card can hold: 'Tổ 1' and 'To 1' are one hive to the page and the station."""
    out = ""
    for c in name:
        for letter, marked in FOLD.items():   # first the small letters, then the capitals
            at = marked.find(c)
            if at >= 0:
                c = letter if at < len(marked) // 2 else letter.upper()
                break
        if c.isalpha() and ord(c) < 128 or c.isdigit() or c in " _-":
            out += c
    return out.strip()


def number(text, low, high, usual):
    try:
        return min(high, max(low, int(text.split()[0])))
    except (AttributeError, IndexError, ValueError):
        return usual


def folder(*parts):
    path = CARD
    for part in parts:
        if part:
            path += "/" + part
            try:
                os.mkdir(path)
            except OSError:   # it is there already
                pass
    return path


def names(cfg):
    """The folders of the zone and of the hive on the card."""
    return plain(cfg.get("khu", "")), plain(cfg.get("to", "")) or "Ghi am"


def place(cfg):
    """The folder of the next recording: among the healthy ones while those are being gathered, else the hive's own."""
    if number(cfg.get("khoe"), 0, 1, 0):
        mark = folder(*names(cfg) + ("khoe",))
        if sum(name.endswith(".wav") for name in os.listdir(mark)) < HEALTHY:
            return mark
    return folder(*names(cfg))


def tidy(where):
    """What was being recorded when the power went is no recording."""
    for name in os.listdir(where):
        if name.endswith(".tam"):
            os.remove(where + "/" + name)


def room():
    """Bytes left on the card."""
    s = os.statvfs(CARD)
    return s[1] * s[4]


# ------------------------------------------------------------------ the microphone
@micropython.viper
def louder(raw: ptr16, out: ptr16, n: int, seen: ptr32):  # noqa: F821
    """Samples of 32 bits into 16, doubled seen[2] times. One too loud for that stays at the top instead of turning over.
    Into seen go the loudest one and how many were cut."""
    top = seen[0]
    cut = seen[1]
    gain = seen[2]
    i = 0
    while i < n:
        x = raw[2 * i + 1]
        if x > 32767:
            x -= 65536
        x = (x << gain) | (raw[2 * i] >> (16 - gain))
        if x > 32767:
            x = 32767
            cut += 1
        elif x < -32768:
            x = -32768
            cut += 1
        out[i] = x
        if x < 0:
            x = 0 - x
        if x > top:
            top = x
        i += 1
    seen[0] = top
    seen[1] = cut


def listen():
    for wait in 96000, 64000, 40000:   # bytes of sound that wait while the card is busy: three quarters of a second, or less
        try:
            return machine.I2S(1, sck=Pin(SCK), ws=Pin(WS), sd=Pin(SD), mode=machine.I2S.RX, bits=32, format=machine.I2S.MONO, rate=RATE, ibuf=wait)
        except (OSError, MemoryError):
            gc.collect()
    raise Fault(3, "Không mở được micro.")


def head(data):
    return struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + data, b"WAVE", b"fmt ", 16, 1, 1, RATE, 2 * RATE, 2, 16, b"data", data)


def record(path, seconds, gain, dog):
    """The loudest sample, how many were too loud, how many milliseconds were lost. Without a path nothing is kept."""
    raw, out, seen = bytearray(4 * BLOCK), bytearray(2 * BLOCK), array("i", [0, 0, gain])
    piece, left, part, f = memoryview(out), seconds * RATE, path and path[:-4] + ".tam", None
    mic = listen()
    try:
        if path:
            f = open(part, "wb")
            f.write(head(2 * left))
        for _ in range(SETTLE * RATE // BLOCK + 1):
            mic.readinto(raw)
        began, blocks = time.ticks_ms(), 0
        while left:
            mic.readinto(raw)
            n = min(BLOCK, left)
            louder(raw, out, n, seen)
            if f:
                f.write(piece[:2 * n])
            left -= n
            blocks += 1
            dog.feed()
        lost = time.ticks_diff(time.ticks_ms(), began) - blocks * BLOCK * 1000 // RATE
    finally:
        mic.deinit()
        if f:
            f.close()
    if path:
        os.rename(part, path)   # it gets its name only when it is whole
    return seen[0], seen[1], lost


def heard(top, cut, lost, samples):
    """What the keeper should look at, '' when the sound is good: the words of the station's own microphones."""
    if top <= SILENT:
        return "Micro im lặng hoàn toàn. Xem dây có cắm chặt không."
    if top < FAINT:
        return "Tiếng rất nhỏ. Xem micro có nằm giữa khung cầu không, lưới có bị ong trét keo không."
    if cut > BROKEN * samples:
        return "Tiếng quá to nên bị vỡ. Giảm số ở dòng tang trong may-ghi.txt."
    if lost > LOST:
        return "Thẻ nhớ ghi không kịp, mất khoảng %d phần nghìn giây. Đổi thẻ khác." % lost
    return ""


# ------------------------------------------------------------------ the station
class Network:
    """The yard's Wi-Fi, on only while it is used: it eats more than all the rest."""

    def __init__(self, cfg, dog):
        self.cfg, self.dog, self.net = cfg, dog, None

    def __enter__(self):
        import network

        self.net = network.WLAN(network.STA_IF)
        self.net.active(True)
        self.net.connect(self.cfg["wifi"], self.cfg.get("matkhau", ""))
        for _ in range(200):
            if self.net.isconnected():
                return self
            self.dog.feed()
            time.sleep_ms(100)
        self.net.active(False)
        raise OSError("không vào được Wi-Fi " + self.cfg["wifi"])

    def __exit__(self, *_):
        self.net.active(False)

    def ask(self, line, f=None, size=0):
        """One HTTP request to the station; the answer's number and text."""
        import socket

        where = self.cfg["tram"]
        host, _, port = where.partition(":")
        s = socket.socket()
        try:
            s.settimeout(20)
            s.connect(socket.getaddrinfo(host, int(port or 80))[0][-1])
            self.push(s, ("%s HTTP/1.1\r\nHost: %s\r\nX-Khoa: %s\r\nContent-Length: %d\r\nConnection: close\r\n\r\n"
                          % (line, where, self.cfg.get("khoa", ""), size)).encode())
            buf = memoryview(bytearray(4096))
            while size:
                n = f.readinto(buf)
                self.push(s, buf[:n])
                size -= n
            answer = b""
            while len(answer) < 4000:
                more = s.recv(1000)
                if not more:
                    break
                answer += more
        finally:
            s.close()
        first, _, body = answer.partition(b"\r\n\r\n")
        words = first.split(b" ", 2)
        if len(words) < 2:
            raise OSError("trạm không trả lời")
        return int(words[1]), body.decode()

    def push(self, s, data):
        view = memoryview(data)
        while len(view):
            view = view[s.send(view):]
            self.dog.feed()

    def time(self, clock):
        """The station's time, into the clock and into the board."""
        status, words = self.ask("GET /api/gio")
        if status != 200:
            raise OSError("trạm từ chối, mã %d%s" % (status, ", xem lại dòng khoa" if status == 401 else ""))
        t = moment(words)
        if t:
            clock.set(t)
            take_time(t)
        return t


def quoted(name):
    """A name as an address may hold it, marks and all: the messages of the station then say it as the keeper wrote it."""
    return "".join(chr(b) if 48 <= b < 58 or 65 <= b < 91 or 97 <= b < 123 else "%%%02X" % b for b in name.encode())


def deliver(net, cfg, newest):
    """What the station has not got yet, the oldest first. It says how many went and how many still wait."""
    home = folder(*names(cfg))
    there = "/".join(quoted(x) for x in (cfg.get("khu"), cfg.get("to") or names(cfg)[1]) if x)
    try:
        with open(CARD + "/da-gui.txt") as f:
            last = f.read().strip()
    except OSError:
        last = ""
    if last >= newest:   # the clock was ahead once and has been set back: begin again, the station knows what it has
        last = ""
    waiting = []
    for part in "/", "/khoe/":
        try:
            waiting += [(name, part + name) for name in os.listdir(home + part[:-1]) if name.endswith(".wav") and name > last]
        except OSError:   # no healthy ones yet
            pass
    waiting.sort()
    for name, path in waiting[:MOST]:
        with open(home + path, "rb") as f:
            status, _ = net.ask("PUT /api/ghi/" + there + path, f, os.stat(home + path)[6])
        if status != 200:
            raise OSError("trạm từ chối, mã %d" % status)
        with open(CARD + "/da-gui.txt", "w") as f:
            f.write(name)
    return len(waiting[:MOST]), len(waiting[MOST:])


# ------------------------------------------------------------------ the lamp and the notes
def blink(times, on=150, off=250):
    lamp = Pin(LAMP, Pin.OUT)
    for _ in range(times):
        lamp.value(1)
        time.sleep_ms(on)
        lamp.value(0)
        time.sleep_ms(off)


def note(words):
    line = "%04d-%02d-%02d %02d:%02d:%02d  " % tuple(time.localtime()[:6]) + words + "\n"
    print(line, end="")
    try:
        with open(CARD + "/nhat-ky.txt", "ab") as f:
            f.write(line.encode())
    except OSError:
        pass


# ------------------------------------------------------------------ one waking
def leave(slot):
    """Take the card out of the program's hands, so that it may sleep or be tried again."""
    try:
        vfs.umount(CARD)
    except OSError:   # it was never in, or was pulled out
        pass
    try:
        slot.deinit()
    except (OSError, AttributeError):
        pass


def once(woke, dog):
    """Record this hour if it is time. Returns the seconds to sleep."""
    clock = Clock()
    t = clock.read()
    if t:
        take_time(t)
    slot = None
    for _ in range(3):
        try:
            slot = machine.SDCard(slot=2, sck=Pin(CARD_PINS[0]), miso=Pin(CARD_PINS[1]), mosi=Pin(CARD_PINS[2]), cs=Pin(CARD_PINS[3]))
            vfs.mount(slot, CARD)
            break
        except OSError:
            leave(slot)
            slot = None
            time.sleep_ms(500)
    if not slot:
        raise Fault(2, "Không đọc được thẻ nhớ.")
    try:
        return hour(woke, dog, clock, t)
    except Fault as f:
        note(f.words)
        raise
    except OSError as e:
        raise Fault(2, "Không ghi được vào thẻ nhớ (%s)." % e)
    finally:
        leave(slot)


def hour(woke, dog, clock, t):
    cfg = settings()
    seconds, gain = 60 * number(cfg.get("phut"), 1, 30, 5), number(cfg.get("tang"), 0, 8, 4)
    given = moment(cfg.get("gio", ""))
    if given and not woke:
        clock.set(given)
        take_time(given)
        forget_time()
        note("Đặt lại đồng hồ.")
        t = clock.read()
    wireless, reached = "wifi" in cfg and "tram" in cfg, None
    if wireless and (not woke or time.localtime()[0] < 2026):
        try:
            with Network(cfg, dog) as net:
                reached = net.time(clock)
        except OSError as e:
            note("Chưa tới được trạm: %s. Bản ghi nằm chờ trên thẻ." % e)
            blink(6)
    if not t and time.localtime()[0] < 2026:
        raise Fault(4, "Máy chưa biết giờ. Thêm dòng gio vào may-ghi.txt, xem lại pin của mạch đồng hồ.")
    if not woke:   # somebody stands beside the hive now: say at once whether it hears
        top, _, _ = record(None, 2, gain, dog)
        if top <= SILENT:
            raise Fault(3, "Micro im lặng hoàn toàn. Xem dây có cắm chặt không.")
        tidy(place(cfg))
        note("Bật máy, thẻ, micro%s đều được.%s" % (" và trạm" if reached else " và đồng hồ" if t else "", "" if t or reached else " Không thấy mạch đồng hồ: mất điện là mất giờ."))
        blink(3, 1000, 500)
    if room() < 2 * RATE * seconds + 1000000:
        raise Fault(2, "Thẻ nhớ đầy.")
    late = time.time() % HOUR
    if not (woke and late < LATE):
        ahead = HOUR - late
        if ahead > 3 * EARLY:
            return ahead - EARLY
        begin = time.time() + ahead
        while time.time() < begin:
            dog.feed()
            time.sleep_ms(100)
    path = "%s/%04d%02d%02d_%02d%02d%02d.wav" % ((place(cfg),) + tuple(time.localtime()[:6]))
    top, cut, lost = record(path, seconds, gain, dog)
    fault = heard(top, cut, lost, seconds * RATE)
    note("%s  to nhất %d%%  thẻ còn %d MB  %s" % (path[len(CARD) + 1:], top * 100 // 32768, room() // 1000000, fault))
    if fault:
        blink(3)
    if wireless:
        try:
            with Network(cfg, dog) as net:
                net.time(clock)
                note("Đã gửi trạm %d bản, còn chờ %d." % deliver(net, cfg, path.split("/")[-1]))
        except (OSError, ValueError) as e:
            note("Chưa gửi được về trạm: %s. Giờ sau gửi bù." % e)
    return max(1, HOUR - time.time() % HOUR - EARLY)


def main():
    woke = machine.reset_cause() == machine.DEEPSLEEP_RESET
    if not woke:   # three seconds in which the button BOOT leaves the board to whoever is writing on it
        lamp, button = Pin(LAMP, Pin.OUT), Pin(BUTTON, Pin.IN, Pin.PULL_UP)
        lamp.value(1)
        for _ in range(30):
            if not button.value():
                lamp.value(0)
                print("Dừng theo nút BOOT.")
                return
            time.sleep_ms(100)
        lamp.value(0)
        time.sleep_ms(500)
    dog = machine.WDT(timeout=DOG)
    try:
        rest = once(woke, dog)
    except Exception as e:   # this hour is lost, not the next one
        print(e)
        for _ in range(1 if woke else 8):
            blink(e.blinks if isinstance(e, Fault) else 5)
            time.sleep_ms(1500)
            dog.feed()
        rest = max(1, HOUR - time.time() % HOUR - EARLY)
    machine.deepsleep(rest * 1000)


main()
