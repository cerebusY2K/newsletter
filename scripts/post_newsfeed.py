#!/usr/bin/env python3
"""Fetch recent mobile-dev articles and post a digest to Microsoft Teams."""

from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import feedparser
import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "feeds.yaml"


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def parse_entry_date(entry: feedparser.FeedParserDict) -> datetime | None:
    for key in ("published_parsed", "updated_parsed"):
        parsed = entry.get(key)
        if parsed:
            return datetime(*parsed[:6], tzinfo=timezone.utc)
    for key in ("published", "updated"):
        raw = entry.get(key)
        if raw:
            try:
                dt = parsedate_to_datetime(raw)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except (TypeError, ValueError):
                pass
    return None


def fetch_articles(config: dict) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=config["max_age_days"])
    seen_links: set[str] = set()
    articles: list[dict] = []

    for feed in config["feeds"]:
        parsed = feedparser.parse(feed["url"])
        if parsed.bozo and not parsed.entries:
            print(f"Warning: could not parse {feed['name']} ({feed['url']})", file=sys.stderr)
            continue

        for entry in parsed.entries:
            link = entry.get("link", "").strip()
            if not link or link in seen_links:
                continue

            published = parse_entry_date(entry)
            if published and published < cutoff:
                continue

            seen_links.add(link)
            articles.append(
                {
                    "title": (entry.get("title") or "Untitled").strip(),
                    "link": link,
                    "source": feed["name"],
                    "published": published,
                }
            )

    articles.sort(key=lambda a: a["published"] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    return articles[: config["max_articles"]]


def format_digest_body(articles: list[dict]) -> str:
    if not articles:
        return (
            "No new articles matched your filters today. "
            "Try widening `max_age_days` or adding feeds in `feeds.yaml`."
        )

    lines = []
    for i, article in enumerate(articles, start=1):
        pub = ""
        if article["published"]:
            pub = f" ({article['published'].strftime('%b %d')})"
        lines.append(f"{i}. {article['title']}{pub}\n   {article['link']}\n   — {article['source']}")
    return "\n\n".join(lines)


def build_adaptive_card(articles: list[dict], run_date: str) -> dict:
    """Valid Adaptive Card for Teams 'Post adaptive card' flows."""
    title = f"Mobile Dev Daily — {run_date}"
    body: list[dict] = [
        {
            "type": "TextBlock",
            "text": title,
            "weight": "Bolder",
            "size": "Large",
            "wrap": True,
        }
    ]

    if not articles:
        body.append(
            {
                "type": "TextBlock",
                "text": "No new articles matched your filters today.",
                "wrap": True,
                "isSubtle": True,
            }
        )
    else:
        for index, article in enumerate(articles, start=1):
            pub = ""
            if article["published"]:
                pub = f" · {article['published'].strftime('%b %d')}"
            body.append(
                {
                    "type": "TextBlock",
                    "text": (
                        f"**{index}.** [{article['title']}]({article['link']})\n\n"
                        f"{article['source']}{pub}"
                    ),
                    "wrap": True,
                    "separator": index > 1,
                }
            )

    return {
        "type": "AdaptiveCard",
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "version": "1.4",
        "body": body,
    }


def build_payload(articles: list[dict], run_date: str) -> dict:
    title = f"📱 Mobile Dev Daily — {run_date}"
    message = format_digest_body(articles)
    webhook_format = os.environ.get("WEBHOOK_FORMAT", "adaptivecard").strip().lower()

    if webhook_format == "messagecard":
        return {
            "@type": "MessageCard",
            "@context": "https://schema.org/extensions",
            "themeColor": "6264A7",
            "summary": title,
            "title": title,
            "text": message.replace("\n", "  \n"),
        }

    if webhook_format in ("simple", "text", "message"):
        title_key = os.environ.get("TEAMS_TITLE_FIELD", "title")
        message_key = os.environ.get("TEAMS_MESSAGE_FIELD", "message")
        return {title_key: title, message_key: message}

    card = build_adaptive_card(articles, run_date)
    card_field = os.environ.get("TEAMS_CARD_FIELD", "").strip()
    if card_field:
        return {card_field: card}
    return card


def post_to_teams(webhook_url: str, payload: dict) -> str | None:
    response = requests.post(webhook_url, json=payload, timeout=30)
    if response.status_code >= 400:
        raise RuntimeError(f"Teams webhook failed ({response.status_code}): {response.text}")
    return response.headers.get("x-ms-workflow-run-id")


def main() -> int:
    webhook_url = os.environ.get("TEAMS_WEBHOOK_URL", "").strip()
    if not webhook_url:
        print("TEAMS_WEBHOOK_URL is not set.", file=sys.stderr)
        return 1

    config = load_config()
    articles = fetch_articles(config)
    run_date = datetime.now().strftime("%A, %b %d, %Y")
    payload = build_payload(articles, run_date)

    run_id = post_to_teams(webhook_url, payload)
    print(f"Triggered Power Automate with {len(articles)} article(s).")
    if run_id:
        print(f"Run id: {run_id}")
        print("If nothing appears in Teams, open make.powerautomate.com → this flow → Run history.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
