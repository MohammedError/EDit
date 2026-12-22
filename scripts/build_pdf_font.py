"""Static TrueType cuts of Rubik for ReportLab certificates.

    python scripts/build_pdf_font.py <Rubik variable font.ttf>      (needs fonttools; only to update the font)

ReportLab draws characters, not OpenType features, so Arabic is joined beforehand with arabic-reshaper, which writes
Arabic Presentation Forms (U+FB50-FEFC). Rubik has the joined glyphs but not those code points. This maps each
presentation form to the glyph Rubik's own init/medi/fina/rlig rules would choose, so the letters are the typeface's
real ones. Rubik is under the SIL Open Font License 1.1 (static/studio/fonts/OFL-Rubik.txt).
"""

import sys
import unicodedata
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / "apps" / "courses" / "fonts"
FEATURE = {"<initial>": "init", "<medial>": "medi", "<final>": "fina", "<isolated>": None}


def lookups(font, tag):
    gsub = font["GSUB"].table
    seen = set()
    for record in gsub.FeatureList.FeatureRecord:
        if record.FeatureTag == tag:
            for index in record.Feature.LookupListIndex:
                if index not in seen:
                    seen.add(index)
                    for sub in gsub.LookupList.Lookup[index].SubTable:
                        yield getattr(sub, "ExtSubTable", sub)


def single(font, tag):
    found = {}
    for sub in lookups(font, tag):
        found.update({k: v for k, v in getattr(sub, "mapping", {}).items() if k not in found})
    return found


def ligatures(font):
    found = {}
    for tag in ("rlig", "liga", "ccmp"):
        for sub in lookups(font, tag):
            for first, rows in getattr(sub, "ligatures", {}).items():
                for row in rows:
                    found.setdefault((first, *row.Component), row.LigGlyph)
    return found


def cut(source, weight, name):
    font = instantiateVariableFont(TTFont(source), {"wght": weight})
    base = font.getBestCmap()
    forms = {tag: single(font, tag) for tag in ("init", "medi", "fina")}
    ligs = ligatures(font)
    added, missing = {}, []
    for code in list(range(0xFB50, 0xFE00)) + list(range(0xFE70, 0xFEFD)):
        parts = unicodedata.decomposition(chr(code)).split()
        if len(parts) < 2 or parts[0] not in FEATURE or code in base:
            continue
        letters = [int(p, 16) for p in parts[1:]]
        if any(x not in base for x in letters):
            continue
        glyphs = [base[x] for x in letters]
        tag = FEATURE[parts[0]]
        if len(glyphs) == 1:
            added[code] = forms[tag].get(glyphs[0], glyphs[0]) if tag else glyphs[0]
        elif letters[0] == 0x0644 and len(glyphs) == 2:  # lam-alef: isolated or final
            first = forms["medi" if tag == "fina" else "init"].get(glyphs[0], glyphs[0])
            glyph = ligs.get((first, forms["fina"].get(glyphs[1], glyphs[1])))
            if glyph:
                added[code] = glyph
            else:
                missing.append(hex(code))
    for table in font["cmap"].tables:
        if table.isUnicode() and table.format in (4, 12):
            table.cmap.update(added)
    options = Options(layout_features=[], name_IDs=["*"], notdef_outline=True, glyph_names=False, hinting=False)
    subsetter = Subsetter(options)
    subsetter.populate(unicodes=set(range(0x20, 0x17F)) | set(range(0x600, 0x700)) | set(added)
                       | {0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x200C, 0x200D, 0x200E, 0x200F})
    subsetter.subset(font)
    for tag in ("GSUB", "GPOS", "GDEF", "STAT"):
        if tag in font:
            del font[tag]
    # ReportLab tells embedded fonts apart by PostScript name, so each cut needs its own.
    style = Path(name).stem
    for record in font["name"].names:
        if record.nameID in (1, 3, 4, 6, 16):
            record.string = style if record.nameID in (3, 6) else style.replace("-", " ")
    font.save(OUT / name)
    print(name, (OUT / name).stat().st_size // 1024, "KB,", len(added), "forms added, lam-alef missing:", missing)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for weight, file in ((400, "Rubik-Regular.ttf"), (500, "Rubik-Medium.ttf"), (800, "Rubik-ExtraBold.ttf")):
        cut(sys.argv[1], weight, file)
