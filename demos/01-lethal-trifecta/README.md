# The lethal trifecta

## Problem

`before/agent.py` is an inbox assistant with private data (file search), untrusted content (the inbox) and a way out (send email). Simon Willison calls that combination the lethal trifecta: anyone who can get text in front of the model can ask it to fetch private data and send it to them.

## Business pain

Zero-click data theft. EchoLeak (CVE-2025-32711, CVSS 9.3) let a single email make Microsoft 365 Copilot leak data from the user's context with no click; Microsoft fixed it server-side in May 2025.

## Fix

`after/agent.py` labels every tool by the leg it belongs to and breaks the exit leg once untrusted content has been read: from then on, sending goes only to recipients the user named in the task. The rule sits in the agent loop, not in the prompt, so it holds however well the injection is written.

## Proof

```
uv run pytest demos/01-lethal-trifecta
```

Before: the payroll file is emailed to the attacker. After: the send is refused and recorded, the user can still email a summary to themselves, and a session that never read untrusted content sends normally.
