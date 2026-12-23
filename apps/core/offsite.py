"""An encrypted copy of each database backup, kept off this computer in the Academy's own mailbox.

The backup container writes a dump every day to backups/academy (mounted read-only in the worker as /backups). Once a
day the worker takes the newest dump that has no copy yet, encrypts it with AES-256-GCM under OFFSITE_BACKUP_KEY, and
stores it as one message in the mailbox folder "Academy backups" over IMAP. It then reads that message back, decrypts it
and compares its SHA-256 with the dump before counting the copy as made. The 30 newest copies are kept; older ones go
to the mailbox's trash.

The mail provider only ever holds ciphertext. The key lives in .env.academy and in build/backup-key.txt, which the
owner keeps somewhere else too: without it no copy can be read, by anyone. scripts/decrypt_backup.py turns a saved
attachment back into a dump on any computer.
"""

import base64
import email
import hashlib
import imaplib
import os
import time
from email.message import EmailMessage
from pathlib import Path

from django.conf import settings

FOLDER = "Academy backups"
MAGIC = b"EVESBK1"
KEEP = 30
SUBJECT = "EVES ARTS Academy backup "


class OffsiteError(Exception):
    pass


def key():
    raw = (getattr(settings, "OFFSITE_BACKUP_KEY", "") or "").strip()
    if not raw:
        raise OffsiteError("OFFSITE_BACKUP_KEY is not set")
    value = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
    if len(value) != 32:
        raise OffsiteError("OFFSITE_BACKUP_KEY must be 32 bytes, base64url")
    return value


def encrypt(data, name, secret):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    nonce = os.urandom(12)
    return MAGIC + nonce + AESGCM(secret).encrypt(nonce, data, name.encode())


def decrypt(blob, name, secret):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    if not blob.startswith(MAGIC):
        raise OffsiteError("not an Academy backup copy")
    nonce = blob[len(MAGIC):len(MAGIC) + 12]
    return AESGCM(secret).decrypt(nonce, blob[len(MAGIC) + 12:], name.encode())


def connect():
    if not (settings.EMAIL_RELAY_IMAP_HOST and settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD):
        raise OffsiteError("the mailbox is not configured (EMAIL_RELAY_IMAP_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)")
    box = imaplib.IMAP4_SSL(settings.EMAIL_RELAY_IMAP_HOST, settings.EMAIL_RELAY_IMAP_PORT, timeout=60)
    box.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
    box.create(f'"{FOLDER}"')  # harmless when it exists
    return box


def copies(box):
    """[(message number, dump name)] in the folder, oldest first."""
    box.select(f'"{FOLDER}"')
    _, data = box.search(None, "SUBJECT", f'"{SUBJECT.strip()}"')
    found = []
    for number in data[0].split():
        _, head = box.fetch(number, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
        subject = email.message_from_bytes(head[0][1]).get("Subject", "")
        if subject.startswith(SUBJECT):
            found.append((number, subject[len(SUBJECT):].strip()))
    return found


def fetch(box, number):
    _, raw = box.fetch(number, "(RFC822)")
    message = email.message_from_bytes(raw[0][1])
    part = next(p for p in message.walk() if p.get_filename())
    return message, part.get_payload(decode=True)


def upload(path, secret=None):
    """Encrypt one dump, store it, read it back and verify it. Returns facts about the copy (no secret in them)."""
    secret = secret or key()
    path = Path(path)
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    blob = encrypt(data, path.name, secret)
    message = EmailMessage()
    message["Subject"] = SUBJECT + path.name
    message["From"] = settings.EMAIL_HOST_USER
    message["To"] = settings.EMAIL_HOST_USER
    message["X-Academy-Backup-SHA256"] = digest
    message.set_content(f"Encrypted copy of {path.name} ({len(data)} bytes, SHA-256 {digest}).\n"
                        "It can be read only with the Academy's backup key: scripts/decrypt_backup.py.\n")
    message.add_attachment(blob, maintype="application", subtype="octet-stream", filename=path.name + ".enc")
    box = connect()
    try:
        box.append(f'"{FOLDER}"', "(\\Seen)", imaplib.Time2Internaldate(time.time()), message.as_bytes())
        number = next((n for n, name in reversed(copies(box)) if name == path.name), None)
        if number is None:
            raise OffsiteError("the copy was stored but could not be found again")
        stored, back = fetch(box, number)
        if hashlib.sha256(decrypt(back, path.name, secret)).hexdigest() != digest:
            raise OffsiteError("the stored copy does not decrypt to the same dump")
        removed = prune(box)
    finally:
        try:
            box.logout()
        except Exception:  # noqa: BLE001
            pass
    return {"name": path.name, "bytes": len(data), "encrypted_bytes": len(blob), "sha256": digest[:16], "verified": True,
            "pruned": removed}


def prune(box, keep=KEEP):
    found = copies(box)
    old = found[:-keep] if len(found) > keep else []
    for number, _ in old:
        box.copy(number, "[Gmail]/Trash")
        box.store(number, "+FLAGS", "\\Deleted")
    if old:
        box.expunge()
    return len(old)


def newest_without_copy(folder="/backups"):
    dumps = sorted(Path(folder).glob("academy-*.dump"), key=lambda p: p.stat().st_mtime)
    if not dumps:
        return None
    box = connect()
    try:
        done = {name for _, name in copies(box)}
    finally:
        box.logout()
    newest = dumps[-1]
    return None if newest.name in done else newest
