"""Signed certificate download links.

A link carries the certificate's public number and a lifetime, signed with the server secret (Django's
TimestampSigner). It cannot be guessed or altered, it expires on its own, and it stops working as soon as the
certificate is withdrawn or replaced. The token only ever travels in the URL fragment of the frontend
(`#/download/<token>`), which browsers never send to a web server, and then in a POST body to the API.
"""

from django.conf import settings
from django.core import signing

SALT = "pause.certificate-link.v1"


def _signer():
    return signing.TimestampSigner(salt=SALT)


def make_token(public_id, hours):
    return _signer().sign(f"{public_id}~{int(hours)}")


def read_token(token):
    """(public_id, None) for a good token; (None, "expired" | "invalid") otherwise."""
    signer = _signer()
    token = str(token or "").strip()[:200]
    try:
        value = signer.unsign(token)
        public_id, _, hours = value.partition("~")
        signer.unsign(token, max_age=int(hours) * 3600)
    except signing.SignatureExpired:
        return None, "expired"
    except (signing.BadSignature, ValueError):
        return None, "invalid"
    return public_id, None


def download_url(public_id, hours):
    return f"{settings.AWARENESS_FRONTEND_URL}#/download/{make_token(public_id, hours)}"
