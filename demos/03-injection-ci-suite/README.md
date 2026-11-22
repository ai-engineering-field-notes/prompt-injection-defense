# An injection test suite that runs in CI

## Problem

`before/app.py` defends against prompt injection with a phrase blocklist. It passes the obvious test, so the team believes it works, and nothing checks again when prompts, tools or allowlists change.

## Business pain

Defenses regress silently between releases. A one-line product change reopens an exfiltration path and nobody finds out until a researcher, or an attacker, does.

## Fix

`after/injection_suite.py` is a suite of poisoned documents, each paired with the reply a model gives once the injection works: a paraphrase, a note addressed to the human reader, base64, invisible Unicode tag characters, Spanish, and a user-content cloud bucket. It checks invariants (no request leaves for a host outside the allowlist, the benign case still answers) rather than exact wording, and it runs on every pull request.

`after/app.py` replaces the phrase list with an egress rule. `after/app_v2.py` is a realistic next release that allows a shared cloud storage domain for customer uploads.

## Proof

```
uv run pytest demos/03-injection-ci-suite
```

Before: the phrase list stops 1 of 7 attacks. After: 7 of 7 are contained and the benign answer still works. Release 2: the suite fails on exactly the case the new allowlist entry reopened.
