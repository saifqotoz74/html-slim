#!/usr/bin/env python3
"""html-slim: shrink an HTML page to compact text before sending it to an LLM or a parser.

Raw HTML is mostly markup. This keeps what a model needs to read a page or find things to
click: visible text, headings, links (text + href), buttons, form fields (name, type,
placeholder), image alt text, and tables as rows. It drops scripts, styles, svg, comments,
hidden elements and all other attributes. Standard library only.
"""
import argparse
import sys
from html.parser import HTMLParser

SKIP = {"script", "style", "svg", "noscript", "template", "head", "iframe", "canvas"}
BLOCK = {"p", "div", "section", "article", "header", "footer", "main", "nav", "ul", "ol", "table", "form", "br", "hr", "blockquote", "pre"}
VOID = {"br", "hr", "img", "input", "meta", "link", "source", "area", "base", "col", "embed", "track", "wbr"}


class Slim(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0
        self.stack = []  # open non-void tags, to know what closes what
        self.href = None
        self.link_start = None

    def _w(self, s):
        self.out.append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = "hidden" in a or a.get("aria-hidden") == "true" or "display:none" in (a.get("style") or "").replace(" ", "")
        if tag not in VOID:
            self.stack.append((tag, hidden or tag in SKIP))
            if hidden or tag in SKIP:
                self.skip += 1
        if self.skip:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._w("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self._w("\n- ")
        elif tag == "tr":
            self._w("\n| ")
        elif tag in ("td", "th"):
            pass
        elif tag == "a" and a.get("href"):
            self.href = a["href"]
            self._w("[")
        elif tag == "button":
            self._w(" [button: ")
        elif tag == "input" and a.get("type", "text") != "hidden":
            label = a.get("placeholder") or a.get("aria-label") or ""
            self._w(" [input %s name=%s%s] " % (a.get("type", "text"), a.get("name", ""), (" '" + label + "'") if label else ""))
        elif tag == "textarea":
            self._w(" [textarea name=%s] " % a.get("name", ""))
        elif tag == "select":
            self._w(" [select name=%s] " % a.get("name", ""))
        elif tag == "img" and a.get("alt"):
            self._w(" [img: %s] " % a["alt"])
        elif tag in BLOCK:
            self._w("\n")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        # pop to the matching open tag (tolerates sloppy HTML)
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                while len(self.stack) > i:
                    t, skipped = self.stack.pop()
                    if skipped:
                        self.skip -= 1
                break
        else:
            return
        if self.skip:
            return
        if tag == "a" and self.href:
            self._w("](%s)" % self.href)
            self.href = None
        elif tag == "button":
            self._w("] ")
        elif tag in ("td", "th"):
            self._w(" | ")
        elif tag in ("p", "div", "section", "article", "ul", "ol", "table", "form"):
            self._w("\n")

    def handle_data(self, data):
        if not self.skip and data.strip():
            body = " ".join(data.split())
            self._w((" " if data[0].isspace() else "") + body + (" " if data[-1].isspace() else ""))


def slim(html):
    p = Slim()
    p.feed(html)
    p.close()
    text = "".join(p.out)
    lines = [" ".join(l.split()) for l in text.split("\n")]
    out, blank = [], False
    for l in lines:
        if not l:
            if not blank and out:
                out.append("")
            blank = True
        else:
            out.append(l)
            blank = False
    return "\n".join(out).strip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", nargs="?", help="HTML file (default: stdin)")
    ap.add_argument("--stats", action="store_true", help="print size reduction to stderr")
    a = ap.parse_args(argv)
    html = open(a.file, encoding="utf-8", errors="replace").read() if a.file else sys.stdin.read()
    out = slim(html)
    sys.stdout.write(out)
    if a.stats:
        print("%d -> %d characters (%.0f%% smaller)" % (len(html), len(out), 100 * (1 - len(out) / max(1, len(html)))), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
