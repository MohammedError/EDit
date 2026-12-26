"""Pictures for email, served from the site at fixed addresses (static/studio/brand/email/).

Mail apps show pictures linked over HTTPS more reliably than pictures carried inside the message: Outlook on phones
showed the inline logo as a broken box (owner report, 23 December 2026). Every email therefore links:
  logo.png                 the official EVE'S ARTS logo (symbol, فنون حواء and EVE'S ARTS), from eves-arts-logo.png
  art-<name>-<rtl|ltr>.png each course picture complete as a wide band, read in the text's direction
  exhibit-<name>-<rtl|ltr>.png each painting in its true proportion (4 by 3), hung framed in the certificate email
The names never change with content, so emails already sent keep their pictures after later deployments.

Run after changing the logo or apps/courses/covers.py:  python scripts/build_email_assets.py
"""

import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image  # noqa: E402

OUT = ROOT / "static" / "studio" / "brand" / "email"
LOGO_WIDTH = 280  # shown at 140px, twice the pixels for dense screens
ART = (1200, 500)  # shown at 600 x 250
EXHIBIT = (960, 720)  # shown at 480 x 360


def png(image, colours=None):
    buffer = io.BytesIO()
    (image.quantize(colours) if colours else image).save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def main():
    import os

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    os.environ.setdefault("DJANGO_SECRET_KEY", "build-only")
    import django

    django.setup()
    from apps.courses import covers

    OUT.mkdir(parents=True, exist_ok=True)
    logo = Image.open(ROOT / "static" / "studio" / "brand" / "eves-arts-logo.png").convert("RGB")
    logo = logo.resize((LOGO_WIDTH, round(logo.height * LOGO_WIDTH / logo.width)), Image.LANCZOS)
    (OUT / "logo.png").write_bytes(png(logo, 256))
    written = ["logo.png"]
    for name in covers.NAMES:
        for direction in ("rtl", "ltr"):
            data = covers.png(name, ART[0], ART[1], 1, mirror=direction == "rtl")
            (OUT / f"art-{name}-{direction}.png").write_bytes(data)
            written.append(f"art-{name}-{direction}.png")
            data = covers.png(name, EXHIBIT[0], EXHIBIT[1], 1, mirror=direction == "rtl")
            (OUT / f"exhibit-{name}-{direction}.png").write_bytes(data)
            written.append(f"exhibit-{name}-{direction}.png")
    total = sum((OUT / f).stat().st_size for f in written)
    print(len(written), "files,", total // 1024, "KB in", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
