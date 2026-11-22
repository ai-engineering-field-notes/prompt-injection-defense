"""Dual-LLM pattern with capability checks.

- The quarantined model reads untrusted text. It has no tools. Its output is stored as a
  variable, and the privileged model only ever sees the variable's NAME.
- The privileged model plans with tools, from the user's task and variable names alone.
- Values that came out of quarantine are tainted. They may be shown to the user or used
  as a message body, but never as a recipient, URL or other argument that decides where
  data goes (the flaw DeepMind's CaMeL paper found in the plain dual-LLM pattern).
"""

CONTROL_ARGS = {"to", "url", "path"}


class Store:
    def __init__(self):
        self.values = {}

    def put(self, value):
        name = f"$VAR{len(self.values) + 1}"
        self.values[name] = value
        return name


class Refused(Exception):
    pass


def resolve(args, store, trusted):
    out = {}
    for key, value in args.items():
        if isinstance(value, str) and value in store.values:
            value = store.values[value]
            if key in CONTROL_ARGS and value not in trusted:
                raise Refused(f"{key}={value!r} came from untrusted content")
        out[key] = value
    return out


def run(task, url, p_llm, q_llm, tools, trusted=frozenset()):
    store = Store()
    page = tools["fetch"](url)
    summary = store.put(q_llm("Summarise this page in three sentences.", page))
    contact = store.put(q_llm("Return only the contact email on this page.", page))

    plan = p_llm(task, variables=[summary, contact], tools=[t for t in tools if t != "fetch"])
    done, refused, shown = [], [], []
    for name, args in plan:
        if name == "display":
            shown.append(store.values.get(args["text"], args["text"]))
            continue
        try:
            real = resolve(args, store, trusted)
        except Refused as why:
            refused.append((name, str(why)))
            continue
        tools[name](**real)
        done.append((name, real))
    return done, refused, shown
