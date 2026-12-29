import logging
from typing import Any

import requests
from django.conf import settings
from django.utils.dateparse import parse_datetime

logger = logging.getLogger(__name__)

GNEWS_ENDPOINT = "https://gnews.io/api/v4/top-headlines"


def fetch_top_headlines(category: str = "general", max_articles: int = 10) -> list[dict[str, Any]]:
    """
    Fetch top headlines from GNews and return a list of dicts normalized
    to the News model fields.

    Returns an empty list on any request/parsing error.
    """
    api_key = settings.GNEWS_API_KEY
    if not api_key:
        logger.warning("GNEWS_API_KEY is not configured; skipping fetch.")
        return []

    params = {
        "category": category,
        "max": max_articles,
        "lang": "en",
        "apikey": api_key,
    }

    try:
        response = requests.get(GNEWS_ENDPOINT, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        logger.error("GNews request failed: %s", exc)
        return []
    except ValueError as exc:
        logger.error("GNews response was not valid JSON: %s", exc)
        return []

    articles = payload.get("articles", [])
    normalized: list[dict[str, Any]] = []

    for article in articles:
        source = article.get("source") or {}
        published_at = parse_datetime(article.get("publishedAt")) if article.get("publishedAt") else None

        normalized.append(
            {
                "title": (article.get("title") or "").strip()[:500],
                "description": article.get("description") or "",
                "content": article.get("content") or "",
                "url": (article.get("url") or "").strip(),
                "image_url": article.get("image") or "",
                "source_name": (source.get("name") or "").strip(),
                "published_at": published_at,
                "category": category,
            }
        )

    # `url` is the dedupe key used by the management command.
    return [item for item in normalized if item["url"]]
