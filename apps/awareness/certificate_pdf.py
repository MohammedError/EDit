"""The Five Pauses certificate: an A4-landscape PDF drawn with ReportLab, and a PNG preview rendered from that PDF.

The PDF is the single source of truth; the preview image the employee sees is a rasterised copy of it (pypdfium2),
so what is shown is exactly what is downloaded. Arabic is shaped (arabic-reshaper) and ordered (python-bidi) and
set in IBM Plex Sans Arabic, which also covers Latin. Wording is gender-neutral in Arabic.
"""

import io
from urllib.parse import quote

import segno
from django.conf import settings
from django.utils import formats, timezone, translation
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from apps.certificates.pdf import _register_fonts, shape

PAPER = HexColor("#FFFFFF")
FOG = HexColor("#EEF1F0")
INK = HexColor("#0F2F2E")
MUTED = HexColor("#4F5E5C")
LINE = HexColor("#C9D1CE")
SIGNAL = HexColor("#F5B700")
RISK = HexColor("#B42318")

# Gender-neutral Arabic throughout (verbal nouns, no "he/she completed").
TEXT = {
    "ar": {
        "kicker": "شهادة إتمام",
        "lead": "تُمنح إلى",
        "statement": "لإتمام «{title}» بنجاح، واجتياز أسئلتها",
        "summary": "خمس لحظات يومية يعتمد عليها المحتالون، وعادة واحدة تبقى: تمهّل، وتحقّق عبر قناة تثق بها.",
        "date": "تاريخ الإتمام",
        "id": "رقم الشهادة",
        "issuer": "الجهة المُصدِرة",
        "scan": "امسح الرمز للتحقق",
        "sample": "نموذج",
        "sample_note": "شهادة نموذجية للعرض فقط، وليست صالحة",
    },
    "en": {
        "kicker": "CERTIFICATE OF COMPLETION",
        "lead": "Awarded to",
        "statement": "for successfully completing {title} and its questions",
        "summary": "Five everyday moments scammers rely on, and one habit to keep: pause, then check through a channel you trust.",
        "date": "Completed on",
        "id": "Certificate number",
        "issuer": "Issued by",
        "scan": "Scan to verify",
        "sample": "SAMPLE",
        "sample_note": "Sample certificate for preview only. Not valid.",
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


def _qr_image(url):
    png = io.BytesIO()
    segno.make(url, error="m").save(png, kind="png", scale=8, border=0, dark="#0F2F2E", light=None)
    png.seek(0)
    return ImageReader(png)


def _brand(lang):
    return getattr(settings, "BRAND_NAME_EN" if lang == "en" else "BRAND_NAME_AR", "Pause")


def _scene_titles(lang):
    try:
        from . import content

        return [scene[lang]["title"] for scene in content.load()["scenes"]]
    except Exception:  # the certificate never fails because of content
        return []


class _Page:
    """Draw in reading direction: distances are measured from the start edge (right in Arabic, left in English)."""

    def __init__(self, c, width, rtl):
        self.c, self.w, self.rtl = c, width, rtl

    def x(self, distance):
        return self.w - distance if self.rtl else distance

    def text(self, value, distance, y, font, size, color):
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        (self.c.drawRightString if self.rtl else self.c.drawString)(self.x(distance), y, shape(value))

    def rect(self, distance, y, width, height, color):
        self.c.setFillColor(color)
        left = self.x(distance) - width if self.rtl else self.x(distance)
        self.c.rect(left, y, width, height, stroke=0, fill=1)

    def width(self, value, font, size):
        return self.c.stringWidth(shape(value), font, size)


def render(*, holder_name, public_id, completed_at, language, title, sample=False):
    """Return PDF bytes. `title` is the experience title in `language`."""
    _register_fonts()
    lang = "en" if language == "en" else "ar"
    t = TEXT[lang]
    rtl = lang == "ar"
    brand = _brand(lang)
    w, h = landscape(A4)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(w, h), pageCompression=1)
    c.setTitle(f"{brand} | {t['kicker'].title() if lang == 'en' else t['kicker']} | {public_id}")
    c.setAuthor(brand)
    c.setSubject(title)
    c.setCreator("Pause")
    page = _Page(c, w, rtl)

    c.setFillColor(PAPER)
    c.rect(0, 0, w, h, stroke=0, fill=1)

    # The pause mark as the page's edge: two saffron bars along the start side.
    page.rect(34, 34, 10, h - 68, SIGNAL)
    page.rect(52, 34, 10, h - 68, SIGNAL)

    start = 98   # content starts here, measured from the start edge
    end = 60     # margin on the end side
    content_width = w - start - end

    page.text(brand, start, h - 78, "Plex-Bold", 18, INK)
    brand_width = page.width(brand, "Plex-Bold", 18)
    page.text(title, start + brand_width + 12, h - 78, "Plex", 12, MUTED)

    page.text(t["kicker"], start, h - 156, "Plex-Bold", 11 if lang == "en" else 13, MUTED)
    page.text(t["lead"], start, h - 180, "Plex", 12, MUTED)

    name = holder_name
    size = _fit(c, shape(name), "Plex-Bold", 46, content_width, 20)
    page.text(name, start, h - 236, "Plex-Bold", size, INK)
    underline = min(page.width(name, "Plex-Bold", size), content_width)
    page.rect(start, h - 258, max(underline, 120), 4, SIGNAL)

    statement = t["statement"].format(title=title)
    page.text(statement, start, h - 292, "Plex-Bold", _fit(c, shape(statement), "Plex-Bold", 16, content_width), INK)
    summary = t["summary"]
    page.text(summary, start, h - 316, "Plex", _fit(c, shape(summary), "Plex", 11, content_width, 8), MUTED)

    # The five pauses, each with its mark.
    titles = _scene_titles(lang)
    if titles:
        column = content_width / len(titles)
        for i, scene_title in enumerate(titles):
            d = start + i * column
            page.rect(d, 196, 3.2, 15, INK)
            page.rect(d + 6.4, 196, 3.2, 15, INK)
            label_size = _fit(c, shape(scene_title), "Plex", 10, column - 28, 7)
            page.text(scene_title, d + 18, 199, "Plex", label_size, INK)

    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(page.x(start), 168, page.x(w - end), 168)

    # Facts on the start side, the QR code on the end side.
    facts = [(t["date"], _date(completed_at, lang)), (t["id"], public_id), (t["issuer"], brand)]
    column = 168
    for i, (label, value) in enumerate(facts):
        d = start + i * column
        page.text(label, d, 136, "Plex", 9, MUTED)
        page.text(value, d, 117, "Plex-Bold", 12.5, INK)

    url = verify_url(public_id)
    page.text(url, start, 70, "Plex", 8, MUTED)

    q = 82
    qx = end if rtl else w - end - q
    c.drawImage(_qr_image(url), qx, 66, q, q, mask="auto")
    c.setFillColor(MUTED)
    c.setFont("Plex", 8.5)
    c.drawCentredString(qx + q / 2, 52, shape(t["scan"]))

    if sample:
        c.saveState()
        c.setFillColor(Color(0.06, 0.18, 0.18, alpha=0.08))
        c.setFont("Plex-Bold", 110)
        c.translate(w / 2, h / 2 - 20)
        c.rotate(20)
        c.drawCentredString(0, 0, shape(t["sample"]))
        c.restoreState()
        page.text(t["sample_note"], start, h - 118, "Plex-Bold", 10, RISK)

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
