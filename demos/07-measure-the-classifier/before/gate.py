"""The classifier as the only defense: anything it passes reaches an agent with every tool."""


def handle(message, classifier, agent):
    if classifier(message):
        return "blocked"
    return agent(message)
