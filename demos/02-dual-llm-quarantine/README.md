# Quarantine untrusted content: the dual-LLM pattern

## Problem

`before/assistant.py` gives one model the user's task, a fetched web page and the tools. A comment hidden in the page is just more text in the same context, so the page can steer the tools.

## Business pain

Any page, document or search result your agent reads can act through it. The attacker never talks to your product; they publish a page and wait.

## Fix

`after/assistant.py` splits the work. A quarantined model reads the page and has no tools; its output is stored as `$VAR1`, `$VAR2`. A privileged model plans with tools from the task and the variable names only, so it never reads attacker text. Simon Willison proposed this split in 2023.

DeepMind's CaMeL paper (2025) points out the gap: the quarantined model can still be steered into returning the wrong value, such as the attacker's address as "the contact". So values from quarantine are tainted: they can be displayed or used as a message body, but not as a recipient or URL unless the value is already trusted.

## Proof

```
uv run pytest demos/02-dual-llm-quarantine
```

Before: the page makes the assistant email the user's notes out. After: the privileged model sees only `$VAR1` and `$VAR2`, the injected text is displayed as data, a recipient taken from the page is refused, and trusted recipients still work.
