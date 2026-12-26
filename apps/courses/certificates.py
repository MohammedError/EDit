"""Course certificates: issued once when a course is passed, checked by anyone with the number, corrected by reissue.

The PDF is drawn by ReportLab from the stored record. The course's artwork, complete, fills one side of the sheet: it is
the picture the learner filled in lesson by lesson (docs/academy/04-experience.md compares the three directions drawn). Arabic is joined with arabic-reshaper and ordered with python-bidi, then drawn with cuts
of Rubik that carry the joined letters (scripts/build_pdf_font.py), so print and screen share one typeface.
"""

import io
import re
import secrets
import unicodedata
from functools import lru_cache
from pathlib import Path

import arabic_reshaper
import segno
from bidi import get_display
from django.conf import settings
from django.db import transaction
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from apps.core import audit

from . import covers
from .models import CourseCertificate
from .services import CourseError

PREFIX = "AC"
# Crockford base32: no I, L, O or U, so numbers survive being read aloud or typed from paper. The same alphabet as the
# retired awareness certificates (apps/awareness/models.py), kept here so the Academy does not depend on that app.
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
_CROCKFORD_FIXES = str.maketrans({"I": "1", "L": "1", "O": "0"})
FONTS = {"Rubik": "Rubik-Regular.ttf", "Rubik-Medium": "Rubik-Medium.ttf", "Rubik-ExtraBold": "Rubik-ExtraBold.ttf"}
PAPER = {"a4": landscape(A4), "letter": landscape(letter)}
INK, SOFT, NAVY, LINE = HexColor("#10263d"), HexColor("#4a5d72"), HexColor("#0d4170"), HexColor("#cbd6e0")

TEXT = {
    "ar": {"kind": "شهادة إكمال", "awarded": "تمنح إلى", "for": "لإكمال دورة", "date": "تاريخ الإكمال", "issued": "تاريخ الإصدار",
           "number": "رقم الشهادة", "company": "EVES ARTS", "check": "للتحقق امسح الرمز أو أدخل رقم الشهادة في صفحة التحقق بالأكاديمية", "sample": "نموذج"},
    "en": {"kind": "Certificate of completion", "awarded": "Awarded to", "for": "for completing the course", "date": "Completed on",
           "issued": "Issued on", "number": "Certificate number", "company": "EVES ARTS", "check": "To check it scan the code or enter the certificate number on the Academy check page",
           "sample": "SAMPLE"},
}


# ---- Numbers ---------------------------------------------------------------------------------------------------------

def new_number():
    body = "".join(secrets.choice(CROCKFORD) for _ in range(12))  # 60 random bits, never sequential
    return f"{PREFIX}-{body[:4]}-{body[4:8]}-{body[8:]}"


def tidy_number(value):
    """What someone typed from paper, as stored, or None. Case, spaces and dashes don't matter; I, L and O are forgiven."""
    raw = "".join(ch for ch in unicodedata.normalize("NFKC", str(value or "")).upper() if ch.isalnum())
    raw = raw.removeprefix(PREFIX) if len(raw) == 14 else raw
    raw = raw.translate(_CROCKFORD_FIXES)
    if len(raw) != 12 or any(ch not in CROCKFORD for ch in raw):
        return None
    return f"{PREFIX}-{raw[:4]}-{raw[4:8]}-{raw[8:]}"


def shown(number):
    """A certificate number as people read it: groups apart, no dashes. Typing it back works either way."""
    return (number or "").replace("-", " ")


def check_url(number):
    from apps.core.site import public_url

    return public_url(reverse("check:certificate", args=[number]))


# ---- Issuing ---------------------------------------------------------------------------------------------------------

def issue(enrollment, *, holder_name=None, actor=None):
    """One valid certificate per enrolment. Names and titles are copied: a certificate states what was true on the day."""
    from . import language

    snap = enrollment.version.snapshot
    course = language.snapshot_in(snap, enrollment.language or snap["course"]["language"])["course"]
    found = enrollment.certificates.filter(status=CourseCertificate.Status.VALID).first()
    if found or not course.get("certificate"):
        return found
    number = new_number()
    certificate = CourseCertificate.objects.create(
        public_id=number, enrollment=enrollment, holder_name=(holder_name or enrollment.employee.full_name)[:200],
        title=course["title"], language=course["language"], cover=covers.of(course), completed_at=enrollment.completed_at)
    audit.record("course.certificate_issued", actor=actor or enrollment.employee.user, target=certificate)
    return certificate


@transaction.atomic
def revoke(certificate, *, actor, reason, request=None):
    reason = " ".join((reason or "").split())[:300]
    if not reason:
        raise CourseError("reason_required")
    certificate = CourseCertificate.objects.select_for_update().get(pk=certificate.pk)
    if certificate.status != CourseCertificate.Status.VALID:
        raise CourseError("certificate_revoked", 409)
    certificate.status, certificate.revoked_at = CourseCertificate.Status.REVOKED, timezone.now()
    certificate.revoked_by, certificate.revoke_reason = actor, reason
    certificate.save(update_fields=["status", "revoked_at", "revoked_by", "revoke_reason"])
    audit.record("course.certificate_revoked", request=request, actor=actor, target=certificate, details={"reason": reason})
    return certificate


@transaction.atomic
def reissue(certificate, *, actor, reason, holder_name, request=None):
    """Correct the name: the old certificate is revoked and points to the new one."""
    holder_name = " ".join((holder_name or "").split())
    if not holder_name:
        raise CourseError("name_required")
    old = revoke(certificate, actor=actor, reason=reason, request=request)
    new = issue(old.enrollment, holder_name=holder_name, actor=actor)
    old.replaced_by = new
    old.save(update_fields=["replaced_by"])
    return new


# ---- The PDF ---------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _fonts():
    for name, file in FONTS.items():
        pdfmetrics.registerFont(TTFont(name, str(Path(__file__).resolve().parent / "fonts" / file)))


_PAIRS = str.maketrans("()[]{}«»<>", ")(][}{»«><")
_ARABIC = re.compile(r"[\u0600-\u06ff]")


def _side(ch):
    kind = unicodedata.bidirectional(ch)
    return "R" if kind in ("R", "AL", "AN") else "L" if kind == "L" else ""


def shape(text, rtl):
    """The string in the order ReportLab draws it, left to right. python-bidi orders letters but does not mirror brackets,
    so a bracket that belongs to right-to-left text is swapped here; one inside a Latin phrase is left alone."""
    text = unicodedata.normalize("NFC", str(text or ""))
    if not _ARABIC.search(text):
        return text
    sides = [_side(ch) for ch in text]
    out = []
    for i, ch in enumerate(text):
        if ch in "()[]{}«»<>":
            before = next((s for s in reversed(sides[:i]) if s), "R" if rtl else "L")
            after = next((s for s in sides[i + 1:] if s), "R" if rtl else "L")
            inside_latin = before == after == "L"
            out.append(ch if inside_latin or (not rtl and "R" not in (before, after)) else ch.translate(_PAIRS))
        else:
            out.append(ch)
    return get_display(arabic_reshaper.reshape("".join(out)), base_dir="R" if rtl else "L")


def _lines(text, rtl, font, sizes, width, limit):
    """Wrap on words at the largest size that fits `limit` lines. The last size is used, cut with an ellipsis, if none does."""
    words = str(text).split()
    for size in sizes:
        lines, line = [], ""
        for word in words:
            longer = f"{line} {word}".strip()
            if line and pdfmetrics.stringWidth(shape(longer, rtl), font, size) > width:
                lines.append(line)
                line = word
            else:
                line = longer
        lines.append(line)
        if len(lines) <= limit and all(pdfmetrics.stringWidth(shape(x, rtl), font, size) <= width for x in lines):
            return lines, size
    lines = lines[:limit]
    while lines[-1] and pdfmetrics.stringWidth(shape(lines[-1], rtl), font, size) > width:  # cut cleanly, no ellipsis
        lines[-1] = lines[-1][:-1]
    return lines, size


def render(certificate, language=None, paper="a4", sample=False):
    """PDF bytes, one landscape sheet. `language` changes the labels; the name and course title stay as they were issued.
    A sample says so across the sheet and carries no code or address, so it can never pass for a certificate."""
    _fonts()
    language = language if language in TEXT else certificate.language
    t, rtl = TEXT[language], language == "ar"
    width, height = PAPER.get(paper, PAPER["a4"])
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(width, height), pageCompression=1, lang=language)
    c.setTitle(f"{t['kind']} {shown(certificate.public_id)}")
    c.setAuthor(t["company"])
    c.setSubject(certificate.title)

    wing, edge = round(width * 0.38), 46  # every word stays 16 mm inside the edge; only the artwork runs off the sheet
    covers.draw(c, certificate.cover, 0 if rtl else width - wing, 0, wing, height, mirror=rtl)
    room = width - wing - edge - 34
    start = width - edge if rtl else edge

    def put(text, y, font, size, colour, offset=0):
        c.setFont(font, size)
        c.setFillColor(colour)
        text = shape(text, rtl)
        if rtl:
            c.drawRightString(start - offset, y, text)
        else:
            c.drawString(start + offset, y, text)

    # The symbol with EVES ARTS only, in both languages (the owner's choice): a formal document carries the name once.
    logo_width, logo_height = 116, 116 * 504 / 632
    c.drawImage(str(Path(settings.BASE_DIR) / "static" / "studio" / "brand" / "eves-arts-logo-latin.png"),
                start - logo_width + 3 if rtl else start - 3, height - 38 - logo_height, logo_width, logo_height)
    put(t["kind"], height - 172, "Rubik-Medium", 15, NAVY)

    y = height - 216
    put(t["awarded"], y, "Rubik", 12.5, SOFT)
    lines, size = _lines(certificate.holder_name, rtl, "Rubik-ExtraBold", (46, 42, 38, 34, 30, 26, 22), room, 2)
    y -= size + 7
    for line in lines:
        put(line, y, "Rubik-ExtraBold", size, INK)
        y -= size * 1.2
    y -= 8
    put(t["for"], y, "Rubik", 12.5, SOFT)
    lines, size = _lines(certificate.title, rtl, "Rubik-Medium", (23, 21, 19, 17, 15), room, 2)
    y -= size + 8
    for line in lines:
        put(line, y, "Rubik-Medium", size, NAVY)
        y -= size * 1.3

    with translation.override(language):
        done, issued = (date_format(timezone.localtime(x), "j F Y") for x in (certificate.completed_at, certificate.issued_at))
    offset = 0
    for label, value in ((t["date"], done), (t["issued"], issued), (t["number"], shown(certificate.public_id))):
        put(label, 99, "Rubik", 9.5, SOFT, offset)
        put(value, 82, "Rubik-Medium", 11.5, INK, offset)
        offset += max(pdfmetrics.stringWidth(shape(label, rtl), "Rubik", 9.5), pdfmetrics.stringWidth(shape(value, rtl), "Rubik-Medium", 11.5)) + 22
    if sample:
        c.saveState()
        c.translate(start + (-room if rtl else room) / 2, height / 2 - 20)
        c.rotate(24)
        c.setFillColor(NAVY)
        c.setFillAlpha(0.1)
        c.setFont("Rubik-ExtraBold", 130)
        c.drawCentredString(0, -40, shape(t["sample"], rtl))
        c.restoreState()
    else:
        url, side = check_url(certificate.public_id), 72
        put(t["check"], 56, "Rubik", 9, SOFT)
        picture_of = io.BytesIO()
        segno.make(url, error="m").save(picture_of, kind="png", scale=10, border=0, dark="#10263d")
        picture_of.seek(0)
        left, low = start - room if rtl else start + room - side, height - 46 - side
        c.drawImage(ImageReader(picture_of), left, low, side, side)
        c.linkURL(url, (left, low, left + side, low + side))
    c.showPage()
    c.save()
    return buffer.getvalue()


def picture(certificate, language=None):
    """The same sheet as a WebP picture, for the page where it is earned."""
    import pypdfium2

    document = pypdfium2.PdfDocument(render(certificate, language))
    try:
        image = document[0].render(scale=5 / 3).to_pil().convert("RGB")
    finally:
        document.close()
    out = io.BytesIO()
    image.save(out, format="WEBP", quality=90)
    return out.getvalue()
