"""Ways to reach the keeper's phone: ntfy, Telegram, Zalo, any address that takes JSON, and the screen of the station.

A way is called with a message of ``station.Station`` and sends its words. Keys come from the environment, so that none is ever
written on a command line or in the notebook of the yard, and none is ever printed. A service that is away, or that answers something
that is no HTTP, raises ``OSError`` or ``ValueError``; one that refuses raises ``HTTPError`` with its reason. The station decides what is
tried again.
"""

from __future__ import annotations

import base64
import http.client
import json
import os
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from email.message import Message
from urllib.parse import quote
from uuid import uuid4


class Way:
    """One way to reach a phone: ``way(message)`` sends the words; ``hear(message, mp3)`` the sound after them, where it can and may.
    ``leave(name, message, minutes)``, where the service can do it, leaves a message there that is delivered in so many minutes unless
    another of the same name has taken its place by then; without a message the one that waits is thrown away."""

    def __init__(self, tell: Callable[[dict], None], hear: Callable[[dict, bytes], None] | None = None, leave: Callable[..., None] | None = None):
        self.tell, self.hear, self.leave = tell, hear, leave

    def __call__(self, message: dict) -> None:
        self.tell(message)


JSON = {"Content-Type": "application/json; charset=utf-8"}


def _ask(url: str, body: bytes, head: Mapping[str, str], method: str = "POST", wait: float = 15) -> bytes:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, dict(head), method=method), timeout=wait) as answer:
            return answer.read()
    except http.client.HTTPException as broken:   # neither OSError nor ValueError: the sign-in page of a network, an answer cut short. Told without the address, which may hold a key
        raise OSError(f"câu trả lời không đọc được ({type(broken).__name__})") from None


def _post(url: str, body: dict) -> None:
    _ask(url, json.dumps(body, ensure_ascii=False).encode("utf-8"), JSON)


def _form(fields: Mapping[str, str], part: str, mp3: bytes) -> tuple[bytes, dict[str, str]]:
    """The sound as a form with a file in it, the way Telegram and Zalo take one: body and head."""
    edge = uuid4().hex
    body = "".join(f'--{edge}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in fields.items())
    body += f'--{edge}\r\nContent-Disposition: form-data; name="{part}"; filename="nghe-thu.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'
    return body.encode("utf-8") + mp3 + f"\r\n--{edge}--\r\n".encode("ascii"), {"Content-Type": f"multipart/form-data; boundary={edge}"}


def heading(m: dict) -> str:
    return f"{m['title'].split(':')[0]}: nghe thử, lúc khỏe rồi lúc máy báo"


def ntfy(address: str, sound: bool = False) -> Way:
    """``address`` is https://server/topic. Whoever knows the topic reads the messages, so its name must be hard to guess."""
    address = address.strip().rstrip("/")
    server, _, topic = (address if "://" in address else f"https://{address}").rpartition("/")
    if not server.partition("://")[2]:
        raise ValueError("Kênh ntfy phải có dạng https://ntfy.sh/ten-kenh: thiếu tên kênh sau dấu gạch chéo cuối.")
    place = f"{server}/{quote(topic, safe='')}"

    def tell(m: dict) -> None:
        _post(server, {"topic": topic, "title": m["title"], "message": m["text"], "priority": 5 if m["lamp"] == "alarm" else 3, **({"click": m["link"]} if m.get("link") else {})})

    def line(text: str) -> str:   # how a head carries Vietnamese
        return f"=?UTF-8?B?{base64.b64encode(text.encode('utf-8')).decode('ascii')}?="

    def hear(m: dict, mp3: bytes) -> None:   # priority 2: without another ring
        _ask(place, mp3, {"Filename": "nghe-thu.mp3", "Title": line(heading(m)), "Priority": "2"}, "PUT")

    def leave(name: str, m: dict | None = None, minutes: int = 0) -> None:   # ntfy 2.16, January 2026: https://docs.ntfy.sh/publish/#scheduled-delivery
        if m is None:
            _ask(f"{place}/{name}", b"", {}, "DELETE")
            return
        _ask(f"{place}/{name}", m["text"].encode("utf-8"), {"Title": line(m["title"]), "Priority": "4", "In": f"{minutes}m", **({"Click": m["link"]} if m.get("link") else {})})

    return Way(tell, hear if sound else None, leave)


def telegram(token: str, chat: str, sound: bool = False, server: str = "https://api.telegram.org") -> Way:
    bot, chat = f"{server}/bot{quote(token.strip(), safe=':')}", chat.strip()   # a key is copied by hand, often with a blank behind it

    def tell(m: dict) -> None:
        _post(f"{bot}/sendMessage", {"chat_id": chat, "text": "\n".join(filter(None, (m["title"], m["text"], m.get("link"))))})

    def hear(m: dict, mp3: bytes) -> None:
        _ask(f"{bot}/sendAudio", *_form({"chat_id": chat, "title": heading(m), "performer": "Nghe Tổ", "disable_notification": "true"}, "audio", mp3))

    return Way(tell, hear if sound else None)


# ---------------------------------------------------------------- Zalo: the keeper's own bot, https://bot.zapps.me/docs/ (read on 27/12/2026)
ZALO = "https://bot-api.zaloplatforms.com"
ZALO_MOST = 2000   # letters in one message
ZALO_COLOUR = {"alarm": "c_db342e", "watch": "c_f27806", "ok": "c_15a85f"}   # the red, the orange and the green that Zalo can write in


def ask_zalo(token: str, what: str, body: dict | tuple[bytes, dict[str, str]], wait: float = 15) -> dict:
    """One request to the service. Zalo says in its answer whether it did what was asked, whatever the HTTP code, so both are read. A
    refusal comes out as an ``HTTPError`` with Zalo's own number and words, and without the address, for the address holds the key."""
    data, head = body if isinstance(body, tuple) else (json.dumps(body, ensure_ascii=False).encode("utf-8"), JSON)
    code, words = 0, ""
    try:
        said = json.loads(_ask(f"{ZALO}/bot{quote(token.strip(), safe=':')}/{what}", data, head, wait=wait))
    except urllib.error.HTTPError as refused:
        code, words = refused.code, str(refused.reason)
        try:
            said = json.loads(refused.read())
        except ValueError:
            said = {}
    if isinstance(said, dict) and said.get("ok") and not code:
        result = said.get("result")
        return result if isinstance(result, dict) else {}
    if isinstance(said, dict):
        code, words = said.get("error_code") or code, said.get("description") or words
    raise urllib.error.HTTPError(ZALO, int(code or 502), str(words), Message(), None)


def zalo(token: str, chat: str, sound: bool = False) -> Way:
    """One phone, or one group, that has written to the keeper's own bot. The title takes the colour of the lamp."""

    def tell(m: dict) -> None:
        title, link = m["title"], f"\n{m['link']}" if m.get("link") else ""
        text, room = f"{title}\n{m['text']}", ZALO_MOST - len(link)
        if len(text) > room:   # whole lines go, and never the way to the hive
            text = text[: room - 2].rsplit("\n", 1)[0] + "\n…"
        colour = [ZALO_COLOUR[m["lamp"]]] if m["lamp"] in ZALO_COLOUR else []
        ask_zalo(token, "sendMessage", {"chat_id": chat, "text": text + link, "text_styles": [{"start": 0, "len": len(title.encode("utf-16-le")) // 2, "st": ["b", *colour]}]})

    def hear(m: dict, mp3: bytes) -> None:
        ask_zalo(token, "sendFile", _form({"chat_id": chat, "caption": heading(m), "file_name": "nghe-thu.mp3"}, "file", mp3))

    return Way(tell, hear if sound else None)


def zalo_writer(token: str, wait: int = 30) -> tuple[str, str] | None:
    """Who has just written to the bot: the place to answer to and the name; None when nobody did in so many seconds."""
    try:
        found = ask_zalo(token, "getUpdates", {"timeout": wait}, wait + 15)
    except urllib.error.HTTPError as nobody:
        if nobody.code == 408:
            return None
        raise
    message = found.get("message") or {}
    chat = (message.get("chat") or {}).get("id")
    return (str(chat), str((message.get("from") or {}).get("display_name") or "người vừa nhắn")) if chat else None


def webhook(url: str) -> Way:
    """Any other service, such as a home hub: it gets title, text, hive, zone, lamp, time and link as JSON."""
    return Way(lambda m: _post(url.strip(), m))


def screen(message: dict) -> None:
    print(f"[{message['time']}] {message['title']}\n    " + message["text"].replace("\n", "\n    "), flush=True)


def senders(env: Mapping[str, str] | None = None) -> dict[str, Callable[[dict], None]]:
    """The ways set in the environment. No sound leaves the yard unless ``NGHE_TO_GUI_TIENG=1`` says so: a microphone in a hive may
    also have heard the people beside it."""
    env = os.environ if env is None else env
    ways: dict[str, Callable[[dict], None]] = {}
    sound = env.get("NGHE_TO_GUI_TIENG") == "1"
    if env.get("NGHE_TO_NTFY"):
        ways["ntfy"] = ntfy(env["NGHE_TO_NTFY"], sound)
    if env.get("NGHE_TO_TELEGRAM_TOKEN") and env.get("NGHE_TO_TELEGRAM_CHAT"):
        ways["telegram"] = telegram(env["NGHE_TO_TELEGRAM_TOKEN"], env["NGHE_TO_TELEGRAM_CHAT"], sound)
    if env.get("NGHE_TO_ZALO_TOKEN") and env.get("NGHE_TO_ZALO_CHAT"):   # each phone is a way of its own: one that has blocked the bot keeps nothing from the others
        for k, chat in enumerate(dict.fromkeys(filter(None, map(str.strip, env["NGHE_TO_ZALO_CHAT"].split(","))))):
            ways[f"zalo {k + 1}" if k else "zalo"] = zalo(env["NGHE_TO_ZALO_TOKEN"], chat, sound)
    if env.get("NGHE_TO_WEBHOOK"):
        ways["webhook"] = webhook(env["NGHE_TO_WEBHOOK"])
    return ways
