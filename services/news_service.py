from __future__ import annotations

from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
import logging
import re
from typing import Any
import xml.etree.ElementTree as ET
import requests

LOGGER = logging.getLogger(__name__)


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()


def fetch_top_stories(feed_url: str, count: int = 2) -> tuple[list[dict[str, str]], str | None]:
    """Read recent RSS/Atom entries and retain publisher descriptions and links."""
    try:
        response = requests.get(feed_url, timeout=20, headers={"User-Agent": "DailyWeatherNews/1.0"})
        response.raise_for_status()
        root = ET.fromstring(response.content)
        entries = root.findall(".//item")
        atom_ns = "{http://www.w3.org/2005/Atom}"
        if not entries:
            entries = root.findall(f".//{atom_ns}entry")
        feed_title = root.findtext("./channel/title") or root.findtext(f"{atom_ns}title") or "News publisher"
        recent_cutoff = datetime.now().astimezone() - timedelta(days=7)
        stories: list[dict[str, str]] = []
        seen: set[str] = set()
        for entry in entries:
            title = _clean(entry.findtext("title") or entry.findtext(f"{atom_ns}title") or "")
            link_node = entry.find("link")
            if link_node is None:
                link_node = entry.find(f"{atom_ns}link")
            link = (link_node.get("href", "") if link_node is not None and link_node.get("href") else
                    link_node.text.strip() if link_node is not None and link_node.text else "")
            if not title or not link or link in seen:
                continue
            seen.add(link)
            raw_date = (entry.findtext("pubDate") or entry.findtext("published") or
                        entry.findtext("{http://purl.org/dc/elements/1.1/}date") or
                        entry.findtext(f"{atom_ns}updated") or "")
            try:
                published = parsedate_to_datetime(raw_date)
                if published.tzinfo is None:
                    published = published.astimezone()
                if published < recent_cutoff:
                    continue
                date_text = published.strftime("%Y-%m-%d %H:%M %Z")
            except (TypeError, ValueError, OverflowError):
                continue
            description = (entry.findtext("description") or entry.findtext("summary") or
                           entry.findtext(f"{atom_ns}summary") or "")
            source = entry.findtext("source") or feed_title
            stories.append({"title": title, "summary": _clean(description) or "Publisher did not provide a summary.",
                            "source": _clean(source), "published": date_text, "url": link})
            if len(stories) == count:
                break
        if len(stories) < count:
            return stories, f"Only {len(stories)} recent reliable stories were available."
        return stories, None
    except (requests.RequestException, ET.ParseError, ValueError, TypeError) as exc:
        LOGGER.warning("News feed unavailable: %s", exc)
        return [], f"News unavailable: {exc}"
