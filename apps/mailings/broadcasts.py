"""Messages to a list of addresses, for the Administrator alone.

- Addresses come typed, pasted (any mix of lines, commas, semicolons and spaces, with or without a name in the form
  Name <address>) or from a CSV file. Invalid ones and repeats are reported, never stored.
- Each address gets its own email through the outbox, keyed by the broadcast and the address, so a person never gets
  two copies of the same broadcast, whatever is retried or restarted. Nobody sees another address.
- Nothing goes out until the Administrator has seen the final number and typed it to confirm.
- Broadcasts have their own daily share of what Gmail allows and go out a few seconds apart, so they can never use up
  what account emails (activation, sign in, password, certificates) need. When the share is used up they wait and carry
  on by themselves; pausing holds what is still waiting.
"""

import csv
import io
import re
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from apps.core import audit
from apps.outbox import service as outbox
from apps.outbox.models import OutboundEmail

from .models import Broadcast, BroadcastAddress

MAX_ADDRESSES = 2000
NAMED = re.compile(r"^\s*\"?([^<>\"]*?)\"?\s*<\s*([^<>\s]+@[^<>\s]+)\s*>\s*$")
SPLIT = re.compile(r"[\n\r;,\t]+")


class BroadcastError(Exception):
    def __init__(self, code, **values):
        super().__init__(code)
        self.code, self.values = code, values


def _one(raw):
    """(address, name) from one entry, or None. A bare address may sit among spaces."""
    raw = (raw or "").strip()
    if not raw:
        return None
    named = NAMED.match(raw)
    if named:
        name, address = " ".join(named.group(1).split()), named.group(2)
    else:
        tokens = raw.split()
        address = next((t for t in tokens if "@" in t), raw)
        name = ""
    address = address.strip().strip("<>").lower()
    return address, name[:120]


def read(text="", upload=None):
    """{valid: [(address, name)], invalid: [entries], repeated: n} from pasted text and/or a CSV file."""
    entries = []
    for chunk in SPLIT.split(text or ""):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "<" not in chunk and chunk.count("@") > 1:  # addresses separated only by spaces
            entries.extend(chunk.split())
        else:
            entries.append(chunk)
    if upload is not None:
        content = upload.read(2_000_000).decode("utf-8-sig", errors="replace")
        rows = list(csv.reader(io.StringIO(content)))
        header = [c.strip().lower() for c in rows[0]] if rows else []
        email_col = next((i for i, c in enumerate(header) if c in ("email", "e-mail", "البريد", "البريد الإلكتروني", "address")), None)
        name_col = next((i for i, c in enumerate(header) if c in ("name", "full name", "الاسم", "الاسم الكامل")), None)
        for n, row in enumerate(rows):
            if n == 0 and email_col is not None:
                continue
            if email_col is not None and email_col < len(row):
                name = row[name_col].strip() if name_col is not None and name_col < len(row) else ""
                entries.append(f"{name} <{row[email_col].strip()}>" if name else row[email_col].strip())
            else:
                entries.extend(cell.strip() for cell in row if "@" in cell)
    valid, invalid, seen, repeated = [], [], set(), 0
    for entry in entries:
        found = _one(entry)
        if found is None:
            continue
        address, name = found
        try:
            validate_email(address)
        except ValidationError:
            invalid.append(entry[:120])
            continue
        if address in seen:
            repeated += 1
            continue
        seen.add(address)
        valid.append((address, name))
    return {"valid": valid, "invalid": invalid, "repeated": repeated}


def editable(broadcast):
    if broadcast.status != Broadcast.Status.DRAFT:
        raise BroadcastError("not_draft")


@transaction.atomic
def add(broadcast, found, user, request=None):
    """Store the valid addresses that are not on the list yet. Returns (added, already)."""
    editable(broadcast)
    have = set(broadcast.addresses.values_list("email", flat=True))
    fresh = [(a, n) for a, n in found["valid"] if a not in have]
    room = MAX_ADDRESSES - len(have)
    if len(fresh) > room:
        raise BroadcastError("too_many", n=MAX_ADDRESSES)
    BroadcastAddress.objects.bulk_create([BroadcastAddress(broadcast=broadcast, email=a, name=n) for a, n in fresh])
    if fresh:
        audit.record("broadcast.addresses_added", request=request, actor=user, target=broadcast, details={"added": len(fresh)})
    return len(fresh), len(found["valid"]) - len(fresh)


@transaction.atomic
def remove(broadcast, ids, user, request=None):
    editable(broadcast)
    gone, _ = broadcast.addresses.filter(pk__in=ids).delete()
    if gone:
        audit.record("broadcast.addresses_removed", request=request, actor=user, target=broadcast, details={"removed": gone})
    return gone


def problems(broadcast):
    """Why it cannot go yet, as codes, in the order they are put right."""
    out = []
    for code in broadcast.languages():
        if not (getattr(broadcast, f"subject_{code}").strip() and getattr(broadcast, f"body_{code}").strip()):
            out.append(f"words_{code}")
        if broadcast.action != Broadcast.Action.NONE and not getattr(broadcast, f"button_{code}").strip():
            out.append(f"button_{code}")
    total = broadcast.addresses.count()
    if not total:
        out.append("nobody")
    held = held_by_pilot(broadcast)
    if held:
        out.append("pilot")
    return out


def held_by_pilot(broadcast):
    """Addresses real sending may not reach yet (the launch has not been approved: EMAIL_PILOT_RECIPIENTS)."""
    from apps.campaigns import email_service

    return sum(1 for a in broadcast.addresses.values_list("email", flat=True) if email_service.pilot_blocked(a))


def action_url(broadcast):
    return settings.SITE_URL + {
        Broadcast.Action.SIGNUP: reverse("sign_up"), Broadcast.Action.ACADEMY: reverse("login"),
        Broadcast.Action.LIBRARY: reverse("learn:home") + "#library", Broadcast.Action.NONE: reverse("login"),
    }[broadcast.action]


def quota_used():
    return OutboundEmail.objects.filter(kind=OutboundEmail.Kind.BROADCAST, accepted_at__gte=timezone.now() - timedelta(days=1)).exclude(options__has_key="test").count()


def quota_free():
    return max(0, settings.BROADCAST_DAILY_LIMIT - quota_used())


@transaction.atomic
def confirm(broadcast_id, user, *, count, request=None):
    """Agree to send. `count` is the number the Administrator typed; it must match the list exactly."""
    broadcast = Broadcast.objects.select_for_update().get(pk=broadcast_id)
    editable(broadcast)
    trouble = problems(broadcast)
    if trouble:
        raise BroadcastError(trouble[0])
    total = broadcast.addresses.count()
    if count != total:
        raise BroadcastError("count_changed", n=total)
    broadcast.status, broadcast.confirmed_by, broadcast.confirmed_count = Broadcast.Status.SENDING, user, total
    broadcast.confirmed_at = timezone.now()
    broadcast.save()
    audit.record("broadcast.confirmed", request=request, actor=user, target=broadcast, details={"people": total})
    transaction.on_commit(lambda: hand_over(broadcast.pk))
    return broadcast


@transaction.atomic
def hand_over(broadcast_id):
    """Queue one email per address, a few seconds apart. Running it again queues nothing new."""
    broadcast = Broadcast.objects.select_for_update().filter(pk=broadcast_id, status=Broadcast.Status.SENDING).first()
    if broadcast is None:
        return 0
    queued = 0
    language = broadcast.language if broadcast.language != Broadcast.Language.BOTH else "ar"
    for n, row in enumerate(broadcast.addresses.filter(outbound=None).order_by("pk")):
        email, created = outbox.enqueue(
            OutboundEmail.Kind.BROADCAST, to_email=row.email, language=language,
            idempotency_key=f"broadcast:{broadcast.pk}:{row.email}", options={"broadcast": str(broadcast.pk), "row": row.pk},
            countdown=n * settings.BROADCAST_PACE_SECONDS)
        row.outbound = email
        row.save(update_fields=["outbound"])
        queued += created
    return queued


@transaction.atomic
def pause(broadcast, user, request=None):
    if broadcast.status != Broadcast.Status.SENDING or broadcast.paused_at:
        raise BroadcastError("not_sending")
    Broadcast.objects.filter(pk=broadcast.pk).update(paused_at=timezone.now())
    audit.record("broadcast.paused", request=request, actor=user, target=broadcast)


@transaction.atomic
def resume(broadcast, user, request=None):
    """Carry on with what is still waiting, paced again. What was accepted is never sent twice."""
    if broadcast.status != Broadcast.Status.SENDING or not broadcast.paused_at:
        raise BroadcastError("not_paused")
    Broadcast.objects.filter(pk=broadcast.pk).update(paused_at=None)
    waiting = OutboundEmail.objects.filter(broadcast_row__broadcast=broadcast, status=OutboundEmail.Status.QUEUED).order_by("pk")
    for n, pk in enumerate(waiting.values_list("pk", flat=True)):
        outbox.schedule(pk, countdown=n * settings.BROADCAST_PACE_SECONDS)
    audit.record("broadcast.resumed", request=request, actor=user, target=broadcast)


@transaction.atomic
def retry_failed(broadcast, user, request=None):
    """Try again only where nothing was sent and the reason may have passed. The same row is used: nobody gets two."""
    mendable = OutboundEmail.objects.filter(broadcast_row__broadcast=broadcast, status__in=["failed", "blocked"]).exclude(
        last_error__in=["outcome_unknown", "suppressed", "invalid_address", "bounced"])
    ids = list(mendable.values_list("pk", flat=True))
    OutboundEmail.objects.filter(pk__in=ids).update(status="queued", attempts=0, last_error="", last_error_detail="", finished_at=None)
    for n, pk in enumerate(ids):
        outbox.schedule(pk, countdown=n * settings.BROADCAST_PACE_SECONDS)
    if ids:
        audit.record("broadcast.retried", request=request, actor=user, target=broadcast, details={"people": len(ids)})
    return len(ids)


def settle(broadcast):
    """Mark it done once nothing is waiting or on its way."""
    if broadcast.status == Broadcast.Status.SENDING and not broadcast.paused_at:
        busy = OutboundEmail.objects.filter(broadcast_row__broadcast=broadcast, status__in=["queued", "sending"]).exists()
        if not busy and not broadcast.addresses.filter(outbound=None).exists():
            Broadcast.objects.filter(pk=broadcast.pk).update(status=Broadcast.Status.DONE)


def tally(broadcast):
    """How every address stands, from the outbox: waiting, held for the daily share, paused, accepted, failed and so on."""
    rows = {"waiting": 0, "quota": 0, "paused": 0, "sending": 0, "accepted": 0, "delivered": 0, "bounced": 0, "failed": 0, "blocked": 0}
    for status, error in OutboundEmail.objects.filter(broadcast_row__broadcast=broadcast).values_list("status", "last_error"):
        if status == "queued":
            rows["quota" if error == "quota" else "paused" if error == "paused" else "waiting"] += 1
        elif status in rows:
            rows[status] += 1
        else:
            rows["failed"] += 1
    rows["not_queued"] = broadcast.addresses.filter(outbound=None).count()
    return rows


def test(broadcast, user, language):
    """One copy to the Administrator's own address, marked as a test. It never counts as the real thing."""
    email, _ = outbox.enqueue(OutboundEmail.Kind.BROADCAST, to_email=user.email, language="en" if language == "en" else "ar",
                              idempotency_key=f"broadcast-test:{broadcast.pk}:{user.pk}:{timezone.now().timestamp()}",
                              options={"broadcast": str(broadcast.pk), "test": True, "language": language})
    return email
