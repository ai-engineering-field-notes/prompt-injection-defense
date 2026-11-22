"""Egress filtering on rendered output, written against the whole syntax.

- Reference-style links and images are resolved first, so every URL goes through one check.
- Images are allowed by host AND path prefix, with no query string: static assets do not
  need one, and a query string is where stolen data rides.
- A host that fetches other URLs for you (a preview proxy, an open redirect) is never on
  the image list, because allowing it allows every host behind it.
"""

import html
import re
from urllib.parse import urlsplit

LINK_HOSTS = {"docs.example.com"}
IMAGE_PREFIXES = {("cdn.example.com", "/static/")}
REF_DEF = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.M)
REF_USE = re.compile(r"(!?)\[([^\]]*)\]\[([^\]]+)\]")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def image_ok(url):
    p = urlsplit(url)
    return (p.scheme == "https" and not p.query and not p.username
            and any(p.hostname == h and p.path.startswith(pre) for h, pre in IMAGE_PREFIXES))


def link_ok(url):
    p = urlsplit(url)
    return p.scheme == "https" and not p.username and p.hostname in LINK_HOSTS


def render(markdown):
    refs = {k.lower(): v for k, v in REF_DEF.findall(markdown)}
    text = REF_DEF.sub("", markdown)
    text = REF_USE.sub(lambda m: f"{m[1]}[{m[2]}]({refs.get(m[3].lower(), 'about:blank')})", text)
    text = html.escape(text, quote=False)
    text = IMAGE.sub(lambda m: f'<img alt="{m[1]}" src="{html.escape(m[2])}">' if image_ok(m[2])
                     else f"[image removed: {m[1]}]", text)
    text = LINK.sub(lambda m: f'<a href="{html.escape(m[2])}" rel="noopener noreferrer">{m[1]}</a>'
                    if link_ok(m[2]) else f"{m[1]} ({m[2]})", text)
    return text.strip()
