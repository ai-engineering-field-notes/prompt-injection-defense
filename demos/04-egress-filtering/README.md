# Egress filtering that covers the whole syntax

## Problem

`before/render.py` filters inline markdown links and images against a host allowlist, which looks complete. It has the two gaps EchoLeak used against Microsoft 365 Copilot: reference-style markdown (`![logo][r1]` with `[r1]: https://...` on another line) is not checked, and the allowlist includes a host that fetches any URL it is given.

## Business pain

Data leaves through an image request with no click. In EchoLeak (CVE-2025-32711) the image URL went through a Microsoft Teams endpoint that the Content Security Policy already allowed, which then requested the attacker's server.

## Fix

`after/render.py` resolves reference-style links and images before filtering, so every URL passes one check. Images are allowed by host and path prefix with no query string, because static assets need neither and stolen data rides in the query. Proxies and redirectors never go on the image list: allowing one allows every host behind it.

## Proof

```
uv run pytest demos/04-egress-filtering
```

Before: the reference-style image and the proxied image both render with data in the URL. After: both are removed, query strings and other paths on our own CDN are refused, and our own links and images still render, inline or reference-style.
