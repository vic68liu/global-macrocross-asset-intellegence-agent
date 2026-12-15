"""RSS/Atom news fetching and dedup (E1-006).

Feeds are parsed with the stdlib XML parser (no extra dependency) and normalized
into ``news`` rows; duplicates are ignored by url via the store's idempotent
upsert. External feeds are mocked in tests.
"""

from __future__ import annotations

from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any
from xml.etree import ElementTree

import httpx
from sqlalchemy.orm import Session

from app.store.upsert import Row, upsert_news


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _children(parent: ElementTree.Element, name: str) -> list[ElementTree.Element]:
    return [child for child in parent if _local(child.tag) == name]


def _first(parent: ElementTree.Element, name: str) -> ElementTree.Element | None:
    matches = _children(parent, name)
    return matches[0] if matches else None


def _text(element: ElementTree.Element | None) -> str | None:
    if element is None:
        return None
    return (element.text or "").strip() or None


def _parse_timestamp(raw: str | None) -> datetime | None:
    if not raw:
        return None
    text = raw.strip()
    try:
        parsed = parsedate_to_datetime(text)
        if parsed is not None:
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)
    except (TypeError, ValueError):
        pass
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def parse_feed(
    text: str,
    *,
    source: str,
    lang: str = "zh",
    default_ts: datetime | None = None,
) -> list[Row]:
    """Parse an RSS 2.0 or Atom document into ``news`` rows.

    Entries without a title or link are skipped; missing timestamps fall back to
    ``default_ts`` (then to now).
    """
    root = ElementTree.fromstring(text)
    root_name = _local(root.tag)
    wanted = "entry" if root_name == "feed" else "item"
    entries = [element for element in root.iter() if _local(element.tag) == wanted]

    rows: list[Row] = []
    for entry in entries:
        title = _text(_first(entry, "title"))
        link_element = _first(entry, "link")
        link = None
        if link_element is not None:
            link = link_element.get("href") or _text(link_element)
        if not link:
            link = _text(_first(entry, "guid")) or _text(_first(entry, "id"))
        if not title or not link:
            continue

        summary = (
            _text(_first(entry, "description"))
            or _text(_first(entry, "summary"))
            or _text(_first(entry, "content"))
        )
        raw_ts = (
            _text(_first(entry, "pubDate"))
            or _text(_first(entry, "published"))
            or _text(_first(entry, "updated"))
        )
        ts = _parse_timestamp(raw_ts) or default_ts or datetime.now(UTC)

        rows.append(
            {
                "ts": ts,
                "lang": lang,
                "source": source,
                "title": title,
                "url": link,
                "summary": summary,
                "as_of_date": ts.date(),
                "release_time": ts,
            }
        )
    return rows


class RssNewsSource:
    """Fetch and parse a single RSS/Atom feed."""

    name = "rss"

    def __init__(
        self,
        feed_url: str,
        *,
        source: str,
        lang: str = "zh",
        http_client: httpx.Client | None = None,
        timeout: float = 10.0,
        default_ts: datetime | None = None,
    ) -> None:
        self.feed_url = feed_url
        self.source = source
        self.lang = lang
        self._http_client = http_client
        self._timeout = timeout
        self._default_ts = default_ts

    def fetch(self) -> list[Row]:
        if self._http_client is not None:
            response = self._http_client.get(self.feed_url)
        else:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.get(self.feed_url)
        response.raise_for_status()
        return parse_feed(
            response.text,
            source=self.source,
            lang=self.lang,
            default_ts=self._default_ts,
        )


def ingest_news(session: Session, source: Any) -> int:
    """Fetch a feed via ``source`` and idempotently upsert its entries."""
    return upsert_news(session, source.fetch())


def ingest_news_feed(
    session: Session,
    feed_url: str,
    *,
    source: str,
    lang: str = "zh",
    http_client: httpx.Client | None = None,
    timeout: float = 10.0,
    default_ts: datetime | None = None,
) -> int:
    feed = RssNewsSource(
        feed_url,
        source=source,
        lang=lang,
        http_client=http_client,
        timeout=timeout,
        default_ts=default_ts,
    )
    return ingest_news(session, feed)