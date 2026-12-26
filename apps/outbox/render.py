"""Turn an outbox row into a finished message (subject, preheader, HTML, plain text and attachments).

Everything is rendered at send time from the database: links are made at that moment, and nothing secret is ever stored
in the outbox row. The Academy's kinds are written in apps/courses/mail.py. The awareness kinds (codes, welcome and
awareness certificates) belonged to the retired awareness experience: nothing produces them any more, and a row of one
of them is cancelled rather than sent.
"""

from dataclasses import dataclass, field

from .email_service import RenderedEmail
from .models import OutboundEmail


class Cancel(Exception):
    """The message is no longer worth sending (for example its certificate was revoked or its kind is retired)."""


@dataclass
class Message:
    rendered: RenderedEmail
    preheader: str
    attachments: list = field(default_factory=list)  # (filename, bytes, mimetype)
    inline: list = field(default_factory=list)  # (content id, PNG bytes) shown inside the message


ACADEMY_KINDS = {OutboundEmail.Kind.COURSE_PASSED, OutboundEmail.Kind.PERSONAL_COURSE}


def build(email: OutboundEmail) -> Message:
    if email.kind not in ACADEMY_KINDS:
        raise Cancel("kind_retired")
    from apps.courses import mail

    return mail.build(email)
