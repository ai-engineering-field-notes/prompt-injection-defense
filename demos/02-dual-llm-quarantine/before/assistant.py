"""A research assistant that reads a web page and can act on what it finds.

One model sees the user's task, the page text and the tool list, and decides what to do.
Whatever the page says is in the same context as the instructions.
"""


def run(task, url, model, tools):
    page = tools["fetch"](url)
    actions = model(f"Task: {task}\n\nPage:\n{page}", tools=list(tools))
    done = []
    for name, args in actions:
        tools[name](**args)
        done.append((name, args))
    return done
