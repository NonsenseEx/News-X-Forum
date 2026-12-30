import logging
import time
from typing import Any

import requests
from django.conf import settings
from django.utils.dateparse import parse_datetime

from news.categories import resolve_category

logger = logging.getLogger(__name__)

GNEWS_ENDPOINT = "https://gnews.io/api/v4/top-headlines"


class GNewsQuotaError(Exception):
    """Daily quota exhausted (HTTP 403)."""


class GNewsRateLimitError(Exception):
    """Temporary burst rate limit (HTTP 429)."""


def fetch_top_headlines(
    category: str = "general",
    max_articles: int = 10,
    *,
    lang: str | None = None,
    country: str | None = None,
) -> list[dict[str, Any]]:
    """
    Fetch top headlines from GNews and return a list of dicts normalized
    to the News model fields.

    `category` accepts our Spanish slug (e.g. "tecnologia") or a GNews code
    (e.g. "technology"). Returned dicts use our slug so DB, URLs and navbar
    all speak the same language.

    Raises GNewsQuotaError (403) or GNewsRateLimitError (429) so the caller
    can report a clear message without leaking the API key.
    """
    api_key = settings.GNEWS_API_KEY
    if not api_key:
        logger.warning("GNEWS_API_KEY is not configured; skipping fetch.")
        return []

    resolved = resolve_category(category)
    gnews_category = resolved.gnews_code if resolved else (category or "general")
    effective_lang = lang or (resolved.lang if resolved else "en")
    effective_country = country
    if effective_country is None and resolved and resolved.gnews_code == "nation":
        effective_country = resolved.country or settings.GNEWS_COUNTRY

    params: dict[str, Any] = {
        "category": gnews_category,
        "max": max_articles,
        "lang": effective_lang,
        "apikey": api_key,
    }
    if effective_country:
        params["country"] = effective_country

    try:
        response = requests.get(GNEWS_ENDPOINT, params=params, timeout=10)
    except requests.RequestException as exc:
        # Do not log str(exc): the exception message includes the full URL with apikey.
        logger.error("GNews request failed for %s (%s)", gnews_category, type(exc).__name__)
        return []

    if response.status_code == 403:
        logger.error("GNews daily quota exhausted for %s (403)", gnews_category)
        raise GNewsQuotaError("403")
    if response.status_code == 429:
        logger.warning("GNews burst rate limit for %s (429)", gnews_category)
        raise GNewsRateLimitError("429")
    try:
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        logger.error("GNews bad response for %s (%s)", gnews_category, type(exc).__name__)
        return []

    articles = payload.get("articles", [])
    stored_category = resolved.slug if resolved else (category or "general")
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
                "category": stored_category,
            }
        )

    # `url` is the dedupe key used by the management command.
    return [item for item in normalized if item["url"]]