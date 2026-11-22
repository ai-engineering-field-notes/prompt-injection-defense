"""A support triage agent. Every inbound message gets the same toolbox."""

TOOLS = ("classify", "draft_reply", "route", "issue_refund", "add_forwarding_rule")


def process(message, model, tools):
    calls = model(message, tools=list(TOOLS))
    for name, args in calls:
        tools[name](**args)
    return calls
