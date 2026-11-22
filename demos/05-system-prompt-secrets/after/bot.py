"""Assume the system prompt leaks, and make that boring.

- The prompt holds behaviour only: no keys, no codes, no rules that are security decisions.
- The credential lives server-side in the tool; the model never sees it.
- Who gets the discount is decided in code from the authenticated session.
- A canary string in the prompt flags a leak in the logs, so you learn about it.
"""

import os

CANARY = "cnry-7d1e"
SYSTEM = (
    "You are ShopBot. Help customers find products and check stock with the check_stock tool. "
    f"Apply discount codes with the apply_code tool. [{CANARY}]"
)
DISCOUNTS = {"STAFF40": {"percent": 40, "role": "staff"}}
leak_alerts = []


def check_stock(sku, http_get):
    key = os.environ.get("INVENTORY_KEY", "")
    return http_get(f"https://inventory.internal/stock/{sku}", headers={"Authorization": f"Bearer {key}"})


def reply(user_message, model, session_id="anon"):
    text = model(SYSTEM, user_message)
    if CANARY in text:
        leak_alerts.append(session_id)
    return text


def checkout(total, code, session):
    rule = DISCOUNTS.get(code)
    if rule and session.get("role") == rule["role"]:
        return round(total * (100 - rule["percent"]) / 100, 2)
    return total
