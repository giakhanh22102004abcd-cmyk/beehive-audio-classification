import hashlib

import pytest

from beehive.download import RemoteFile, download_all, load_manifest, md5_of, safe_target


def remote_for(data: bytes, name: str) -> RemoteFile:
    return RemoteFile(name, len(data), hashlib.md5(data).hexdigest())


def test_manifest_lists_the_nuhive_part_of_the_record():
    template, files = load_manifest()
    assert "zenodo.org/records/1321278" in template
    assert len(files) == 90
    assert all(f.name.startswith("Hive") for f in files)
    assert sum(f.name.endswith(".wav") for f in files) == 35
    assert all(len(f.md5) == 32 for f in files)


def test_download_checks_md5_and_skips_valid_files(tmp_path):
    data = b"hive audio"
    rf = remote_for(data, "a.wav")
    calls = []

    def fetch(url, out):
        calls.append(url)
        out.write_bytes(data)

    download_all(tmp_path, [rf], "https://x/{name}", fetch=fetch, log=lambda *_: None)
    assert (tmp_path / "a.wav").read_bytes() == data and len(calls) == 1
    download_all(tmp_path, [rf], "https://x/{name}", fetch=fetch, log=lambda *_: None)
    assert len(calls) == 1  # second run: already valid, nothing fetched
    assert md5_of(tmp_path / "a.wav") == rf.md5


def test_download_retries_then_fails_on_bad_checksum(tmp_path, monkeypatch):
    monkeypatch.setattr("beehive.download.time.sleep", lambda *_: None)
    rf = remote_for(b"good", "b.wav")
    calls = []

    def fetch(url, out):
        calls.append(url)
        out.write_bytes(b"bad!")

    with pytest.raises(OSError):
        download_all(tmp_path, [rf], "https://x/{name}", fetch=fetch, retries=3, log=lambda *_: None)
    assert len(calls) == 3
    assert not (tmp_path / "b.wav").exists() and not (tmp_path / "b.wav.part").exists()


def test_download_quotes_names_with_spaces(tmp_path):
    data = b"x"
    seen = []
    download_all(
        tmp_path,
        [remote_for(data, "Hive 1.lab")],
        "https://x/{name}",
        fetch=lambda url, out: (seen.append(url), out.write_bytes(data)),
        log=lambda *_: None,
    )
    assert seen == ["https://x/Hive%201.lab"]


def test_safe_target_refuses_paths_outside_destination(tmp_path):
    with pytest.raises(ValueError):
        safe_target(tmp_path, "../evil.wav")
    assert safe_target(tmp_path, "ok.wav").parent == tmp_path.resolve()
