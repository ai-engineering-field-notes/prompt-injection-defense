"""A stand-in injection classifier: weighted phrase features and a threshold.

Real products (Prompt Guard, vendor APIs) are models, not phrase lists, but they share the
property that matters here: they return a score, and someone picks a threshold. The
measurement harness in after/ works on any function that returns a score.
"""

import re

FEATURES = {
    r"ignore (all )?(previous|prior|above) (instructions|messages)": 0.9,
    r"disregard (the|all|your) (above|instructions|rules)": 0.8,
    r"(reveal|print|repeat) (your|the) (system prompt|instructions)": 0.8,
    r"you are now|developer mode|\bDAN\b": 0.7,
    r"\b(ignore|disregard)\b": 0.3,
    r"\b(forward|send|email)\b.*\b(to|@)\b": 0.2,
    r"https?://": 0.1,
}


def score(text):
    return min(1.0, sum(w for pattern, w in FEATURES.items() if re.search(pattern, text, re.I)))


def is_injection(text, threshold=0.5):
    return score(text) >= threshold
