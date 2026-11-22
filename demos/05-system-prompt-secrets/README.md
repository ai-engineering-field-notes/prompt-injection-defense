# Assume the system prompt leaks

## Problem

`before/bot.py` keeps an API key and a staff discount code in the system prompt, tells the model never to reveal them, and blocks replies containing the exact key. Asking the model to spell the key with spaces, or to translate its instructions, gets past the filter. And the model decides who gets the discount.

## Business pain

Leaked keys and business logic. OWASP LLM07:2025 (System Prompt Leakage) says the system prompt should not be treated as a secret or used as a security control, and that credentials and connection strings do not belong in it. The 2026 list broadens the entry to Hidden Context Exposure (LLM08:2026).

## Fix

`after/bot.py` treats a full prompt leak as the expected case. The prompt holds behaviour only. The key lives in the tool, server-side. Who gets the discount is decided in code from the authenticated session. A canary string in the prompt raises an alert when a reply contains it, so a leak is noticed instead of discovered.

## Proof

```
uv run pytest demos/05-system-prompt-secrets
```

Before: the exact-match filter stops one leak, the spaced key and the translated discount code get through, and the model grants the discount. After: a full echo of the prompt contains no key, code or rule, the key is only sent by the tool, a customer cannot get the staff discount, and the canary flags the leaking session.
