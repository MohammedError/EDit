"""Register or revoke a certificate issued by the static academy (site/registry.json).

    python scripts/register_certificate.py "<verification link>"
    python scripts/register_certificate.py "<verification link>" --revoke --reason "Issued in error"
    python scripts/register_certificate.py --list

The registry stores only SHA-256(certificate ID), the status and dates: no names, so the public
file reveals nothing about employees. Commit and push site/registry.json afterwards; the verify
page then shows the certificate as officially registered (or revoked).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "site" / "registry.json"
B32 = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def decode(link: str) -> tuple[list, bytes]:
    token = link.split("#/verify/", 1)[-1].strip()
    raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4))
    payload = json.loads(raw.decode("utf-8"))
    if not (isinstance(payload, list) and payload and payload[0] == 1 and len(payload) >= 5):
        raise ValueError("not a certificate link")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(payload[4])):
        raise ValueError("bad issue date")
    return payload, raw


def certificate_id(canonical: bytes) -> str:
    """Same algorithm as certId() in site/assets/js/app.js: first 50 bits of SHA-256, Crockford base32."""
    digest = hashlib.sha256(canonical).digest()
    bits = "".join(f"{b:08b}" for b in digest[:7])
    s = "".join(B32[int(bits[i * 5:i * 5 + 5], 2)] for i in range(10))
    return f"EA-{s[:5]}-{s[5:]}"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("link", nargs="?", help="verification link (or just the part after #/verify/)")
    ap.add_argument("--revoke", action="store_true", help="mark the certificate as revoked")
    ap.add_argument("--reason", default="", help="reason shown on the verify page when revoked")
    ap.add_argument("--list", action="store_true", help="show registry counts")
    args = ap.parse_args(argv)

    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    certs = registry.setdefault("certificates", {})
    if args.list:
        valid = sum(1 for e in certs.values() if e.get("status") == "valid")
        print(f"{len(certs)} entries: {valid} valid, {len(certs) - valid} revoked")
        return 0
    if not args.link:
        ap.error("a verification link is required")

    try:
        payload, raw = decode(args.link)
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read link ({exc})", file=sys.stderr)
        return 1
    # The browser hashes JSON.stringify(payload); for links it generated, that is exactly the decoded bytes.
    canonical = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if canonical != raw:
        print("ERROR: link is not in canonical form (was it edited?)", file=sys.stderr)
        return 1
    cert_id = certificate_id(raw)
    key = hashlib.sha256(cert_id.encode()).hexdigest()

    print(f"Name:  {payload[1]}")
    if payload[2]:
        print(f"Dept:  {payload[2]}")
    print(f"Score: {payload[3]}%   Issued: {payload[4]}   ID: {cert_id}")

    entry = certs.get(key, {"registered": date.today().isoformat()})
    if args.revoke:
        entry.update(status="revoked", revoked=date.today().isoformat())
        if args.reason:
            entry["reason"] = args.reason
        action = "REVOKED"
    else:
        entry["status"] = "valid"
        entry.pop("revoked", None)
        entry.pop("reason", None)
        action = "REGISTERED"
    certs[key] = entry
    registry["certificates"] = dict(sorted(certs.items()))
    REGISTRY.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{action}. Now commit and push site/registry.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
