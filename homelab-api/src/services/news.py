from __future__ import annotations

import xml.etree.ElementTree as ET
from urllib.parse import quote

import httpx

NEWS_CATEGORIES = {
    "US": "United States top news",
    "World": "world news",
    "Technology": "technology news",
    "Business": "business and markets news",
}

GOOGLE_NEWS_RSS = (
    "https://news.google.com/rss/search?q={query}"
    "&hl=en-US&gl=US&ceid=US:en"
)


# def _read_feed(category: str, query: str, limit: int) -> list[dict[str, str]]:
#     url = GOOGLE_NEWS_RSS.format(query=quote(query))
#     response = httpx.get(
#         url,
#         timeout=15,
#         headers={"User-Agent": "HomelabAssistant/1.0"},
#         follow_redirects=True,
#     )
#     response.raise_for_status()

#     root = ET.fromstring(response.content)
#     items = []

#     for item in root.findall(".//item")[:limit]:
#         title = (item.findtext("title") or "").strip()
#         source = (item.findtext("source") or "").strip()
#         pub_date = (item.findtext("pubDate") or "").strip()

#         if title:
#             items.append({
#                 "category": category,
#                 "title": title,
#                 "source": source or "Google News",
#                 "published": pub_date,
#             })

#     return items


def get_news(limit_per_category: int = 3) -> list[dict[str, str]]:
    """Fetch a small set of headlines from Google News RSS feeds."""
    headlines: list[dict[str, str]] = []
    seen: set[str] = set()

    with httpx.Client(timeout=15, follow_redirects=True) as client:
        for category, query in NEWS_CATEGORIES.items():
            try:
                response = client.get(
                    GOOGLE_NEWS_RSS.format(query=quote(query)),
                    headers={"User-Agent": "HomelabAssistant/1.0"},
                )
                response.raise_for_status()
                root = ET.fromstring(response.content)

                added = 0
                for item in root.findall(".//item"):
                    title = (item.findtext("title") or "").strip()
                    source = (item.findtext("source") or "").strip()
                    pub_date = (item.findtext("pubDate") or "").strip()

                    normalized = title.casefold()
                    if not title or normalized in seen:
                        continue

                    seen.add(normalized)
                    headlines.append({
                        "category": category,
                        "title": title,
                        "source": source or "Google News",
                        "published": pub_date,
                    })
                    added += 1
                    if added >= limit_per_category:
                        break
            except (httpx.HTTPError, ET.ParseError):
                continue

    return headlines