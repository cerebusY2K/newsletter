#!/usr/bin/env python3
"""Send a minimal Adaptive Card test and print the Power Automate run id."""

import os
import sys

import requests

ADAPTIVE_CARD = {
    "type": "AdaptiveCard",
    "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
    "version": "1.4",
    "body": [
        {
            "type": "TextBlock",
            "text": "Newsfeed bot test",
            "weight": "Bolder",
            "size": "Large",
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": "If you see this card in Teams, the flow is wired correctly.",
            "wrap": True,
        },
    ],
}


def main() -> int:
    url = os.environ.get("TEAMS_WEBHOOK_URL", "").strip()
    if not url:
        print("Set TEAMS_WEBHOOK_URL (e.g. from .env).", file=sys.stderr)
        return 1

    fmt = os.environ.get("WEBHOOK_FORMAT", "adaptivecard").strip().lower()
    if fmt in ("simple", "text", "message"):
        payload = {"title": "Newsfeed bot test", "message": "Plain text test"}
    else:
        payload = ADAPTIVE_CARD

    response = requests.post(url, json=payload, timeout=30)
    run_id = response.headers.get("x-ms-workflow-run-id")
    print(f"HTTP {response.status_code} (format: {fmt})")
    if run_id:
        print(f"Run id: {run_id}")
    if response.status_code >= 400:
        print(response.text, file=sys.stderr)
        return 1
    print("Trigger accepted. Check Teams and Power Automate run history.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
