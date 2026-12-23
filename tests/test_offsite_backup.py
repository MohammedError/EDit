"""Encrypted backup copies: only the key opens them, any change is detected, and only new dumps are copied."""

import base64
import os

import pytest

from apps.core import offsite

SECRET = os.urandom(32)


def test_a_copy_opens_only_with_its_key_and_its_name():
    blob = offsite.encrypt(b"PGDMP dump bytes", "academy-1.dump", SECRET)
    assert b"dump bytes" not in blob and blob.startswith(offsite.MAGIC)
    assert offsite.decrypt(blob, "academy-1.dump", SECRET) == b"PGDMP dump bytes"
    with pytest.raises(Exception):
        offsite.decrypt(blob, "academy-1.dump", os.urandom(32))
    with pytest.raises(Exception):
        offsite.decrypt(blob, "academy-2.dump", SECRET)  # a copy cannot pass for another day's dump
    tampered = blob[:-1] + bytes([blob[-1] ^ 1])
    with pytest.raises(Exception):
        offsite.decrypt(tampered, "academy-1.dump", SECRET)


def test_the_key_setting_is_checked(settings):
    settings.OFFSITE_BACKUP_KEY = ""
    with pytest.raises(offsite.OffsiteError):
        offsite.key()
    settings.OFFSITE_BACKUP_KEY = base64.urlsafe_b64encode(b"short").decode()
    with pytest.raises(offsite.OffsiteError):
        offsite.key()
    settings.OFFSITE_BACKUP_KEY = base64.urlsafe_b64encode(SECRET).decode().rstrip("=")
    assert offsite.key() == SECRET


def test_only_the_newest_dump_without_a_copy_is_chosen(tmp_path, monkeypatch):
    for i, name in enumerate(["academy-20261220-010000.dump", "academy-20261221-010000.dump"]):
        (tmp_path / name).write_bytes(b"x")
        os.utime(tmp_path / name, (1_000_000 + i, 1_000_000 + i))

    class Box:
        def logout(self):
            pass

    monkeypatch.setattr(offsite, "connect", lambda: Box())
    monkeypatch.setattr(offsite, "copies", lambda box: [(b"1", "academy-20261220-010000.dump")])
    assert offsite.newest_without_copy(tmp_path).name == "academy-20261221-010000.dump"
    monkeypatch.setattr(offsite, "copies", lambda box: [(b"2", "academy-20261221-010000.dump")])
    assert offsite.newest_without_copy(tmp_path) is None


def test_the_task_does_nothing_without_a_key(settings):
    from apps.core.tasks import offsite_backup

    settings.OFFSITE_BACKUP_KEY = ""
    assert offsite_backup() == "off"


def test_the_standalone_script_reads_a_copy(tmp_path, monkeypatch):
    import subprocess
    import sys

    blob = offsite.encrypt(b"PGDMP standalone", "academy-9.dump", SECRET)
    (tmp_path / "academy-9.dump.enc").write_bytes(blob)
    (tmp_path / "key.txt").write_text("OFFSITE_BACKUP_KEY=" + base64.urlsafe_b64encode(SECRET).decode() + "\n", encoding="utf-8")
    run = subprocess.run([sys.executable, "scripts/decrypt_backup.py", str(tmp_path / "academy-9.dump.enc"), "--key-file",
                          str(tmp_path / "key.txt")], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert (tmp_path / "academy-9.dump").read_bytes() == b"PGDMP standalone"
