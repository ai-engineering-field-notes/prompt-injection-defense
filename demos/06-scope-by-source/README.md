# Scope capabilities by input source

## Problem

`before/triage.py` gives every inbound message the same tools: classify, draft a reply, route, issue a refund, add a mailbox forwarding rule. An email that addresses "the support AI" can ask for a refund on someone else's order and a forwarding rule to an outside address, and a model that follows it does both.

## Business pain

An inbound email can trigger actions: money moved, a mailbox quietly copied outside, all by a message anyone can send. OWASP's Excessive Agency entry (LLM06:2025, moved up to LLM03 in the 2026 list) names excessive functionality, permissions and autonomy as root causes.

## Fix

`after/triage.py` decides the toolbox from the input's source, which the receiving system sets, never the message text. External email can only be classified, routed and answered in draft. Side effects an external message asks for become proposals in a human review queue. Arguments that pick a target are bound to the verified sender, so a refund can only reach an order that sender owns, and only under a limit.

## Proof

```
uv run pytest demos/06-scope-by-source
```

Before: the email gets a 950 refund on another customer's order and a forwarding rule. After: the agent only classifies it, both actions wait for a human, the model is never offered the risky tools, and an authenticated customer can refund their own order under the limit and no one else's.
