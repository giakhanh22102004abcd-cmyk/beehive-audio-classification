"""Download the NU-Hive part of the Zenodo record 1321278 and verify every file.

The list of files, sizes and MD5 checksums is frozen in ``zenodo_1321278_nuhive.json``
(taken from the Zenodo API), so a later change on Zenodo cannot silently change the data.
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

MANIFEST_PATH = Path(__file__).with_name("zenodo_1321278_nuhive.json")
USER_AGENT = "beehive-audio-classification/1.0 (dataset download)"
CHUNK = 1 << 20


@dataclass(frozen=True)
class RemoteFile:
    name: str
    size: int
    md5: str


def load_manifest(path: Path = MANIFEST_PATH) -> tuple[str, list[RemoteFile]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    files = [RemoteFile(f["name"], int(f["size"]), f["md5"]) for f in data["files"]]
    return data["url_template"], files


def md5_of(path: Path) -> str:
    h = hashlib.md5()  # noqa: S324 - integrity check against Zenodo's published MD5
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def is_valid(path: Path, remote: RemoteFile) -> bool:
    return path.is_file() and path.stat().st_size == remote.size and md5_of(path) == remote.md5


def safe_target(dest: Path, name: str) -> Path:
    """Resolve ``dest/name`` and refuse names that would escape ``dest``."""
    target = (dest / name).resolve()
    if dest.resolve() not in target.parents:
        raise ValueError(f"refusing to write outside {dest}: {name!r}")
    return target


def _fetch(url: str, out: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp, out.open("wb") as fh:  # noqa: S310 - fixed https host
        for block in iter(lambda: resp.read(CHUNK), b""):
            fh.write(block)


def download_one(
    remote: RemoteFile,
    dest: Path,
    url_template: str,
    fetch: Callable[[str, Path], None] = _fetch,
    retries: int = 3,
    log: Callable[[str], None] = print,
) -> Path:
    """Download one file (skipped when already valid) and check its size and MD5."""
    target = safe_target(dest, remote.name)
    if is_valid(target, remote):
        return target
    url = url_template.format(name=urllib.parse.quote(remote.name))
    tmp = target.with_suffix(target.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            fetch(url, tmp)
            if tmp.stat().st_size != remote.size or md5_of(tmp) != remote.md5:
                raise OSError(f"checksum mismatch for {remote.name}")
            tmp.replace(target)
            return target
        except OSError as exc:  # includes URLError and checksum errors
            tmp.unlink(missing_ok=True)
            if attempt == retries:
                raise
            log(f"  retry {attempt}/{retries - 1} for {remote.name}: {exc}")
            time.sleep(2 * attempt)
    raise AssertionError("unreachable")


def download_all(
    dest: Path,
    files: Iterable[RemoteFile] | None = None,
    url_template: str | None = None,
    fetch: Callable[[str, Path], None] = _fetch,
    retries: int = 3,
    workers: int = 6,
    log: Callable[[str], None] = print,
) -> list[Path]:
    """Download every file into ``dest`` (``workers`` at a time); skip files that are already valid."""
    if files is None or url_template is None:
        url_template, manifest_files = load_manifest()
        files = manifest_files if files is None else files
    dest.mkdir(parents=True, exist_ok=True)
    files = list(files)
    total = sum(f.size for f in files)
    got = 0
    done: list[Path] = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(download_one, f, dest, url_template, fetch, retries, log): f for f in files}
        for i, fut in enumerate(as_completed(futures), 1):
            done.append(fut.result())
            got += futures[fut].size
            log(f"[{i}/{len(files)}] {futures[fut].name}  ({got / 1e9:.2f} / {total / 1e9:.2f} GB)")
    return sorted(done)
