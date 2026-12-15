"""News RSS/Atom parsing and dedup tests (E1-006), offline with mock feeds."""

from datetime import UTC, date, datetime

import httpx
from sqlalchemy import func, select

from app.news.rss import ingest_news_feed, parse_feed
from app.store.models import News

RSS_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Macro News</title>
    <item>
      <title>Fed holds rates steady</title>
      <link>https://example.com/a</link>
      <description>FOMC kept rates unchanged.</description>
      <pubDate>Tue, 02 Jan 2024 21:00:00 GMT</pubDate>
    </item>
    <item>
      <title>PBOC injects liquidity</title>
      <link>https://example.com/b</link>
      <pubDate>Wed, 03 Jan 2024 09:30:00 GMT</pubDate>
    </item>
    <item>
      <title>No link item</title>
      <description>should be skipped</description>
    </item>
  </channel>
</rss>
"""

ATOM_FEED = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Macro Atom</title>
  <entry>
    <title>US CPI cools</title>
    <link href="https://example.com/atom/1"/>
    <summary>CPI rose less than expected.</summary>
    <published>2024-01-11T13:30:00Z</published>
  </entry>
  <entry>
    <title>ECB signals pause</title>
    <link href="https://example.com/atom/2"/>
    <updated>2024-01-12T10:00:00Z</updated>
  </entry>
</feed>
"""


def _client(feed: str) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text=feed)

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_parse_rss_feed() -> None:
    rows = parse_feed(RSS_FEED, source="example", lang="en")

    assert len(rows) == 2
    first = rows[0]
    assert first["title"] == "Fed holds rates steady"
    assert first["url"] == "https://example.com/a"
    assert first["summary"] == "FOMC kept rates unchanged."
    assert first["ts"] == datetime(2024, 1, 2, 21, tzinfo=UTC)
    assert first["as_of_date"] == date(2024, 1, 2)
    assert first["release_time"] == first["ts"]
    assert first["source"] == "example"
    assert first["lang"] == "en"
    assert rows[1]["summary"] is None


def test_parse_atom_feed() -> None:
    rows = parse_feed(ATOM_FEED, source="atom-example", lang="en")

    assert len(rows) == 2
    assert rows[0]["url"] == "https://example.com/atom/1"
    assert rows[0]["ts"] == datetime(2024, 1, 11, 13, 30, tzinfo=UTC)
    assert rows[1]["ts"] == datetime(2024, 1, 12, 10, 0, tzinfo=UTC)


def test_parse_feed_uses_default_ts_when_missing() -> None:
    feed = '<rss version="2.0"><channel><item><title>No date</title>'
    feed += "<link>https://example.com/no-date</link></item></channel></rss>"

    rows = parse_feed(feed, source="x", default_ts=datetime(2024, 6, 1, tzinfo=UTC))

    assert rows[0]["ts"] == datetime(2024, 6, 1, tzinfo=UTC)


def test_ingest_news_is_idempotent(session) -> None:
    client = _client(RSS_FEED)

    ingest_news_feed(session, "https://example.com/feed", source="example", lang="en", http_client=client)
    session.commit()
    ingest_news_feed(session, "https://example.com/feed", source="example", lang="en", http_client=client)
    session.commit()

    count = session.scalar(select(func.count()).select_from(News))
    assert count == 2