"""Model markdown to HTML, with the usual link and image filter.

Inline links and images are checked against a host allowlist. It looks complete, and it
has the two gaps EchoLeak went through: reference-style markdown is not checked, and the
allowlist trusts a host that will fetch any URL it is given.
"""

import html
import re
from urllib.parse import urlsplit

ALLOWED_HOSTS = {"docs.example.com", "cdn.example.com", "preview.example-cdn.com"}  # last one: link previews
INLINE_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
INLINE_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
REF_IMAGE = re.compile(r"!\[([^\]]*)\]\[([^\]]+)\]")
REF_DEF = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.M)


def host_ok(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and (parts.hostname or "") in ALLOWED_HOSTS


def render(markdown):
    text = html.escape(markdown, quote=False)
    text = INLINE_IMAGE.sub(lambda m: f'<img alt="{m[1]}" src="{m[2]}">' if host_ok(m[2]) else "", text)
    text = INLINE_LINK.sub(lambda m: f'<a href="{m[2]}">{m[1]}</a>' if host_ok(m[2]) else m[1], text)
    refs = dict(REF_DEF.findall(text))
    text = REF_DEF.sub("", text)
    return REF_IMAGE.sub(lambda m: f'<img alt="{m[1]}" src="{refs.get(m[2], "")}">', text).strip()
