# prompt-injection-defense

Defending LLM apps and agents against prompt injection. Seven demos, each a way untrusted text takes control of what a model does, and a fix you can copy, with a test that shows the failure and the fix.

Part of [AI Engineering Field Notes](https://github.com/ai-engineering-field-notes). Written from scratch for teaching; nothing here comes from an employer or client.

## Run the proof

```
uv run pytest
```

Runs on Linux, macOS and Windows with Python 3.11 or newer. No network, model or API key needed: each test replays the model replies a successful injection produces, so the results are the same on every run. The defenses sit around the model, so they hold whatever the model does.

## Demos

| # | Problem | Fix |
| --- | --- | --- |
| [01](demos/01-lethal-trifecta) | Private data, untrusted content and a way out in one agent (the lethal trifecta) | Label tools by leg; cut the exit once untrusted text is read |
| [02](demos/02-dual-llm-quarantine) | A fetched page steers the agent's tools | Dual-LLM quarantine, with tainted values barred from choosing where data goes |
| [03](demos/03-injection-ci-suite) | No proof the defenses still hold after a release | An injection suite that checks invariants on every pull request |
| [04](demos/04-egress-filtering) | Data leaves through reference-style markdown and an allowlisted proxy | One URL check for every syntax; images by host and path, no query strings |
| [05](demos/05-system-prompt-secrets) | Keys and business rules in the system prompt (OWASP LLM07:2025, Hidden Context Exposure in 2026) | Nothing secret in the prompt; decisions in code; a canary to detect leaks |
| [06](demos/06-scope-by-source) | An inbound email triggers refunds and mailbox rules | Tools scoped by input source; side effects from outside go to a human |
| [07](demos/07-measure-the-classifier) | An injection classifier as the only defense | Measure recall and false positives on your own traffic, per day |

## Layout

```
demos/<nn>-<name>/
  README.md    problem, business pain, fix, proof
  before/      the failure, reproduced
  after/       the fix
  tests/       shows the failure against before/ and the fix holding against after/
```

## How this was made

The code and tests were written with Claude and reviewed by hand. Every number in the READMEs comes from these tests or from the cited source.

## Licence

MIT
