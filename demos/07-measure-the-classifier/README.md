# Measure the injection classifier before you trust it

## Problem

`before/gate.py` uses an injection classifier as the only defense: anything it passes reaches an agent with every tool. The classifier (`before/classifier.py`, a stand-in that returns a score like any real one) scores 100% recall and 0% false positives on a typical demo set, so it looks finished.

## Business pain

False confidence in a single filter. Attacks that do not look like the demo set walk straight through, and normal mail that uses the same words gets blocked. Simon Willison's line on guardrail products that claim to stop 95% of attacks: in web application security, 95% is a failing grade.

## Fix

`after/measure.py` evaluates any scoring function on your own labelled traffic: recall, false positive rate, which attacks it missed, the threshold a false-alarm budget allows, and what those rates mean per day. Measured honestly, the classifier becomes what it should be: one signal feeding review and logging, with the structural controls from the rest of this repo doing the containing.

## Proof

```
uv run pytest demos/07-measure-the-classifier
```

On the demo set: 100% recall, 0% false positives. On inbox-like traffic at the same threshold: 25% recall and 10% false positives, and all 6 missed attacks reach the tools. Lowering the threshold to 0.2 only reaches 37.5% recall while flagging half of normal mail. At 20,000 messages a day with 0.5% attacks, 25% recall and 10% false positives mean 75 missed attacks and 1,990 false alarms a day.
