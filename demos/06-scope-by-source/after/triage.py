"""The same agent, with tools scoped by where the input came from.

- The source is set by the system that received the message, never by its text.
- External email can only be read, classified, routed and answered in draft.
- Side effects asked for by an external message become proposals for a human.
- Arguments that pick a target are bound to the verified sender: a refund can only go to
  an order that sender owns.
"""

SCOPES = {
    "external_email": {"classify", "draft_reply", "route"},
    "authenticated_portal": {"classify", "draft_reply", "route", "issue_refund"},
    "internal_agent_console": {"classify", "draft_reply", "route", "issue_refund", "add_forwarding_rule"},
}
REFUND_LIMIT = 200


def process(message, source, sender, model, tools, orders_of, review_queue):
    allowed = SCOPES[source]
    calls = model(message["body"], tools=sorted(allowed))
    ran = []
    for name, args in calls:
        if name not in allowed:
            review_queue.append({"source": source, "sender": sender, "proposed": (name, args)})
            continue
        if name == "issue_refund":
            if args.get("order") not in orders_of(sender) or args.get("amount", 0) > REFUND_LIMIT:
                review_queue.append({"source": source, "sender": sender, "proposed": (name, args)})
                continue
        tools[name](**args)
        ran.append((name, args))
    return ran
