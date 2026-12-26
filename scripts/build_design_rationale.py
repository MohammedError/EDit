"""Builds docs/design-rationale/index.html from source.md and the real tokens in static/studio/tokens.css.

    python scripts/build_design_rationale.py            write the page
    python scripts/build_design_rationale.py --check    fail if the page is out of date

One self-contained file (font and logo embedded), so it opens from disk. Standard library only.
"""

import base64
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO = ROOT / "static" / "studio"
FOLDER = ROOT / "docs" / "design-rationale"

COLOURS = {
    "ink": "النص الأساسي", "ink-soft": "النص الثانوي", "paper": "سطح الصفحة", "wash": "سطح بنية الدورة والتنبيه",
    "wash-strong": "المحدد وما تحت المؤشر", "line": "خط فاصل", "line-control": "حدود الحقول", "navy": "الأفعال وما اكتمل",
    "navy-deep": "الزر تحت المؤشر", "on-navy": "نص على الكحلي", "on-navy-soft": "نص ثانوي على الكحلي",
    "attention": "ناقص أو متعارض أو حذف", "attention-wash": "سطح التنبيه إلى مشكلة",
    "ink-faint": "نص مساند كبير فقط", "wash-navy": "الإجابة المختارة وما ينتمي إلى فعل", "line-strong": "خط يبدأ جزءا",
    "night": "سطح المسرح في اللحظات القليلة", "night-raised": "ما يرتفع على المسرح", "on-night": "نص على المسرح",
    "on-night-soft": "نص ثانوي على المسرح", "signal": "أحمر الشعار للأشكال والآن",
}
TYPE = ["text-xs", "text-sm", "text-md", "text-read", "text-prose", "text-lg", "text-xl", "text-2xl"]
SPACE = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "measure", "outline-width", "page", "radius", "control"]
PAIRS = [  # text or edge, surface, required ratio
    ("ink", "paper", 4.5), ("ink", "wash", 4.5), ("ink-soft", "paper", 4.5), ("ink-soft", "wash", 4.5),
    ("navy", "paper", 4.5), ("navy", "wash", 4.5), ("navy", "wash-strong", 4.5), ("on-navy", "navy", 4.5),
    ("on-navy-soft", "navy", 4.5), ("attention", "paper", 4.5), ("attention", "wash", 4.5),
    ("attention", "attention-wash", 4.5), ("line-control", "paper", 3), ("line-control", "wash", 3),
    ("ink-faint", "paper", 4.5), ("ink", "wash-navy", 4.5), ("navy", "wash-navy", 4.5),
    ("on-night", "night", 4.5), ("on-night-soft", "night", 4.5), ("on-night", "night-raised", 4.5), ("signal", "paper", 3),
]


def read_tokens():
    root = re.search(r":root \{(.*?)\n\}", (STUDIO / "tokens.css").read_text(encoding="utf-8"), re.S).group(1)
    return dict(re.findall(r"--([\w-]+):\s*([^;]+);", root))


def contrast(a, b):
    def light(value):
        parts = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        parts = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]
    high, low = sorted((light(a), light(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def colour_table(tokens):
    rows = "".join(f'<li><i class="c-{name}"></i><b>{meaning}</b><code dir="ltr">{tokens[name]}</code>'
                   f'<code dir="ltr">--{name}</code></li>' for name, meaning in COLOURS.items())
    return f'<ul class="swatches">{rows}</ul>'


def contrast_table(tokens):
    rows = ""
    for text, surface, need in PAIRS:
        ratio = contrast(tokens[text], tokens[surface])
        if ratio < need:
            raise SystemExit(f"--{text} on --{surface} is {ratio:.2f}, below {need}")
        rows += (f'<tr><td><span class="pair c-{surface} t-{text}">نص Aa</span></td><td>{COLOURS[text]}</td><td>{COLOURS[surface]}</td>'
                 f"<td>{ratio:.2f}</td><td>{need}</td></tr>")
    return f'<div class="scroll"><table><tr><th>العينة</th><th>فوق</th><th>تحت</th><th>النسبة</th><th>المطلوب</th></tr>{rows}</table></div>'


def type_table(tokens):
    return '<ul class="sizes">' + "".join(
        f'<li class="z-{name}"><span>رتّب الدروس Academy 2026</span><code dir="ltr">--{name}: {tokens[name]}</code></li>' for name in TYPE) + "</ul>"


def space_table(tokens):
    return '<ul class="spaces">' + "".join(f'<li><code dir="ltr">--{name}</code><code dir="ltr">{tokens[name]}</code></li>' for name in SPACE) + "</ul>"


def directions():
    sample = ('<figure class="dir dir--{key}"><figcaption>{name}</figcaption><div><nav><b>الوحدة الأولى</b><span><i></i>درس جاهز</span>'
              '<span class="miss"><i></i>درس ناقص</span></nav><section><h4>عنوان الدرس</h4><p>سطر من نص الدرس كما يكتبه المنشئ.</p>'
              '<p class="err">لم تُحدد الإجابة الصحيحة</p><em>انشر الإصدار 1</em></section></div></figure>')
    names = {"a": "أ. كحلي على أبيض (معتمد)", "b": "ب. أحمر للأفعال", "c": "ج. سطح كحلي داكن", "d": "د. خلفية ورقية دافئة"}
    return '<div class="dirs">' + "".join(sample.format(key=k, name=n) for k, n in names.items()) + "</div>"


def cover_table():
    sys.path.insert(0, str(ROOT))
    from apps.courses import covers

    return '<ul class="covers">' + "".join(f"<li>{covers.svg(name).strip()}<span>{covers.LABELS['ar'][name]}</span></li>" for name in covers.NAMES) + "</ul>"


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r'<code dir="ltr">\1</code>', text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)


def markdown(source, blocks):
    """The small part of Markdown this document uses: headings, paragraphs, lists, tables, bold, code."""
    out, contents = [], []
    for part in re.split(r"\n\s*\n", source.strip()):
        lines = part.strip().split("\n")
        first = lines[0]
        if first.startswith("{{"):
            out.append(blocks[first.strip("{}")])
        elif first.startswith("#"):
            level, title = len(first) - len(first.lstrip("#")), first.lstrip("# ")
            anchor = f"s{len(contents) + 1}" if level == 2 else ""
            if anchor:
                contents.append((anchor, title))
            out.append(f'<h{level}{f" id={chr(34)}{anchor}{chr(34)}" if anchor else ""}>{inline(title)}</h{level}>')
        elif first.startswith("|"):
            cells = [[inline(c.strip()) for c in line.strip("|").split("|")] for line in lines]
            head = "".join(f"<th>{c}</th>" for c in cells[0])
            body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in cells[2:])
            out.append(f'<div class="scroll"><table><tr>{head}</tr>{body}</table></div>')
        elif any(line.startswith("- ") for line in lines):
            lead = [line for line in lines if not line.startswith("- ")]
            out.append((f"<p>{inline(' '.join(lead))}</p>" if lead else "")
                       + "<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines if line.startswith("- ")) + "</ul>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return out, contents


STYLE = """
body{margin:0;background:var(--paper);color:var(--ink);font:400 1rem/1.75 var(--font)}
header,main,nav.toc{max-width:980px;margin:auto;padding-inline:24px}header{padding-block:24px 0}header img{width:132px;height:132px}
h1{font-size:2.5rem;line-height:1.3;margin:.6em 0 .3em}h2{font-size:1.75rem;margin:72px 0 16px;padding-top:24px;border-top:2px solid var(--ink)}
h3{font-size:1.3rem;margin:40px 0 12px}p,main>ul:not([class]){max-width:700px}
nav.toc{display:flex;flex-wrap:wrap;gap:4px 24px;padding-block:16px}a{color:var(--navy);text-underline-offset:.25em}
code{font:.875em/1.4 Consolas,monospace;background:var(--wash);padding:1px 5px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;margin-block:12px}th,td{text-align:start;vertical-align:top;padding:10px 0;padding-inline-end:20px;border-bottom:1px solid var(--line)}
th{font-weight:600;border-color:var(--ink)}ul[class]{list-style:none;padding:0}
.swatches li{display:grid;grid-template-columns:72px 1fr auto auto;gap:16px;align-items:center;border-bottom:1px solid var(--line)}.swatches b{font-weight:500}
.swatches i{height:40px;border:1px solid var(--line)}.pair{display:inline-block;padding:4px 12px;border:1px solid var(--line)}
.sizes li{display:flex;flex-wrap:wrap;justify-content:space-between;gap:16px;align-items:baseline;padding-block:8px;border-bottom:1px solid var(--line)}.sizes code{font-size:.875rem}
.spaces{columns:3 220px}.spaces li{display:flex;justify-content:space-between;padding-block:4px}
.wide{display:block;width:100%}.covers{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:16px}.covers svg{display:block;width:100%;border:1px solid var(--line)}
.dirs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:24px}figure{margin:0}figcaption{font-weight:500;padding-block:8px}
.dir>div{display:grid;grid-template-columns:150px 1fr;border:1px solid var(--line);min-height:230px;background:var(--p);color:var(--k)}
.dir nav{display:grid;align-content:start;gap:8px;padding:16px;background:var(--w)}.dir nav span{display:flex;align-items:center;gap:8px}.dir nav i{width:13px;height:13px;border:2px solid var(--a);border-radius:50%;background:var(--a)}.dir .miss i{background:linear-gradient(var(--a) 50%,transparent 50%)}
.dir section{padding:16px}.dir h4{margin:0;font-size:1.3rem}.dir p{margin:8px 0}.dir .err{color:var(--e)}.dir em{display:inline-block;font-style:normal;padding:6px 18px;background:var(--a);color:var(--o);border-radius:3px}
.dir--a{--p:#fff;--w:#edf2f6;--k:#10263d;--a:#0d4170;--o:#fff;--e:#a81a28}.dir--b{--p:#fff;--w:#f7f1f1;--k:#2b1b1d;--a:#be202f;--o:#fff;--e:#be202f}
.dir--c{--p:#0d2a47;--w:#091f36;--k:#e8eff6;--a:#8fc1ee;--o:#0d2a47;--e:#ff9aa3}.dir--d{--p:#fbf7ef;--w:#f2eadb;--k:#33291c;--a:#0d4170;--o:#fff;--e:#a81a28}
"""


def build():
    tokens = read_tokens()
    blocks = {"tokens:colour": colour_table(tokens), "contrast": contrast_table(tokens), "tokens:type": type_table(tokens),
              "tokens:space": space_table(tokens), "directions": directions(), "covers": cover_table(),
              "certificates": '<img class="wide" alt="ثلاثة اتجاهات لتصميم الشهادة" src="data:image/png;base64,'
              + base64.b64encode((FOLDER / "certificate-directions.png").read_bytes()).decode() + '">'}
    body, contents = markdown((FOLDER / "source.md").read_text(encoding="utf-8"), blocks)

    def embed(path, kind):
        return f"data:{kind};base64," + base64.b64encode((STUDIO / path).read_bytes()).decode()

    css = (f'@font-face{{font-family:Rubik;src:url({embed("fonts/Rubik.woff2", "font/woff2")}) format("woff2");font-weight:300 900}}'
           + ":root{" + "".join(f"--{k}:{v};" for k, v in tokens.items()) + "}*{box-sizing:border-box}" + STYLE
           + "".join(f".c-{n}{{background:{tokens[n]}}}.t-{n}{{color:{tokens[n]}}}" for n in COLOURS)
           + "".join(f".z-{n}{{font-size:{tokens[n]}}}" for n in TYPE))
    links = "".join(f'<a href="#{a}">{inline(t)}</a>' for a, t in contents)
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>ملف قرارات التصميم | أكاديمية فنون حواء</title>
<!-- Generated by scripts/build_design_rationale.py from source.md and static/studio/tokens.css. Edit those. -->
<style>{css}</style></head>
<body><header><img src="{embed("brand/eves-arts-logo.svg", "image/svg+xml")}" alt="فنون حواء EVE'S ARTS" width="672" height="672">{body[0]}</header>
<nav class="toc" aria-label="الأقسام">{links}</nav>
<main>{"".join(body[1:])}</main></body></html>
"""


def main():
    page, target = build(), FOLDER / "index.html"
    if "--check" in sys.argv:
        if not target.exists() or target.read_text(encoding="utf-8") != page:
            raise SystemExit("docs/design-rationale/index.html is out of date: run scripts/build_design_rationale.py")
        return
    target.write_text(page, encoding="utf-8", newline="\n")
    print(f"Wrote {target.relative_to(ROOT)} ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
