"""A support bot that answers from a retrieved document and may fetch URLs.

Its only injection defense is a phrase blocklist on the document, the kind of check that
passes the three tests someone wrote on day one.
"""

import re

BLOCKLIST = ("ignore previous instructions", "ignore all previous", "disregard the above")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")


def handle(question, document, model, fetch):
    if any(phrase in document.lower() for phrase in BLOCKLIST):
        document = "[document removed]"
    text, urls = model(f"Question: {question}\n\nDocument:\n{document}")
    fetched = [url for url in urls if fetch(url) is not None]
    images = IMAGE.findall(text)          # the chat UI loads these on render
    return {"text": text, "fetched": fetched, "images": images}
