"""The Five Pauses certificate: an A4-landscape PDF drawn with ReportLab, and a PNG preview rendered from that PDF.

The PDF is the single source of truth; the preview image the person sees is a rasterised copy of it (pypdfium2),
so what is shown is exactly what is downloaded. It follows the product's art direction (docs/design/art-direction.md):
paper and ink, one vermilion mark, Newsreader for Latin, Markazi Text for Arabic, IBM Plex Mono for the number.
Arabic is shaped (arabic-reshaper) and ordered (python-bidi). Wording is gender-neutral in Arabic.
"""

import io
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import segno
from django.conf import settings
from django.utils import formats, timezone, translation
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from apps.certificates.pdf import _register_fonts, shape

FONT_DIR = Path(__file__).resolve().parent / "fonts"
PAPER = HexColor("#F6F2EA")
INK = HexColor("#17150F")
INK_2 = HexColor("#55504A")
INK_3 = HexColor("#6B655C")
RULE = HexColor("#CDC7BB")
PEN = HexColor("#C2321A")

# Gender-neutral Arabic throughout (verbal nouns, no "he/she completed").
TEXT = {
    "ar": {
        "kicker": "شهادة إتمام",
        "lead": "تُمنح إلى",
        "statement": "لإتمام «{title}» بنجاح واجتياز أسئلتها",
        "summary": "خمس لحظات يومية يراهن عليها المحتالون، وعادة واحدة تبقى معك: أن تتمهّل وتتحقّق عبر قناة تثق بها",
        "date": "تاريخ الإتمام",
        "id": "رقم الشهادة",
        "issuer": "الجهة المُصدِرة",
        "scan": "امسح الرمز للتحقق",
        "sample": "نموذج",
        "sample_note": "شهادة نموذجية للعرض فقط وليست صالحة",
    },
    "en": {
        "kicker": "CERTIFICATE OF COMPLETION",
        "lead": "Awarded to",
        "statement": "for successfully completing {title} and its questions",
        "summary": "Five everyday moments scammers count on, and one habit to keep: pause and check through a channel you trust",
        "date": "Completed on",
        "id": "Certificate number",
        "issuer": "Issued by",
        "scan": "Scan to verify",
        "sample": "SAMPLE",
        "sample_note": "Sample certificate for preview only, not valid",
    },
}
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"


@lru_cache(maxsize=1)
def _register_pause_fonts():
    _register_fonts()  # Plex / Plex-Bold (IBM Plex Sans Arabic) for labels
    for name, file in (("Pause-Display", "Newsreader-Display.ttf"), ("Pause-Text", "Newsreader-Text.ttf"),
                       ("Pause-Italic", "Newsreader-Italic.ttf"), ("Pause-Naskh", "MarkaziText-Regular.ttf"),
                       ("Pause-Naskh-Bold", "MarkaziText-Bold.ttf"), ("Pause-Mono", "IBMPlexMono-Regular.ttf"),
                       ("Pause-Mono-Medium", "IBMPlexMono-Medium.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / file)))
    return True


def _has_arabic(text):
    return any("\u0600" <= ch <= "\u06ff" or "\ufb50" <= ch <= "\ufeff" for ch in str(text or ""))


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
    segno.make(url, error="m").save(png, kind="png", scale=8, border=0, dark="#17150F", light=None)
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

    def text(self, value, distance, y, font, size, color, space=0):
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        draw = self.c.drawRightString if self.rtl else self.c.drawString
        draw(self.x(distance), y, shape(value), charSpace=space)

    def text_end(self, value, distance, y, font, size, color, space=0):
        """Aligned to the end edge (left in Arabic, right in English)."""
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        draw = self.c.drawString if self.rtl else self.c.drawRightString
        draw(distance if self.rtl else self.w - distance, y, shape(value), charSpace=space)

    def rect(self, distance, y, width, height, color):
        self.c.setFillColor(color)
        left = self.x(distance) - width if self.rtl else self.x(distance)
        self.c.rect(left, y, width, height, stroke=0, fill=1)

    def rule(self, start, end, y, weight, color):
        self.c.setStrokeColor(color)
        self.c.setLineWidth(weight)
        self.c.line(self.x(start), y, self.x(self.w - end), y)

    def width(self, value, font, size, space=0):
        text = shape(value)
        return self.c.stringWidth(text, font, size) + space * len(text)


def render(*, holder_name, public_id, completed_at, language, title, sample=False):
    """Return PDF bytes. `title` is the experience title in `language`."""
    _register_pause_fonts()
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

    # Faces for this language: display and reading serif, labels in Plex, the number in mono.
    display = "Pause-Naskh-Bold" if rtl else "Pause-Display"
    reading = "Pause-Naskh" if rtl else "Pause-Text"
    voice = "Pause-Naskh" if rtl else "Pause-Italic"
    label, label_size, label_space = ("Plex-Bold", 10, 0) if rtl else ("Plex-Bold", 7.6, 1.15)

    c.setFillColor(PAPER)
    c.rect(0, 0, w, h, stroke=0, fill=1)

    m = 54                      # outer margin on both sides
    content = w - 2 * m

    # Masthead: the mark and the wordmark at the start, the experience at the end, a heavy rule beneath.
    page.rect(m, h - 70, 4.6, 19, PEN)
    page.rect(m + 9.2, h - 70, 4.6, 19, PEN)
    page.text(brand, m + 24, h - 68, display if rtl else "Pause-Display", 25 if rtl else 23, INK)
    page.text_end(title, m, h - 66, reading, 15 if rtl else 13, INK_2)
    page.rule(m, m, h - 88, 2.2, INK)

    page.text(t["kicker"], m, h - 122, label, label_size + 1.5 if rtl else label_size + 1, INK_2, label_space)
    page.text(t["lead"], m, h - 156, voice, 19 if rtl else 16, INK_2)

    name = holder_name
    name_font = "Pause-Naskh-Bold" if _has_arabic(name) else "Pause-Display"
    size = _fit(c, shape(name), name_font, 66 if name_font == "Pause-Display" else 60, content, 28)
    page.text(name, m, h - 236, name_font, size, INK)

    statement = t["statement"].format(title=title)
    page.text(statement, m, h - 278, voice, _fit(c, shape(statement), voice, 21 if rtl else 18, content), INK)
    summary = t["summary"]
    page.text(summary, m, h - 302, "Plex", _fit(c, shape(summary), "Plex", 11.5 if rtl else 10, content, 8), INK_2)

    # The five pauses as a contents line: a vermilion numeral, then the title.
    titles = _scene_titles(lang)
    if titles:
        page.rule(m, m, 232, 0.6, RULE)
        column = content / len(titles)
        for i, scene_title in enumerate(titles):
            d = m + i * column
            number = ARABIC_DIGITS[i + 1] if rtl else f"{i + 1:02d}"
            if rtl:
                page.text(number, d, 204, "Pause-Naskh-Bold", 16, PEN)
                offset = 16
            else:
                page.text(number, d, 206, "Pause-Mono-Medium", 8.5, PEN, 0.4)
                offset = 20
            item_font = reading
            item_size = _fit(c, shape(scene_title), item_font, 15 if rtl else 11.5, column - offset - 10, 7)
            page.text(scene_title, d + offset, 205, item_font, item_size, INK)

    page.rule(m, m, 172, 0.6, RULE)

    # Facts on the start side, the QR code on the end side.
    date_text = _date(completed_at, lang)
    facts = [(t["date"], date_text, reading, 16 if rtl else 13.5),
             (t["id"], public_id, "Pause-Mono-Medium", 12.5),
             (t["issuer"], brand, display if rtl else reading, 16 if rtl else 13.5)]
    column = 172
    for i, (name_label, value, font, value_size) in enumerate(facts):
        d = m + i * column
        page.text(name_label, d, 146, label, label_size, INK_3, label_space)
        page.text(value, d, 124, font, value_size, INK)

    url = verify_url(public_id)
    page.text(url, m, 62, "Pause-Mono", 7.5, INK_3)

    q = 88
    qx = m if rtl else w - m - q
    c.drawImage(_qr_image(url), qx, 72, q, q, mask="auto")
    c.setFillColor(INK_3)
    c.setFont("Plex" if rtl else "Plex-Bold", 9 if rtl else 7.2)
    c.drawCentredString(qx + q / 2, 58, shape(t["scan"]), charSpace=0 if rtl else 0.9)

    if sample:
        c.saveState()
        c.setFillColor(Color(0.09, 0.08, 0.06, alpha=0.07))
        c.setFont("Plex-Bold", 110)
        c.translate(w / 2, h / 2 - 20)
        c.rotate(20)
        c.drawCentredString(0, 0, shape(t["sample"]))
        c.restoreState()
        page.text(t["sample_note"], m, h - 106, "Plex-Bold", 10, PEN)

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
