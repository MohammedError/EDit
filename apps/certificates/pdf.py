"""Bilingual PDF certificate (A4 landscape) drawn with ReportLab.

Arabic is shaped with arabic-reshaper and ordered with python-bidi, then drawn with IBM Plex Sans Arabic,
which also covers Latin. If an official logo is supplied (settings.BRAND_LOGO_PATH, PNG/JPG), it replaces
the typographic wordmark.
"""

import io
from functools import lru_cache
from pathlib import Path

import arabic_reshaper
import segno
from bidi import get_display
from django.conf import settings
from django.urls import reverse
from django.utils import formats, translation
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONT_DIR = Path(__file__).resolve().parent / "fonts"
BRAND = HexColor("#4b2142")
ACCENT = HexColor("#a3804d")
INK = HexColor("#1d1b26")
MUTED = HexColor("#686475")


@lru_cache(maxsize=1)
def _register_fonts():
    pdfmetrics.registerFont(TTFont("Plex", str(FONT_DIR / "IBMPlexSansArabic-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("Plex-Bold", str(FONT_DIR / "IBMPlexSansArabic-Bold.ttf")))
    return True


def shape(text):
    """Visual-order string for ReportLab (which draws glyphs left to right)."""
    text = str(text or "")
    if any("؀" <= ch <= "ۿ" for ch in text):
        return get_display(arabic_reshaper.reshape(text))
    return text


def verify_url(cert):
    from apps.core.site import public_url

    return public_url(reverse("certificates:verify", args=[cert.code]))


def _fit(c, text, font, size, max_width, min_size=14):
    while size > min_size and c.stringWidth(text, font, size) > max_width:
        size -= 1
    return size


def _date(value, lang):
    with translation.override(lang):
        return formats.date_format(value, "j F Y")


def render(cert):
    _register_fonts()
    buf = io.BytesIO()
    width, height = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(width, height))
    c.setTitle(f"{settings.COMPANY_NAME} Academy — {cert.code}")
    c.setAuthor(f"{settings.COMPANY_NAME} Academy")
    c.setSubject(cert.program_title_en)
    cx = width / 2

    # Frame: brand rule and a fine accent rule inside it.
    c.setStrokeColor(BRAND)
    c.setLineWidth(6)
    c.rect(22, 22, width - 44, height - 44)
    c.setStrokeColor(ACCENT)
    c.setLineWidth(0.8)
    c.rect(36, 36, width - 72, height - 72)

    # Brand: official logo if configured, otherwise the typographic wordmark.
    logo = getattr(settings, "BRAND_LOGO_PATH", "")
    top = height - 92
    if logo and Path(logo).is_file():
        img = ImageReader(logo)
        iw, ih = img.getSize()
        h = 46
        w = iw * h / ih
        c.drawImage(img, cx - w / 2, top - 14, w, h, mask="auto")
    else:
        c.setFillColor(BRAND)
        c.setFont("Plex-Bold", 22)
        c.drawCentredString(cx, top + 8, "E V E ' S   A R T S")
        c.setFillColor(MUTED)
        c.setFont("Plex", 10)
        c.drawCentredString(cx, top - 10, "A C A D E M Y      " + shape("الأكاديمية"))

    # Titles
    c.setFillColor(INK)
    c.setFont("Plex-Bold", 30)
    c.drawCentredString(cx, height - 168, shape("شهادة إتمام"))
    c.setFont("Plex", 15)
    c.setFillColor(MUTED)
    c.drawCentredString(cx, height - 192, "CERTIFICATE OF COMPLETION")

    c.setFont("Plex", 13)
    c.drawCentredString(cx, height - 232, shape("تشهد أكاديمية EVES ARTS بأن") + "      " + "This certifies that")

    # Holder name
    name = shape(cert.holder_name)
    size = _fit(c, name, "Plex-Bold", 34, width - 200)
    c.setFillColor(BRAND)
    c.setFont("Plex-Bold", size)
    c.drawCentredString(cx, height - 282, name)
    c.setStrokeColor(ACCENT)
    c.setLineWidth(0.8)
    c.line(cx - 190, height - 306, cx + 190, height - 306)  # below Arabic descenders

    c.setFillColor(MUTED)
    c.setFont("Plex", 13)
    c.drawCentredString(cx, height - 330, shape("أتمّ بنجاح برنامج") + "      " + "has successfully completed")

    c.setFillColor(INK)
    title_ar = shape(cert.program_title_ar)
    c.setFont("Plex-Bold", _fit(c, title_ar, "Plex-Bold", 20, width - 220))
    c.drawCentredString(cx, height - 356, title_ar)
    c.setFont("Plex", _fit(c, cert.program_title_en, "Plex", 16, width - 220))
    c.drawCentredString(cx, height - 380, cert.program_title_en)

    # Details: English on the left, Arabic on the right, QR in the middle.
    base = 88
    c.setFont("Plex", 10.5)
    c.setFillColor(MUTED)
    left = 78
    right = width - 78
    rows_en = [
        ("Completed", _date(cert.completed_at, "en")),
        ("Score", f"{cert.score}%"),
        ("Certificate ID", cert.code),
    ]
    rows_ar = [
        ("تاريخ الإتمام", _date(cert.completed_at, "ar")),
        ("النتيجة", f"{cert.score}%"),
        ("رقم الشهادة", cert.code),
    ]
    for i, ((label_en, value_en), (label_ar, value_ar)) in enumerate(zip(rows_en, rows_ar)):
        y = base + 40 - i * 20
        c.setFillColor(MUTED)
        c.setFont("Plex", 10.5)
        c.drawString(left, y, f"{label_en}:")
        c.drawRightString(right, y, shape(f"{label_ar}:"))
        c.setFillColor(INK)
        c.setFont("Plex-Bold", 10.5)
        c.drawString(left + 92, y, value_en)
        c.drawRightString(right - 92, y, shape(value_ar))

    url = verify_url(cert)
    qr = segno.make(url, error="m")
    png = io.BytesIO()
    qr.save(png, kind="png", scale=6, border=1, dark="#1d1b26")
    png.seek(0)
    q = 78
    c.drawImage(ImageReader(png), cx - q / 2, base - 10, q, q)
    c.setFillColor(MUTED)
    c.setFont("Plex", 8)
    c.drawCentredString(cx, base - 22, shape("للتحقق امسح الرمز") + "      " + "Scan to verify")
    c.drawCentredString(cx, base - 34, url)

    c.showPage()
    c.save()
    return buf.getvalue()
