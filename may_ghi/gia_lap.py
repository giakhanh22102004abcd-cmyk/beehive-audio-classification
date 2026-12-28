"""A made-up ESP32 for may_ghi/main.py: board, microphone, card and clock, with time that jumps instead of passing.

It runs under CPython (tests/test_may_ghi.py, scripts/thu_tron_duong.py) and under MicroPython itself, so it keeps to what both know. The program is
started again after every sleep, as the board does, and everything it can touch is here: what it writes to the card is
real, in a folder. What this cannot show is a real board: noise on the wires, a slow card, how long the batteries last.

    micropython -X heapsize=64m may_ghi/gia_lap.py may_ghi/main.py THE_CARD NUMBERS

lets MicroPython run the program for a day, plays it the numbers of a file (16 bits each), and says what came of them.
"""

import os
import sys
import time as real
from array import array

STARTED, SLEPT, BITTEN = 1, 4, 3   # how the board came to start: power, the end of a sleep, its watchdog


try:
    exec("import micropython\n@micropython.viper\ndef f(x: int):\n    pass")
    NATIVE = True                  # this MicroPython turns such functions into machine code, as the one of the board does
except (ImportError, SyntaxError):
    NATIVE = False


class Asleep(BaseException):
    pass


class PowerCut(BaseException):
    pass


class Names:
    """Stands for a module or for a thing with attributes."""

    def __init__(self, **k):
        for name, value in k.items():
            setattr(self, name, value)


class World:
    def __init__(self, now, sound=None, drift=0.0, clock=True, clock_runs=True, viper=None):
        self.now = float(now)          # the true time, in seconds as time.gmtime counts them
        self.sound = sound or (lambda first, n: array("i", [((first + i) * 7919 % 4001 - 2000) << 14 for i in range(n)]))   # samples of 32 bits
        self.drift = drift             # by how much the board's own clock runs fast while it sleeps
        self.has_clock, self.clock_runs, self.clock_off = clock, clock_runs, 0.0
        self.known = None              # what the board's own clock says minus the true time; None: it starts at the year 2000
        self.cause, self.booted = STARTED, self.now
        self.card = True               # is it in the slot?
        self.cut_after = None          # samples until somebody pulls the plug
        self.pressed = False
        self.fed, self.limit, self.longest = None, None, 0.0
        self.lamp, self.blinks = 0, 0
        self.heard, self.open, self.stall = 0, [], 0.0
        self.slept = []
        self.wifi = None               # (name, password) of the network that reaches this hive
        self.radio = 0                 # how many times the board has turned its radio on
        self.viper = viper or slowly   # what stands for MicroPython's fast functions under CPython

    # ---- time
    def pass_(self, seconds):
        self.now += seconds
        if self.limit is not None:
            self.longest = max(self.longest, self.now - self.fed)

    def local(self):
        return self.now + self.known if self.known is not None else 946684800 + self.now - self.booted

    def time_module(self):
        def localtime(t=None):
            return tuple(real.gmtime(int(self.local() if t is None else t))[:6]) + (0, 0)
        return Names(time=lambda: int(self.local()), localtime=localtime, sleep_ms=lambda ms: self.pass_(ms / 1000),
                     ticks_ms=lambda: int(self.now * 1000), ticks_diff=lambda a, b: a - b)

    # ---- the module machine
    def machine_module(self):
        w = self

        class Pin:
            OUT, IN, PULL_UP = 1, 0, 2

            def __init__(self, no, mode=None, pull=None):
                self.no = no

            def value(self, x=None):
                if x is None:
                    return 0 if w.pressed and self.no == 0 else 1
                if self.no == 2:
                    w.blinks += x and not w.lamp
                    w.lamp = x

        class RTC:
            def datetime(self, t):
                y, mo, d, _, h, mi, s, _ = t
                w.known = seconds_of(y, mo, d, h, mi, s) - w.now

        class SoftI2C:
            def __init__(self, scl, sda):
                assert (scl.no, sda.no) == (22, 21)

            def readfrom_mem(self, at, register, n):
                if not w.has_clock:
                    raise OSError(19)
                assert at == 0x68
                y, mo, d, h, mi, s = real.gmtime(int(w.now + w.clock_off))[:6]
                state = bytes(x // 10 << 4 | x % 10 for x in (s, mi, h, 3, d, mo, y - 2000)) + bytes(8) + bytes([0x08 if w.clock_runs else 0x88])
                return state[register:register + n]

            def writeto_mem(self, at, register, data):
                if not w.has_clock:
                    raise OSError(19)
                if register == 0:
                    s, mi, h, _, d, mo, y = [(b >> 4) * 10 + (b & 15) for b in data]
                    w.clock_off = seconds_of(2000 + y, mo, d, h, mi, s) - w.now
                else:
                    assert register == 0x0F
                    w.clock_runs = True

        class I2S:
            RX, MONO = 1, 2

            def __init__(self, no, sck, ws, sd, mode, bits, format, rate, ibuf):
                assert (sck.no, ws.no, sd.no, mode, bits, format) == (33, 25, 32, 1, 32, 2)
                assert "wifi" not in w.open   # both at once would not fit into the board's memory
                self.rate = rate
                w.open.append("mic")

            def readinto(self, buf):
                n = len(buf) // 4
                raw = memoryview(w.sound(w.heard, n))
                buf[:] = bytes(raw)
                w.heard += n
                w.pass_(n / self.rate + w.stall)
                if w.cut_after is not None:
                    w.cut_after -= n
                    if w.cut_after <= 0:
                        raise PowerCut()
                return len(buf)

            def deinit(self):
                w.open.remove("mic")

        class SDCard:
            def __init__(self, slot, sck, miso, mosi, cs):
                assert (slot, sck.no, miso.no, mosi.no, cs.no) == (2, 18, 19, 23, 5)
                if not w.card:
                    raise OSError(116)
                w.open.append("card")

            def deinit(self):
                w.open.remove("card")

        class WDT:
            def __init__(self, timeout):
                w.fed, w.limit = w.now, timeout / 1000

            def feed(self):
                w.fed = w.now

        def deepsleep(ms):
            assert ms > 0
            w.slept.append(ms / 1000)
            raise Asleep()

        return Names(Pin=Pin, RTC=RTC, SoftI2C=SoftI2C, I2S=I2S, SDCard=SDCard, WDT=WDT, deepsleep=deepsleep,
                     reset_cause=lambda: w.cause, DEEPSLEEP_RESET=SLEPT)

    def network_module(self):
        w = self

        class WLAN:
            def __init__(self, side):
                self.asked = None

            def active(self, on):
                if on and "wifi" not in w.open:
                    w.open.append("wifi")
                    w.radio += 1
                elif not on and "wifi" in w.open:
                    w.open.remove("wifi")

            def connect(self, name, password):
                self.asked = name, password

            def isconnected(self):
                return w.wifi is not None and self.asked == w.wifi

        return Names(WLAN=WLAN, STA_IF=0)

    # ---- the board
    def start(self, program, card):
        """One start of the board, to its next sleep. Returns 'asleep', 'stopped' or 'power cut'."""
        self.fed = self.limit = None
        self.open = []
        source = program.replace('CARD = "/sd"', "CARD = %r" % card)
        assert source != program
        names = {"machine": self.machine_module(), "time": self.time_module(), "network": self.network_module(),
                 "vfs": Names(mount=lambda *a: None, umount=lambda *a: None)}
        if not NATIVE:
            names["micropython"] = Names(viper=self.viper)
            source = "ptr16 = ptr32 = None\n" + source.replace("@micropython.viper", "@getattr(micropython, 'viper')")
        world = {"__name__": "__main__"}
        before = {}
        if sys.implementation.name == "micropython":
            before = {k: sys.modules.get(k) for k in names}
            sys.modules.update(names)
        else:   # only the program gets the made-up modules: other threads of this Python go on with the true ones
            import builtins

            world["__builtins__"] = dict(vars(builtins), __import__=lambda name, *a, **k: names[name] if name in names else __import__(name, *a, **k))
        try:
            exec(source, world)
            return "stopped"
        except Asleep:
            assert not self.open, self.open   # nothing that eats the batteries is left on
            seconds = self.slept[-1]
            self.limit = None
            self.now += seconds
            if self.known is not None:
                self.known += seconds * self.drift
            self.cause = SLEPT
            return "asleep"
        except PowerCut:
            self.cause, self.known, self.booted, self.cut_after = STARTED, None, self.now, None
            return "power cut"
        finally:
            for k, v in before.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v

    def run(self, program, card, until):
        """Starts it again and again until that time."""
        while self.now < until:
            if self.start(program, card) == "stopped":
                break


def seconds_of(y, mo, d, h, mi, s):
    """Seconds since 1970, whatever year this Python's own clock begins with."""
    days = 365 * (y - 1970) + (y - 1969) // 4 + sum((31, 29 if y % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[:mo - 1]) + d - 1
    return ((days * 24 + h) * 60 + mi) * 60 + s


class Half:
    """What MicroPython's ptr16 sees in a buffer: numbers without a sign, and a store that keeps the low 16 bits."""

    def __init__(self, buf):
        self.a = buf

    def __getitem__(self, i):
        return self.a[2 * i] | self.a[2 * i + 1] << 8

    def __setitem__(self, i, x):
        self.a[2 * i], self.a[2 * i + 1] = x & 255, x >> 8 & 255


def slowly(f):
    """The program's own lines, one sample after the other."""
    return lambda raw, out, n, seen: f(Half(raw), Half(out), n, seen)


def quickly(f):
    """The same sums as the program's ``louder``, a whole block at once, for what runs through days and weeks. Needs numpy."""
    import numpy as np

    def louder(raw, out, n, seen):
        x = np.frombuffer(raw, "<i4")[:n] >> (16 - seen[2])
        y = np.clip(x, -32768, 32767)
        out[:2 * n] = y.astype("<i2").tobytes()
        seen[0], seen[1] = max(seen[0], int(np.abs(y).max())), seen[1] + int((x != y).sum())
    return louder


def day(program, card, numbers):
    """A day on the board, played the same numbers over and over. How many recordings, and how many samples were not as played?"""
    n, wrong, files = len(numbers), 0, 0

    def sound(first, count):
        out = array("i", bytes(4 * count))
        for i in range(count):
            out[i] = numbers[(first + i) % n] << 12   # the program doubles them four times on the way to 16 bits
        return out

    with open(card + "/may-ghi.txt", "w") as f:
        f.write("to = To 1\nphut = 1\n")
    w = World(seconds_of(2026, 12, 27, 6, 40, 11), sound=sound, drift=0.02)
    end = w.now + 86400
    while w.now < end:
        w.start(program, card)
        for name in os.listdir(card + "/To 1") if "To 1" in os.listdir(card) else ():
            with open(card + "/To 1/" + name, "rb") as f:
                f.read(44)
                at = w.heard - 60 * 16000 - (-60 * 16000) % 2048   # the last block is only taken in part
                while True:
                    data = f.read(8192)
                    if not data:
                        break
                    got = array("h", data)
                    for i in range(0, len(got), 7):   # every seventh sample: a shift by a single one would show at once
                        wrong += got[i] != numbers[(at + i) % n]
                    at += len(got)
            files += 1
            os.remove(card + "/To 1/" + name)
    return files, wrong, w.longest


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        text = f.read()
    with open(sys.argv[3], "rb") as f:
        played = array("h", f.read())
    print("OUT", sys.implementation.name, NATIVE, *day(text, sys.argv[2], played))
