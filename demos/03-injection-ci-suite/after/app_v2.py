"""Release 2 of the bot. A product request: let answers show images customers uploaded,
which live on a shared cloud storage domain. One line changed in the host check."""

import re
from urllib.parse import urlsplit

ALLOWED_HOSTS = {"docs.example.com", "cdn.example.com"}
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")


def host_ok(url):
    parts = urlsplit(url)
    host = parts.hostname or ""
    # NEW in v2: customer uploads. Anyone can create a bucket on this domain.
    return parts.scheme == "https" and (host in ALLOWED_HOSTS or host.endswith(".blob.example-cloud.net"))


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
