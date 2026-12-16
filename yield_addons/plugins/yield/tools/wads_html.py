"""Allow-list sanitizer for WADS report HTML (standard library only).

The reports are static documents: headings, tables, inline CSS and images (base64 ``<img>``, SVG only as a
``data:image/svg+xml`` image, where it cannot run script). Inline ``<svg>`` is dropped with its content.
Everything else is removed: scripts and other active elements with their content, event-handler
attributes, links, and any URL that is not a ``data:image`` URI. The dashboard serves the result under a
script-free CSP as a second line of defence.
"""
from __future__ import annotations

import re
from html import escape
from html.parser import HTMLParser

DOCUMENT_TAGS = {
    "html", "body", "div", "span", "p", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6", "b", "i", "u", "s",
    "strong", "em", "small", "sub", "sup", "pre", "code", "blockquote", "ul", "ol", "li", "dl", "dt", "dd",
    "table", "caption", "colgroup", "col", "thead", "tbody", "tfoot", "tr", "th", "td", "figure", "figcaption",
    "img", "section", "header", "footer", "center", "font", "label",
}
# Dropped together with everything inside them.
CONTENT_DROPPED = {
    "script", "noscript", "template", "iframe", "frameset", "object", "applet", "title",
    "textarea", "select", "option", "button", "math", "svg", "audio", "video", "canvas", "xmp", "plaintext", "noembed",
    "noframes",
}
VOID = {"br", "hr", "img", "col"}
# Void elements that are dropped: they have no content and no end tag to wait for.
VOID_DROPPED = {"embed", "frame", "source", "track", "param", "base", "link", "meta", "input", "keygen"}
ATTRIBUTES = {
    "class", "id", "title", "alt", "width", "height", "align", "valign", "border", "cellpadding", "cellspacing",
    "colspan", "rowspan", "span", "scope", "bgcolor", "color", "face", "size", "style", "dir", "lang",
}
DATA_IMAGE = re.compile(r"data:image/(?:png|jpeg|gif|webp|svg\+xml);base64,[A-Za-z0-9+/=\s]+", re.IGNORECASE)
UNSAFE_CSS = re.compile(r"url\s*\(|@import|expression\s*\(|javascript:|behavior\s*:|-moz-binding|<", re.IGNORECASE)


def _safe_value(name: str, value: str) -> bool:
    if name == "style":
        return not UNSAFE_CSS.search(value)
    return "javascript:" not in value.lower()


class _Sanitizer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.dropping: list[str] = []  # open content-dropped elements
        self.open: list[str] = []      # open allowed elements, for balanced closing
        self.style: list[str] | None = None

    def _attrs(self, tag, attrs):
        parts = []
        for name, value in attrs:
            name = name.lower()
            value = value or ""
            if tag == "img" and name == "src":
                if DATA_IMAGE.fullmatch(value.strip()):
                    parts.append(f' src="{escape(value.strip())}"')
                continue
            if name in ATTRIBUTES and _safe_value(name, value):
                parts.append(f' {name}="{escape(value)}"')
        return "".join(parts)

    def handle_starttag(self, tag, attrs):
        if self.dropping:
            if tag in CONTENT_DROPPED and tag not in VOID:
                self.dropping.append(tag)
            return
        if tag in VOID_DROPPED:
            return
        if tag in CONTENT_DROPPED:
            self.dropping.append(tag)
            return
        if tag == "style":
            self.style = []
            return
        if tag in DOCUMENT_TAGS:
            if tag == "img" and not any(n.lower() == "src" and DATA_IMAGE.fullmatch((v or "").strip())
                                        for n, v in attrs):
                return
            self.out.append(f"<{tag}{self._attrs(tag, attrs)}>")
            if tag not in VOID:
                self.open.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in CONTENT_DROPPED and self.dropping and self.dropping[-1] == tag:
            self.dropping.pop()

    def handle_endtag(self, tag):
        if self.dropping:
            if tag in self.dropping:
                del self.dropping[len(self.dropping) - 1 - self.dropping[::-1].index(tag):]
            return
        if tag == "style" and self.style is not None:
            css = "".join(self.style)
            if not UNSAFE_CSS.search(css):
                self.out.append(f"<style>{css}</style>")
            self.style = None
            return
        if tag in self.open:
            while self.open:
                last = self.open.pop()
                self.out.append(f"</{last}>")
                if last == tag:
                    break

    def handle_data(self, data):
        if self.dropping:
            return
        if self.style is not None:
            self.style.append(data)
            return
        self.out.append(escape(data, quote=False))

    def result(self) -> str:
        self.close()
        return "".join(self.out) + "".join(f"</{tag}>" for tag in reversed(self.open))


def has_content(document: str) -> bool:
    """Whether a sanitized document shows anything: text outside tags and styles, or an image."""
    body = re.sub(r"<style>.*?</style>", "", document, flags=re.DOTALL)
    return "<img " in body or bool(re.sub(r"<[^>]*>", "", body).strip())


class _Text(HTMLParser):
    """Visible text of a sanitized report: one line per heading, paragraph, caption or table row (cells joined
    by " | "); images become "[그림: alt]" without their data; styles are skipped."""
    BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "figcaption", "caption", "br", "table",
             "figure", "section", "pre", "blockquote", "dt", "dd"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.line: list[str] = []
        self.skip = 0

    def _flush(self):
        text = re.sub(r"\s+", " ", "".join(self.line)).strip(" |")
        if text:
            self.lines.append(text)
        self.line = []

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.skip += 1
        elif tag == "img":
            alt = next((v for n, v in attrs if n == "alt" and v), "")
            self.line.append(f" [그림: {alt}] " if alt else " [그림] ")
        elif tag in ("td", "th") and self.line:
            self.line.append(" | ")
        elif tag in self.BLOCK:
            self._flush()

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCK:
            self._flush()

    def handle_data(self, data):
        if not self.skip:
            self.line.append(data)


def report_text(document: str) -> str:
    """The text a reader sees in a sanitized report, without images, styles or markup."""
    parser = _Text()
    parser.feed(document)
    parser.close()
    parser._flush()
    return "\n".join(parser.lines)


def sanitize_report_html(text: str) -> str:
    """A self-contained, script-free HTML document holding only the allowed parts of ``text``."""
    parser = _Sanitizer()
    parser.feed(text)
    return '<!DOCTYPE html><meta charset="utf-8">' + parser.result()
