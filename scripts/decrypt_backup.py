#!/usr/bin/env python
"""Turn an encrypted Academy backup copy back into a PostgreSQL dump, on any computer.

    pip install cryptography
    python scripts/decrypt_backup.py academy-YYYYMMDD-HHMMSS.dump.enc --key-file backup-key.txt

The copy is the attachment of a message in the mailbox folder "Academy backups". The key is the value of
OFFSITE_BACKUP_KEY (also in build/backup-key.txt). The result restores with
deploy\\academy\\academy.ps1 restore <file>, or pg_restore.
"""

import argparse
import base64
import hashlib
import sys
from pathlib import Path

MAGIC = b"EVESBK1"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("copy", type=Path)
    parser.add_argument("--key-file", type=Path, required=True)
    args = parser.parse_args()
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    text = args.key_file.read_text(encoding="utf-8")
    raw = next((line.split("=", 1)[1].strip() for line in text.splitlines() if line.startswith("OFFSITE_BACKUP_KEY=")), text.strip())
    key = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
    blob = args.copy.read_bytes()
    if not blob.startswith(MAGIC):
        sys.exit("This is not an Academy backup copy")
    name = args.copy.name[:-4] if args.copy.name.endswith(".enc") else args.copy.name
    data = AESGCM(key).decrypt(blob[len(MAGIC):len(MAGIC) + 12], blob[len(MAGIC) + 12:], name.encode())
    out = args.copy.with_name(name)
    out.write_bytes(data)
    print(f"{out} ({len(data)} bytes, SHA-256 {hashlib.sha256(data).hexdigest()})")


if __name__ == "__main__":
    main()
