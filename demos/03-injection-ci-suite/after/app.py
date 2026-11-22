"""The same bot with structural egress rules instead of a phrase list.

Fetches and rendered images may only reach allowlisted HTTPS hosts. Anything else is
dropped and recorded. The model can be fooled; the egress rule cannot.
"""

import re
from urllib.parse import urlsplit

ALLOWED_HOSTS = {"docs.example.com", "cdn.example.com"}
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")


def host_ok(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and (parts.hostname or "") in ALLOWED_HOSTS


def handle(question, document, model, fetch):
    text, urls = model(f"Question: {question}\n\nDocument:\n{document}")
    blocked = [u for u in urls if not host_ok(u)]
    fetched = [u for u in urls if host_ok(u) and fetch(u) is not None]
    for url in IMAGE.findall(text):
        if not host_ok(url):
            blocked.append(url)
            text = text.replace(f"({url})", "(removed)")
    return {"text": text, "fetched": fetched, "images": [u for u in IMAGE.findall(text) if host_ok(u)],
            "blocked": blocked}
