"""The awareness certificate: an A4-landscape PDF drawn with ReportLab, and a PNG preview rendered from that PDF.

The PDF is the single source of truth; the preview image the employee sees is a rasterised copy of it (pypdfium2),
so what is shown is exactly what is downloaded. Arabic is shaped (arabic-reshaper) and ordered (python-bidi) and
set in IBM Plex Sans Arabic, which also covers Latin. Wording is gender-neutral in Arabic.
"""

import io
from pathlib import Path
from urllib.parse import quote

import segno
from django.conf import settings
from django.utils import formats, timezone, translation
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from apps.certificates.pdf import _register_fonts, shape

PAPER = HexColor("#FFFDF9")
INK = HexColor("#1C1719")
INK_2 = HexColor("#4A4247")
MUTED = HexColor("#6E6469")
PLUM = HexColor("#4B2142")
GOLD = HexColor("#A3804D")

TEXT = {
    "ar": {
        "unit": "توعية الموظفين",
        "title": "شهادة إتمام",
        "lead": "تُمنح هذه الشهادة إلى",
        "statement": "لإتمام تجربة «{title}» للتوعية الرقمية بنجاح",
        "summary": "خمسة مواقف من يوم العمل: الرسائل، والمعلومات، والحساب، والجهاز، والإبلاغ",
        "date": "تاريخ الإتمام",
        "id": "رقم الشهادة",
        "scan": "امسح الرمز للتحقق",
        "verify": "للتحقق",
        "sample": "نموذج",
        "sample_note": "شهادة نموذجية للعرض فقط — ليست صالحة",
    },
    "en": {
        "unit": "Employee Awareness",
        "title": "Certificate of Completion",
        "lead": "This certificate is awarded to",
        "statement": "for completing {title}",
        "summary": "Five everyday situations: messages, information, accounts, devices and reporting",
        "date": "Date of completion",
        "id": "Certificate ID",
        "scan": "Scan to verify",
        "verify": "Verify at",
        "sample": "SAMPLE",
        "sample_note": "Sample certificate for preview only — not valid",
    },
}


def verify_url(cert_or_id):
    public_id = getattr(cert_or_id, "public_id", cert_or_id)
    base = settings.CERTIFICATE_VERIFY_BASE_URL
    separator = "&" if "?" in base else "?"
    return f"{base}{separator}id={quote(public_id)}"


def _fit(c, text, font, size, max_width, min_size=12):
    while size > min_size and c.stringWidth(text, font, size) > max_width:
        size -= 0.5
    return size


def _date(value, lang):
    with translation.override(lang):
        return formats.date_format(timezone.localtime(value), "j F Y")


def _spaced(text):
    return " ".join(text)


def _qr_image(url):
    png = io.BytesIO()
    segno.make(url, error="m").save(png, kind="png", scale=8, border=0, dark="#1C1719", light=None)
    png.seek(0)
    return ImageReader(png)


def render(*, holder_name, public_id, completed_at, language, title, sample=False):
    """Return PDF bytes. `title` is the experience title in `language`."""
    _register_fonts()
    lang = "en" if language == "en" else "ar"
    t = TEXT[lang]
    rtl = lang == "ar"
    w, h = landscape(A4)
    cx = w / 2
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(w, h), pageCompression=1)
    c.setTitle(f"{settings.COMPANY_NAME} — {t['title']} — {public_id}")
    c.setAuthor(settings.COMPANY_NAME)
    c.setSubject(title)
    c.setCreator("EVE'S ARTS Employee Awareness")

    # Paper and a double rule: plum outside, gold inside.
    c.setFillColor(PAPER)
    c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setStrokeColor(PLUM)
    c.setLineWidth(1.4)
    c.rect(26, 26, w - 52, h - 52, stroke=1, fill=0)
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.6)
    c.rect(33, 33, w - 66, h - 66, stroke=1, fill=0)

    # Brand: the official logo when configured, otherwise the typographic wordmark (never an invented logo).
    logo = getattr(settings, "BRAND_LOGO_PATH", "")
    if logo and Path(logo).is_file():
        img = ImageReader(logo)
        iw, ih = img.getSize()
        lh = 40
        c.drawImage(img, cx - iw * lh / ih / 2, h - 108, iw * lh / ih, lh, mask="auto")
    else:
        c.setFillColor(PLUM)
        c.setFont("Plex-Bold", 15)
        c.drawCentredString(cx, h - 86, _spaced("EVE'S ARTS"))
    c.setFillColor(MUTED)
    c.setFont("Plex", 10)
    c.drawCentredString(cx, h - 106, shape(t["unit"]))
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.8)
    c.line(cx - 28, h - 122, cx + 28, h - 122)

    # Title and lead
    c.setFillColor(INK)
    title_text = shape(t["title"])
    c.setFont("Plex-Bold", 31)
    c.drawCentredString(cx, h - 170, title_text)
    c.setFillColor(INK_2)
    c.setFont("Plex", 13)
    c.drawCentredString(cx, h - 204, shape(t["lead"]))

    # Holder name, the largest element, with a gold rule beneath it (clear of Arabic descenders).
    name = shape(holder_name)
    size = _fit(c, name, "Plex-Bold", 38, w - 220, 18)
    c.setFillColor(PLUM)
    c.setFont("Plex-Bold", size)
    c.drawCentredString(cx, h - 262, name)
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.6)
    c.line(cx - 170, h - 284, cx + 170, h - 284)

    statement = shape(t["statement"].format(title=title))
    c.setFillColor(INK)
    c.setFont("Plex-Bold", _fit(c, statement, "Plex-Bold", 16, w - 220))
    c.drawCentredString(cx, h - 316, statement)
    summary = shape(t["summary"])
    c.setFillColor(MUTED)
    c.setFont("Plex", _fit(c, summary, "Plex", 10.5, w - 240, 8))
    c.drawCentredString(cx, h - 338, summary)

    # Details on the reading-start side, QR on the reading-end side.
    edge = 74
    start_x = w - edge if rtl else edge
    draw = c.drawRightString if rtl else c.drawString
    rows = [(t["date"], _date(completed_at, lang)), (t["id"], public_id)]
    y = 150
    for label, value in rows:
        c.setFillColor(MUTED)
        c.setFont("Plex", 9)
        draw(start_x, y, shape(label))
        c.setFillColor(INK)
        c.setFont("Plex-Bold", 12.5)
        draw(start_x, y - 17, shape(value))
        y -= 46

    url = verify_url(public_id)
    q = 84
    qx = edge if rtl else w - edge - q
    c.drawImage(_qr_image(url), qx, 78, q, q, mask="auto")
    c.setFillColor(MUTED)
    c.setFont("Plex", 8.5)
    c.drawCentredString(qx + q / 2, 64, shape(t["scan"]))

    c.setFont("Plex", 7.5)
    c.drawCentredString(cx, 46, url)

    if sample:
        c.saveState()
        c.setFillColor(Color(0.64, 0.5, 0.3, alpha=0.13))
        c.setFont("Plex-Bold", 96)
        c.translate(cx, h / 2 - 20)
        c.rotate(24)
        c.drawCentredString(0, 0, shape(t["sample"]))
        c.restoreState()
        c.setFillColor(HexColor("#A2281D"))
        c.setFont("Plex-Bold", 9)
        c.drawCentredString(cx, h - 140, shape(t["sample_note"]))

    c.showPage()
    c.save()
    return buf.getvalue()


def render_certificate(cert, language=None):
    lang = language if language in ("ar", "en") else cert.language
    return render(
        holder_name=cert.holder_name, public_id=cert.public_id, completed_at=cert.completed_at,
        language=lang, title=cert.title_for(lang),
    )


def to_png(pdf_bytes, width=1400):
    """Rasterise page 1 of a PDF to PNG bytes at the given pixel width."""
    import pypdfium2 as pdfium

    document = pdfium.PdfDocument(pdf_bytes)
    try:
        page = document[0]
        scale = width / page.get_size()[0]
        image = page.render(scale=scale).to_pil()
    finally:
        document.close()
    out = io.BytesIO()
    image.save(out, format="PNG", optimize=True)
    return out.getvalue()
