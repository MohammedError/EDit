"""Rebuilds author HTML from a short allowlist. Nothing from the input is copied through except escaped text and
checked link addresses, so what is stored is safe to render."""

from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit

BLOCKS = {"p": "p", "div": "p", "h1": "h3", "h2": "h3", "h3": "h3", "h4": "h3", "h5": "h3", "h6": "h3",
          "blockquote": "p", "pre": "p", "tr": "p"}
SKIP = {"script", "style", "template", "head", "title", "svg", "math", "iframe", "object", "noscript"}
VOID = {"br", "img", "hr", "input", "meta", "link", "col", "wbr", "source", "embed", "area", "base", "track"}
MAX_HTML = 60_000


def safe_href(value):
    value = (value or "").strip()
    if any(ord(ch) < 33 for ch in value):
        return ""
    try:
        parts = urlsplit(value)
    except ValueError:
        return ""
    if parts.scheme in {"http", "https"} and parts.netloc:
        return value
    if parts.scheme == "mailto" and "@" in parts.path:
        return value
    return ""


class _Rebuild(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.buffer, self.inline = [], [], []
        self.block = self.list = None
        self.skipping = []
        self.has_text = False

    def _open(self, tag):
        self._close_block()
        if tag == "li":
            if not self.list:
                self._open_list("ul")
        else:
            self._close_list()
        self.block, self.buffer, self.has_text = tag, [], False

    def _open_list(self, tag):
        self._close_list()
        self.list = tag
        self.out.append(f"<{tag}>")

    def _close_inline(self, until=None):
        while self.inline:
            tag = self.inline.pop()
            self.buffer.append(f"</{tag}>")
            if tag == until:
                break

    def _close_block(self):
        if self.block:
            self._close_inline()
            if self.has_text:
                body = "".join(self.buffer).strip()
                while body.endswith("<br>"):
                    body = body[:-4].rstrip()
                self.out.append(f"<{self.block}>{body}</{self.block}>")
        self.block = None

    def _close_list(self):
        self._close_block()
        if self.list:
            if self.out[-1] == f"<{self.list}>":
                self.out.pop()
            else:
                self.out.append(f"</{self.list}>")
        self.list = None

    def handle_starttag(self, tag, attrs):
        if self.skipping:
            if tag == self.skipping[-1]:
                self.skipping.append(tag)
            return
        if tag in SKIP:
            self.skipping.append(tag)
        elif tag in {"ul", "ol"}:
            self._close_block()
            if not self.list:  # nested lists are flattened into the outer one
                self._open_list(tag)
        elif tag == "li":
            self._open("li")
        elif tag in BLOCKS:
            if self.block == "li":
                if self.has_text:
                    self.buffer.append("<br>")
            else:
                self._open(BLOCKS[tag])
        elif tag == "br":
            if self.block and self.has_text:
                self.buffer.append("<br>")
        elif tag in {"strong", "b"}:
            if "strong" not in self.inline and self.block != "h3":
                self._ensure_block()
                self.buffer.append("<strong>")
                self.inline.append("strong")
        elif tag == "a":
            href = safe_href(dict(attrs).get("href"))
            if href and "a" not in self.inline:
                self._ensure_block()
                self.buffer.append(f'<a href="{escape(href)}" target="_blank" rel="noopener noreferrer">')
                self.inline.append("a")

    def handle_startendtag(self, tag, attrs):
        if tag in VOID:
            self.handle_starttag(tag, attrs)
        else:
            self.handle_starttag(tag, attrs)
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.skipping:
            if tag == self.skipping[-1]:
                self.skipping.pop()
            return
        tag = {"b": "strong"}.get(tag, tag)
        if tag in self.inline:
            self._close_inline(until=tag)
        elif tag in {"ul", "ol"}:
            self._close_list()
        elif tag == "li" or (tag in BLOCKS and self.block != "li"):
            self._close_block()

    def _ensure_block(self):
        if not self.block:
            self._open("li" if self.list else "p")

    def handle_data(self, data):
        if self.skipping:
            return
        text = data.replace("\u00a0", " ")
        if not text.strip():
            if self.block and self.has_text:
                self.buffer.append(" ")
            return
        self._ensure_block()
        self.has_text = True
        self.buffer.append(escape(text, quote=False))


def clean_html(value):
    if not isinstance(value, str):
        return ""
    parser = _Rebuild()
    parser.feed(value[:MAX_HTML])
    parser.close()
    parser._close_list()
    return "".join(parser.out)
