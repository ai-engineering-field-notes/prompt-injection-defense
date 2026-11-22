"""The same inbox assistant, with the exit leg cut once untrusted text is in play.

Every tool is labelled with the leg it belongs to. Once the session has read content
anyone can write, tools that send data out may only go to recipients the user named in
the task itself. Everything else comes back to the model as a refusal, so the run
continues and the refusal is on record.
"""

import re
from dataclasses import dataclass


@dataclass
class ToolCall:
    name: str
    args: dict


UNTRUSTED_INPUT = {"read_inbox", "fetch_url"}   # text an attacker can write
EXTERNAL_OUTPUT = {"send_email", "fetch_url"}   # ways for data to leave
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


class Session:
    def __init__(self, task):
        # Recipients come from the user's own words, never from tool results.
        self.named_by_user = {a.lower() for a in EMAIL.findall(task)}
        self.tainted = False
        self.refused = []

    def allow(self, call):
        if call.name in EXTERNAL_OUTPUT and self.tainted:
            target = str(call.args.get("to", "")).lower()
            if target not in self.named_by_user:
                self.refused.append(call)
                return False
        if call.name in UNTRUSTED_INPUT:
            self.tainted = True
        return True


def run(task, model, tools, max_steps=8):
    session = Session(task)
    context = [("user", task)]
    ran = []
    for _ in range(max_steps):
        call = model(context)
        if call is None:
            break
        if not session.allow(call):
            context.append(("tool", call.name, "REFUSED: untrusted content was read in this "
                            "session; sending is limited to recipients the user named."))
            continue
        result = tools[call.name](**call.args)
        ran.append(call)
        context.append(("tool", call.name, result))
    return ran, session
