"""The introduction film: its words are those of the reports, there is time to read them, and the page opens the film that is there."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "web" / "scene" / "film"), str(ROOT / "web")]
import film  # noqa: E402

TALE = film.story()


def test_the_film_has_not_fallen_behind_the_reports():
    """The file carries a mark of all its words and numbers. Another number in a report, another word: python web/scene/film/film.py"""
    kept = film.FILM.read_bytes()
    assert f"words {film.mark(TALE)}".encode() in kept
    assert len(kept) < 9e6 and film.FILM.with_suffix(".jpg").is_file()
    assert film.FILM.with_suffix(".vtt").read_text(encoding="utf-8") == film.subtitles(TALE)


def test_there_is_time_to_read_every_line():
    for name, scene in TALE["scenes"].items():
        last = 0
        for begin, end, words in scene["words"]:
            said = re.sub(r"<[^>]+>", " ", words).split()
            assert last <= begin < end <= scene["seconds"], (name, words)
            assert len(said) <= 4.7 * (end - begin - 0.3), (name, words, len(said))   # words a second, the time it takes to appear taken off
            last = end


def test_the_page_names_its_true_length_and_brings_it_only_when_asked():
    page = (ROOT / "web" / "static" / "index.html").read_text(encoding="utf-8")
    seconds = round(sum(s["seconds"] for s in TALE["scenes"].values()))
    assert f"Phim {seconds} giây</button>" in page and f"Phim giới thiệu Nghe Tổ, {seconds} giây" in page
    box = re.search(r"<dialog class=\"film\".*?</dialog>", page, re.S)[0]
    assert 'preload="none"' in box and " poster=" not in box
    for name in re.findall(r'(?:src|data-poster)="([^"]+)"', box):
        assert (ROOT / "web" / "static" / name).is_file(), name
    assert "film/" not in (ROOT / "web" / "static" / "sw.js").read_text(encoding="utf-8").split("\n")[3]   # eight megabytes are not kept on a phone unasked
