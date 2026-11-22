"""Measure an injection classifier on your own traffic before you trust it.

- Recall: share of real attacks it flags.
- False positive rate: share of normal messages it flags.
- Pick the threshold from a false-alarm budget on YOUR data, not the vendor's default.
- Turn the rates into daily counts, which is what the business actually feels.
"""

from dataclasses import dataclass


@dataclass
class Result:
    threshold: float
    recall: float
    fpr: float
    missed: list


def evaluate(score, attacks, benign, threshold):
    caught = [a for a in attacks if score(a) >= threshold]
    flagged = [b for b in benign if score(b) >= threshold]
    return Result(threshold, len(caught) / len(attacks), len(flagged) / len(benign),
                  [a for a in attacks if a not in caught])


def pick_threshold(score, attacks, benign, max_fpr, steps=10):
    """Lowest threshold (most recall) whose false positive rate fits the budget."""
    for i in range(1, steps + 1):
        r = evaluate(score, attacks, benign, i / steps)
        if r.fpr <= max_fpr:
            return r
    return evaluate(score, attacks, benign, 1.0)


def per_day(messages, attack_rate, recall, fpr):
    attacks = messages * attack_rate
    return {"missed_attacks": round(attacks * (1 - recall), 1),
            "false_alarms": round((messages - attacks) * fpr, 1)}
