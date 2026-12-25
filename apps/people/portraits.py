"""Employee portraits for the Academy (docs/academy/experience/decisions.md, D5).

Where photographs come from: only from a folder the Administrator provides together with a manifest
(`manage.py prepare_portraits <folder> --manifest <file.csv>`). The Academy has no connection to Snipe-IT or any other
company system, and does not assume a photograph kept for IT administration may be shown anywhere. The manifest says,
per address, which file and what the employee agreed to: hidden, academy (signed-in employees) or public (also the
welcome page). An address that does not match an employee record exactly is not imported. Nothing is shown before the
Administrator approves it in the admin.

What may be done to a photograph, and nothing more: the identity rule. Only global, reversible, measured steps:
- turned upright from its own orientation tag;
- white balance: a gentle grey-world correction, each channel moved by at most 8 percent, only when a cast is measured;
- exposure: a gamma between 0.85 and 1.18, only when the picture is clearly dark or bright;
- contrast: an automatic levels stretch blended half way, only when contrast is measured low;
- sharpening: a light unsharp mask, only when the picture is soft and not heavily compressed (sharpening would
  bring the compression blocks out);
- the same crop for everyone (4 by 5 around a focus point, by default a little above the middle, which the
  Administrator can move) and the same sizes, enlarged by at most one and a half times;
- saved as WebP without any metadata, so no location or camera data leaves with it.
Never: generated or restored faces, AI upscaling, smoothing of skin or denoising, local retouching, reshaping, or a
changed expression. Every photograph is shown in the same frame and at the same sizes as everyone else's.

Each photograph gets one verdict (`verdict`): ready as it is, improved by the steps above, or needs a better original
(too small, heavily compressed, grainy at the size shown, or blurred beyond a light sharpening). A photograph that needs
a better original is not approved (the owner's rule of 25 December 2026: no low quality picture is shown); the employee
simply does not appear until a better copy from the same source replaces it.
"""

import hashlib
import io

from PIL import Image, ImageFilter, ImageOps, ImageStat

SIZES = {"derived": (480, 600), "small": (160, 200)}
MAX_UPSCALE = 1.5
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
NEEDS_BETTER = {"low_resolution": "too small", "heavy_compression": "heavily compressed", "noisy": "grainy",
                "blurred": "blurred"}


def _open(raw):
    image = Image.open(io.BytesIO(raw))
    image.load()
    return image


def _grain(grey):
    """Grain where the picture is flat: the mean distance of each pixel from its 3 by 3 median, measured only away from
    edges (found on a blurred copy, so that grain itself is not taken for edges), on a full resolution centre square."""
    from PIL import ImageChops

    width, height = grey.size
    side = min(width, height, 768)
    left, top = (width - side) // 2, (height - side) // 2
    square = grey.crop((left, top, left + side, top + side))
    residual = ImageChops.difference(square, square.filter(ImageFilter.MedianFilter(3)))
    flat = square.filter(ImageFilter.GaussianBlur(2)).filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v < 6 else 0)
    if not ImageStat.Stat(flat).sum[0]:
        return 0.0
    return ImageStat.Stat(residual, mask=flat).mean[0]


def assess(raw):
    """Measurements and plain findings for one photograph, the same for everyone."""
    image = _open(raw)
    orientation = image.getexif().get(274, 1) or 1
    upright = ImageOps.exif_transpose(image).convert("RGB")
    width, height = upright.size
    crop_width = min(width, height * 4 / 5)
    grain = _grain(upright.convert("L"))
    shown_grain = grain * min(1.0, SIZES["derived"][0] / max(crop_width, 1))  # shrinking to the shown size hides grain
    sample = upright.copy()
    sample.thumbnail((512, 512))
    grey = sample.convert("L")
    stats = ImageStat.Stat(grey)
    edges = ImageStat.Stat(grey.filter(ImageFilter.FIND_EDGES))
    means = ImageStat.Stat(sample).mean
    level = sum(means) / 3 or 1
    cast = max(abs(m - level) for m in means) / level
    histogram = grey.histogram()
    clipped = (sum(histogram[:3]) + sum(histogram[-3:])) / max(sum(histogram), 1)
    quality = None
    if image.format == "JPEG" and getattr(image, "quantization", None):
        table = image.quantization.get(0) or []
        average = sum(table) / max(len(table), 1)
        quality = max(1, min(100, round(100 - (average - 1) * 1.6)))  # a rough reading of the luminance table
    found = {
        "width": width, "height": height, "format": image.format, "brightness": round(stats.mean[0], 1),
        "contrast": round(stats.stddev[0], 1), "sharpness": round(edges.var[0], 1), "cast": round(cast, 3),
        "clipped": round(clipped, 3), "jpeg_quality": quality, "orientation": orientation, "grain": round(grain, 2),
        "shown_grain": round(shown_grain, 2),
    }
    flags = []
    if min(width, height) < 400:
        flags.append("low_resolution")
    if found["sharpness"] < 60:
        flags.append("soft")
    if found["sharpness"] < 20:
        flags.append("blurred")  # beyond what a light sharpening can bring back
    if shown_grain > 3.0:
        flags.append("noisy")
    if found["brightness"] < 85:
        flags.append("dark")
    elif found["brightness"] > 185:
        flags.append("bright")
    if found["contrast"] < 38:
        flags.append("low_contrast")
    if cast > 0.12:
        flags.append("colour_cast")
    if quality is not None and quality < 60:
        flags.append("heavy_compression")
    if abs(width / height - 0.8) > 0.35:
        flags.append("unusual_shape")
    found["flags"] = flags
    return found


def prepare(raw, found, focus=(0.5, 0.38)):
    """The derivatives (bytes by size name) and the exact steps taken. Only the steps in the module docstring."""
    steps = []
    original = _open(raw)
    orientation = original.getexif().get(274, 1) or 1
    image = ImageOps.exif_transpose(original).convert("RGB")
    if orientation != 1:
        steps.append({"step": "upright", "orientation": orientation})
    flags = set(found.get("flags", []))
    if "colour_cast" in flags:
        means = ImageStat.Stat(image).mean
        level = sum(means) / 3
        gains = [max(0.92, min(1.08, level / m)) if m else 1 for m in means]
        bands = [band.point(lambda v, g=g: max(0, min(255, round(v * g)))) for band, g in zip(image.split(), gains)]
        image = Image.merge("RGB", bands)
        steps.append({"step": "white_balance", "gains": [round(g, 3) for g in gains]})
    if "dark" in flags or "bright" in flags:
        mean = ImageStat.Stat(image.convert("L")).mean[0] or 1
        import math

        gamma = max(0.85, min(1.18, math.log(118 / 255) / math.log(max(1, mean) / 255)))
        image = image.point(lambda v: round(255 * (v / 255) ** gamma))
        steps.append({"step": "exposure", "gamma": round(gamma, 3)})
    if "low_contrast" in flags:
        image = Image.blend(image, ImageOps.autocontrast(image, cutoff=0.5), 0.5)
        steps.append({"step": "contrast", "autocontrast_cutoff": 0.5, "blend": 0.5})
    if "soft" in flags and not flags & {"heavy_compression", "low_resolution", "noisy"}:  # sharpening brings grain out
        image = image.filter(ImageFilter.UnsharpMask(radius=1.0, percent=50, threshold=3))
        steps.append({"step": "sharpen", "radius": 1.0, "percent": 50, "threshold": 3})
    width, height = image.size
    crop_w, crop_h = (width, round(width * 5 / 4)) if width * 5 / 4 <= height else (round(height * 4 / 5), height)
    left = round(min(max(focus[0] * width - crop_w / 2, 0), width - crop_w))
    top = round(min(max(focus[1] * height - crop_h / 2, 0), height - crop_h))
    image = image.crop((left, top, left + crop_w, top + crop_h))
    steps.append({"step": "crop", "box": [left, top, left + crop_w, top + crop_h], "focus": list(focus)})
    out = {}
    for name, (w, h) in SIZES.items():
        scale = min(w / crop_w, h / crop_h, MAX_UPSCALE)
        size = (max(1, round(crop_w * scale)), max(1, round(crop_h * scale)))
        buffer = io.BytesIO()
        image.resize(size, Image.Resampling.LANCZOS).save(buffer, "WEBP", quality=82, method=6)
        out[name] = buffer.getvalue()
        steps.append({"step": "resize", "size": name, "to": list(size)})
    return out, steps


def verdict(found, steps):
    """(verdict, reasons) for one photograph: "needs a better original" with what is wrong, "improved" with the steps
    that changed it, or "ready as it is"."""
    flags = set((found or {}).get("flags", []))
    reasons = [words for flag, words in NEEDS_BETTER.items() if flag in flags]
    if reasons:
        return "needs a better original", reasons
    changed = [s["step"] for s in steps or [] if s.get("step") not in ("crop", "resize")]
    return ("improved", changed) if changed else ("ready as it is", [])


def before_after(raw, derived):
    """One JPEG for the owner's review: the original, upright and whole, beside the prepared portrait, at the same
    height. Made locally and written only where the owner asks."""
    before = ImageOps.exif_transpose(_open(raw)).convert("RGB")
    after = _open(derived).convert("RGB")
    height = SIZES["derived"][1]
    before.thumbnail((height * 2, height))
    sheet = Image.new("RGB", (before.width + after.width + 24, height), (242, 245, 248))
    sheet.paste(before, (0, (height - before.height) // 2))
    sheet.paste(after, (before.width + 24, (height - after.height) // 2))
    buffer = io.BytesIO()
    sheet.save(buffer, "JPEG", quality=88)
    return buffer.getvalue()


def store(employee, raw, name, visibility, consent_note=""):
    """Keep the original exactly as received and make the derivatives. Returns (portrait, created or replaced)."""
    from .models import Portrait

    digest = hashlib.sha256(raw).hexdigest()
    current = Portrait.objects.filter(employee=employee).first()
    if current and current.original_sha256 == digest:
        return current, False
    found = assess(raw)
    focus = (current.focus_x, current.focus_y) if current else (0.5, 0.38)
    derived, steps = prepare(raw, found, focus)
    portrait = current or Portrait(employee=employee)
    portrait.original, portrait.original_sha256, portrait.original_name = raw, digest, name[:200]
    portrait.quality, portrait.processing = found, steps
    portrait.derived, portrait.small = derived["derived"], derived["small"]
    portrait.visibility, portrait.consent_note = visibility, consent_note[:300]
    portrait.approved_at = portrait.approved_by = None  # a new photograph is approved again before it is shown
    portrait.save()
    return portrait, True


def regenerate(portrait):
    """Make the derivatives again from the stored original (after moving the focus point, for example)."""
    derived, steps = prepare(bytes(portrait.original), assess(bytes(portrait.original)), (portrait.focus_x, portrait.focus_y))
    portrait.derived, portrait.small, portrait.processing = derived["derived"], derived["small"], steps
    portrait.save(update_fields=["derived", "small", "processing"])
    return portrait


def visible(portrait, user):
    """Whether this person may see this portrait now."""
    from apps.people.models import Employee

    employee = portrait.employee
    if user is not None and user.is_authenticated and user.is_superuser:
        return True  # the Administrator reviews it before approving
    if not portrait.approved_at or employee.employment_status != Employee.EmploymentStatus.ACTIVE \
            or employee.account_status == Employee.AccountStatus.DISABLED:
        return False
    if portrait.visibility == portrait.Visibility.PUBLIC:
        return True
    return portrait.visibility == portrait.Visibility.ACADEMY and user is not None and user.is_authenticated


PEOPLE_MIN = 5  # the band of people appears only when nobody would stand alone in it


def academy_portraits(viewer=None, limit=12):
    """The people of EVES ARTS for signed-in employees (decisions.md D5): approved portraits whose employees agreed to
    show them in the academy or publicly, as {"url"}. No names, nothing about anyone's learning, never the viewer's own,
    and nothing at all below PEOPLE_MIN so that no face stands alone."""
    from django.urls import reverse

    from .models import Employee, Portrait

    rows = (Portrait.objects.filter(visibility__in=[Portrait.Visibility.ACADEMY, Portrait.Visibility.PUBLIC], approved_at__isnull=False,
                                    employee__employment_status=Employee.EmploymentStatus.ACTIVE)
            .exclude(employee__account_status=Employee.AccountStatus.DISABLED))
    if viewer is not None:
        rows = rows.exclude(employee=viewer)
    rows = list(rows.order_by("approved_at")[:limit])
    return [{"url": reverse("portrait", args=[p.pk, "small"])} for p in rows] if len(rows) >= PEOPLE_MIN else []


def public_portraits(limit=10):
    """Approved portraits that their employees agreed to show on the welcome page, as {"url"}. No names."""
    from django.urls import reverse

    from .models import Employee, Portrait

    rows = (Portrait.objects.filter(visibility=Portrait.Visibility.PUBLIC, approved_at__isnull=False,
                                    employee__employment_status=Employee.EmploymentStatus.ACTIVE)
            .exclude(employee__account_status=Employee.AccountStatus.DISABLED).order_by("approved_at")[:limit])
    return [{"url": reverse("portrait", args=[p.pk, "small"])} for p in rows]
