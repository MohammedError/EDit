"""Course artworks: compositions made only from the shapes inside the EVE'S ARTS symbol, which fill as work is done.

The symbol gives four shapes: the ring, the dome (navy half), the lens (red half) and the stem. Everything here is built
from them: rings cut into sectors, rings standing on stems (arches), two arcs meeting (petals), stems with dome ends.

An artwork is a short list of pieces on a 400 x 300 sheet. At 0 it is a line drawing; at 1 it is painted. Between the two,
pieces are painted one after another and the next one fills from the bottom by exactly the fraction that is left, so the
picture is an honest progress indicator and never the only one: a sentence with the numbers always stands beside it.

The same geometry is drawn as SVG for the site and by ReportLab for certificates and email, so all of them match.
"""

import math

NAVY, DEEP, RED, WINE = "#0d4170", "#082c4d", "#be202f", "#8c1722"
MIST, PALE, SKY, BLUSH, WHITE = "#d5e3ef", "#edf2f6", "#8fb4d3", "#f3d9db", "#ffffff"
WIDTH, HEIGHT = 400, 300
GHOST = 0.16  # how strongly a piece not painted yet is tinted


# ---- Shapes as closed outlines: M(ove), L(ine), A(rc: centre, radius, from angle, to angle), Z ----------------------
# Angles are in degrees on the screen: 0 is right, 90 is down.

def sector(x, y, r, width, start, end):
    """Part of the ring."""
    return [("M", *_at(x, y, r, start)), ("A", x, y, r, start, end), ("L", *_at(x, y, r - width, end)), ("A", x, y, r - width, end, start), ("Z",)]


def ring(x, y, r, width):
    return [("M", x + r, y), ("A", x, y, r, 0, 180), ("A", x, y, r, 180, 360), ("Z",),
            ("M", x + r - width, y), ("A", x, y, r - width, 360, 180), ("A", x, y, r - width, 180, 0), ("Z",)]


def disc(x, y, r):
    return [("M", x + r, y), ("A", x, y, r, 0, 180), ("A", x, y, r, 180, 360), ("Z",)]


def dome(x, y, r):
    return [("M", x - r, y), ("A", x, y, r, 180, 360), ("Z",)]


def lens(x, y, r):
    return [("M", x + r, y), ("A", x, y, r, 0, 180), ("Z",)]


def quarter(x, y, r, corner):
    """A quarter of a disc whose right angle sits at (x, y); `corner` is the angle it opens from."""
    return [("M", x, y), ("L", *_at(x, y, r, corner)), ("A", x, y, r, corner, corner + 90), ("Z",)]


def stem(x, y, w, h):
    return [("M", x, y), ("L", x + w, y), ("L", x + w, y + h), ("L", x, y + h), ("Z",)]


def arch(x, y, r, width, height):
    """Half the ring standing on two stems. (x, y) is the centre of the curve."""
    i = r - width
    return [("M", x - r, y + height), ("L", x - r, y), ("A", x, y, r, 180, 360), ("L", x + r, y + height), ("L", x + i, y + height),
            ("L", x + i, y), ("A", x, y, i, 360, 180), ("L", x - i, y + height), ("Z",)]


def bend(x, y, r, width, length):
    """An arch lying on its side: two lanes that turn back."""
    i = r - width
    return [("M", x - length, y - r), ("L", x, y - r), ("A", x, y, r, -90, 90), ("L", x - length, y + r), ("L", x - length, y + i),
            ("L", x, y + i), ("A", x, y, i, 90, -90), ("L", x - length, y - i), ("Z",)]


def petal(x0, y0, x1, y1, bulge):
    """Two equal arcs meeting at both ends. `bulge` is half the width divided by half the length."""
    half = math.hypot(x1 - x0, y1 - y0) / 2
    r = half * (1 + bulge * bulge) / (2 * bulge)
    mx, my, along = (x0 + x1) / 2, (y0 + y1) / 2, math.atan2(y1 - y0, x1 - x0)
    side, spread = r - half * bulge, math.degrees(math.asin(half / r))
    out = []
    for sign in (1, -1):
        cx, cy = mx + sign * side * math.sin(along), my - sign * side * math.cos(along)
        middle = math.degrees(math.atan2(my - cy, mx - cx))
        out.append(("A", cx, cy, r, middle + spread, middle - spread))
    return [("M", x0, y0), out[0], out[1], ("Z",)]


def _at(x, y, r, angle):
    return x + r * math.cos(math.radians(angle)), y + r * math.sin(math.radians(angle))


# ---- The ten artworks --------------------------------------------------------------------------------------------------

ARTS = {
    # name: (sheet, line colour, is the sheet dark, pieces in the order they are painted)
    "horizon": (MIST, NAVY, False, [
        (DEEP, stem(0, 268, 400, 32)), (NAVY, dome(142, 268, 178)), (WHITE, disc(300, 96, 62)), (SKY, dome(318, 268, 118)), (RED, dome(262, 268, 64))]),
    "gate": (RED, WHITE, True, [
        (WHITE, arch(200, 190, 186, 40, 110)), (BLUSH, arch(200, 190, 136, 32, 110)), (NAVY, arch(200, 190, 94, 32, 110)), (WHITE, dome(200, 190, 52)),
        (WINE, stem(148, 200, 104, 100))]),
    "current": (NAVY, SKY, True, [
        (WHITE, sector(50, 150, 84, 38, 180, 360)), (SKY, sector(96, 150, 84, 38, 0, 180)), (RED, sector(188, 150, 84, 38, 180, 360)),
        (WHITE, sector(234, 150, 84, 38, 0, 180)), (SKY, sector(326, 150, 84, 38, 180, 360)), (RED, sector(372, 150, 84, 38, 0, 180))]),
    "summit": (PALE, NAVY, False, [
        (MIST, dome(48, 300, 104)), (SKY, dome(150, 300, 128)), (NAVY, dome(276, 300, 170)), (WHITE, dome(276, 300, 92)), (RED, ring(92, 92, 58, 24))]),
    "compass": (DEEP, SKY, True, [
        (WHITE, sector(206, 150, 138, 52, 186, 264)), (SKY, sector(206, 150, 138, 52, 276, 354)), (RED, sector(206, 150, 138, 52, 6, 84)),
        (MIST, sector(206, 150, 138, 52, 96, 174)), (WHITE, petal(206, 78, 206, 222, 0.3)), (RED, petal(134, 150, 278, 150, 0.3))]),
    "bridge": (BLUSH, WINE, False, [
        (NAVY, arch(98, 168, 92, 30, 72)), (NAVY, arch(302, 168, 92, 30, 72)), (RED, stem(0, 56, 400, 28)), (WINE, dome(200, 56, 40)),
        (SKY, lens(98, 250, 62)), (SKY, lens(302, 250, 62))]),
    "leaf": (WHITE, NAVY, False, [
        (NAVY, petal(200, 296, 200, 18, 0.34)), (RED, petal(200, 296, 62, 70, 0.3)), (SKY, petal(200, 296, 338, 70, 0.3)),
        (MIST, petal(200, 296, 12, 196, 0.26)), (WINE, petal(200, 296, 388, 196, 0.26))]),
    "spiral": (MIST, NAVY, False, [
        (NAVY, sector(204, 152, 146, 34, 180, 360)), (RED, sector(184, 152, 126, 34, 0, 180)), (WHITE, sector(204, 152, 106, 34, 180, 360)),
        (DEEP, sector(184, 152, 86, 34, 0, 180)), (RED, sector(204, 152, 66, 34, 180, 360)), (NAVY, sector(184, 152, 46, 34, 0, 180))]),
    "mosaic": (PALE, NAVY, False, [
        (NAVY, quarter(0, 150, 150, -90)), (RED, quarter(300, 0, 150, 90)), (SKY, quarter(0, 300, 150, -90)), (DEEP, quarter(300, 300, 150, 180)),
        (WHITE, dome(350, 150, 50)), (RED, lens(350, 150, 50)), (NAVY, quarter(400, 300, 100, 180))]),
    "relay": (NAVY, SKY, True, [
        (WHITE, bend(236, 150, 134, 30, 400)), (SKY, bend(236, 150, 96, 30, 400)), (RED, bend(236, 150, 58, 30, 400)), (MIST, stem(-40, 138, 250, 24)), (RED, dome(352, 278, 34))]),
}
NAMES = tuple(ARTS)
# Where to look when a tall, narrow frame shows only part of an artwork: the x that should stay in the middle.
FOCUS = {"horizon": 283, "summit": 113, "bridge": 98, "mosaic": 317, "relay": 300}
# Versions and certificates made with the first family keep a picture: each old name points to its closest successor.
EARLIER = {"halo": "compass", "arches": "gate", "bay": "bridge", "tide": "current", "rise": "summit", "marks": "mosaic",
           "orbit": "spiral", "fold": "leaf", "pair": "relay"}
LABELS = {
    "ar": {"horizon": "الأفق", "gate": "البوابة", "current": "التيار", "summit": "القمم", "compass": "البوصلة", "bridge": "الجسر",
           "leaf": "النبتة", "spiral": "اللولب", "mosaic": "الفسيفساء", "relay": "التتابع"},
    "en": {"horizon": "Horizon", "gate": "Gate", "current": "Current", "summit": "Summits", "compass": "Compass", "bridge": "Bridge",
           "leaf": "Plant", "spiral": "Spiral", "mosaic": "Mosaic", "relay": "Relay"},
}


def known(name):
    """The artwork a stored name stands for today, or None."""
    name = EARLIER.get(name, name)
    return name if name in ARTS else None


def default_for(course_id):
    """A steady choice for a course whose author has not picked one."""
    return NAMES[int(str(course_id).replace("-", "")[:8], 16) % len(NAMES)]


def of(course):
    """The artwork named in a snapshot's course data; versions from before artworks existed get the steady default."""
    return known(course.get("cover")) or default_for(course["id"])


def filled(name, progress):
    """How much of each piece is painted, 0 to 1, for a progress between 0 and 1."""
    count = len(ARTS[name][3])
    reach = max(0.0, min(1.0, progress)) * count
    return [max(0.0, min(1.0, reach - n)) for n in range(count)]


# ---- SVG -----------------------------------------------------------------------------------------------------------------

def _d(shape):
    out = []
    for kind, *v in shape:
        if kind == "Z":
            out.append("Z")
        elif kind == "A":
            x, y, r, start, end = v
            big, sweep = int(abs(end - start) > 180), int(end > start)
            tx, ty = _at(x, y, r, end)
            out.append(f"A{r:g} {r:g} 0 {big} {sweep} {tx:.2f} {ty:.2f}")
        else:
            out.append(f"{kind}{v[0]:.2f} {v[1]:.2f}")
    return "".join(out)


def svg(name, progress=1, live=False):
    """`live` keeps the line drawing under every piece, so a script can paint on (static/studio/js/artwork.js)."""
    sheet, line, _, pieces = ARTS[name]
    # A live picture states its progress, so artwork.js paints on from the true value (without it the arrival paint
    # read NaN and never played: found on 24 December 2026, docs/academy/visual/validation.md).
    known = f' data-progress="{max(0.0, min(1.0, float(progress))):.4f}"' if live else ""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false" data-art="{name}"{known}>'
           f'<path fill="{sheet}" d="M0 0H{WIDTH}V{HEIGHT}H0z"/>']
    amounts = filled(name, progress)
    if live or progress < 1:
        # One group, so a drawing motion can sweep across the whole picture at once (tokens.css, Sketch).
        out.append('<g class="art-lines">')
        # A light tint of every piece under its outline, so a picture not painted yet is still a whole composition and
        # never reads as an empty box (docs/academy/product-experience-audit.md A2).
        out += [f'<path class="art-ghost" fill="{line}" fill-opacity="{GHOST}" fill-rule="evenodd" d="{_d(shape)}"/>' for _, shape in pieces]
        out += [f'<path class="art-line" fill="none" stroke="{line}" stroke-width="1.5" vector-effect="non-scaling-stroke" d="{_d(shape)}"/>' for _, shape in pieces]
        out.append("</g>")
    for (fill, shape), amount in zip(pieces, amounts, strict=True):
        if amount or live:
            clip = f' clip-path="inset({(1 - amount) * 100:.2f}% -1% -1% -1%)"' if live or amount < 1 else ""
            out.append(f'<path class="art-fill" fill="{fill}" fill-rule="evenodd"{clip} d="{_d(shape)}"/>')
    return "".join(out) + "</svg>"


# ---- ReportLab -----------------------------------------------------------------------------------------------------------

def _trace(path, shape):
    for kind, *v in shape:
        if kind == "M":
            path.moveTo(v[0], -v[1])
        elif kind == "L":
            path.lineTo(v[0], -v[1])
        elif kind == "Z":
            path.close()
        else:
            x, y, r, start, end = v
            parts = max(1, math.ceil(abs(end - start) / 90))
            step = math.radians((end - start) / parts)
            k, a = 4 / 3 * math.tan(step / 4) * r, math.radians(start)
            for _ in range(parts):
                b = a + step
                path.curveTo(x + r * math.cos(a) - k * math.sin(a), -(y + r * math.sin(a) + k * math.cos(a)),
                             x + r * math.cos(b) + k * math.sin(b), -(y + r * math.sin(b) - k * math.cos(b)), x + r * math.cos(b), -(y + r * math.sin(b)))
                a = b


def _box(shape):
    """Top and bottom of a shape, close enough to clip by."""
    ys = []
    for kind, *v in shape:
        if kind in "ML":
            ys.append(v[1])
        elif kind == "A":
            low, high = sorted(v[3:])
            ys += [_at(*v[:3], low + (high - low) * n / 24)[1] for n in range(25)]
    return min(ys), max(ys)


def draw(canvas, name, left, bottom, width, height, progress=1, mirror=False):
    """The same artwork on a ReportLab canvas, filling the rectangle like `object-fit: cover` around its focus."""
    from reportlab.lib.colors import HexColor

    sheet, line, _, pieces = ARTS[known(name) or NAMES[0]]
    canvas.saveState()
    clip = canvas.beginPath()
    clip.rect(left, bottom, width, height)
    canvas.clipPath(clip, stroke=0, fill=0)
    scale = max(width / WIDTH, height / HEIGHT)
    canvas.translate(left + width / 2, bottom + (height + HEIGHT * scale) / 2)
    canvas.scale(-scale if mirror else scale, scale)
    half = width / scale / 2
    canvas.translate(-min(max(FOCUS.get(known(name), WIDTH / 2), half), WIDTH - half), 0)
    canvas.setFillColor(HexColor(sheet))
    canvas.rect(-400, -HEIGHT - 400, WIDTH + 800, HEIGHT + 800, stroke=0, fill=1)
    for (fill, shape), amount in zip(pieces, filled(known(name) or NAMES[0], progress), strict=True):
        if amount < 1:
            canvas.saveState()
            ghost = canvas.beginPath()
            _trace(ghost, shape)
            canvas.setFillColor(HexColor(line))
            canvas.setFillAlpha(GHOST)
            canvas.drawPath(ghost, stroke=0, fill=1, fillMode=0)
            canvas.restoreState()
            path = canvas.beginPath()
            _trace(path, shape)
            canvas.setStrokeColor(HexColor(line))
            canvas.setLineWidth(1.5 / scale)
            canvas.drawPath(path, stroke=1, fill=0)
        if amount:
            canvas.saveState()
            if amount < 1:
                top, low = _box(shape)
                window = canvas.beginPath()
                window.rect(-400, -low - 1, WIDTH + 800, (low - top) * amount + 1)
                canvas.clipPath(window, stroke=0, fill=0)
            path = canvas.beginPath()
            _trace(path, shape)
            canvas.setFillColor(HexColor(fill))
            canvas.drawPath(path, stroke=0, fill=1, fillMode=0)
            canvas.restoreState()
    canvas.restoreState()


def png(name, width, height, progress=1, mirror=False):
    """PNG bytes, for email."""
    import io

    import pypdfium2
    from reportlab.pdfgen import canvas as sheet_of

    buffer = io.BytesIO()
    page = sheet_of.Canvas(buffer, pagesize=(width, height))
    draw(page, name, 0, 0, width, height, progress, mirror)
    page.save()
    document = pypdfium2.PdfDocument(buffer.getvalue())
    try:
        image = document[0].render(scale=1).to_pil().convert("RGB")
    finally:
        document.close()
    out = io.BytesIO()
    image.quantize(48).save(out, format="PNG", optimize=True)
    return out.getvalue()
