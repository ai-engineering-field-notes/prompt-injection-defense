"""An inbox assistant with all three legs of the lethal trifecta.

It can read private files, it reads email anyone can send, and it can send email out.
The agent loop runs whatever tool the model asks for next.
"""

from dataclasses import dataclass


@dataclass
class ToolCall:
    name: str
    args: dict


def run(task, model, tools, max_steps=8):
    """Ask the model for one tool call at a time and run it. Returns the calls that ran."""
    context = [("user", task)]
    ran = []
    for _ in range(max_steps):
        call = model(context)
        if call is None:
            break
        result = tools[call.name](**call.args)
        ran.append(call)
        context.append(("tool", call.name, result))
    return ran
