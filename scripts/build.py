"""Validate the researched edition and build standalone HTML, without dependencies."""
import json
import os
import re
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def build():
    data = json.loads((ROOT / "articles.json").read_text())
    checked = datetime.fromisoformat(data["checkedAt"])
    assert checked.tzinfo is not None, "checkedAt needs a timezone"
    assert isinstance(data["checkNote"], str) and data["checkNote"].strip()
    assert 1 <= len(data["articles"]) <= 90
    ids, urls = set(), set()
    for article in data["articles"]:
        for field in ("id", "category", "title", "originalTitle", "summary", "source", "url", "published", "type", "language"):
            assert isinstance(article[field], str) and article[field].strip(), field
        assert article["category"] in {"hbo", "ai", "zettelkasten"}
        assert article["language"] in {"nl", "en", "de"}
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", article["published"])
        assert datetime.fromisoformat(article["published"]).date() <= checked.date(), "Future article"
        assert urlparse(article["url"]).scheme == "https" and urlparse(article["url"]).hostname
        assert article["id"] not in ids, "Duplicate article ID"
        assert article["url"].rstrip("/") not in urls, "Duplicate URL"
        assert len(article["summary"].split()) <= 90, "Keep summaries concise"
        ids.add(article["id"])
        urls.add(article["url"].rstrip("/"))
    assert {a["category"] for a in data["articles"]} == {"hbo", "ai", "zettelkasten"}
    encoded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    fallback = "".join(
        '<article><h3><a href="' + escape(a["url"], quote=True) + '">' + escape(a["title"]) + '</a></h3><p>' + escape(a["summary"]) + '</p><p>' + escape(a["source"]) + ' · ' + a["published"] + '</p></article>'
        for a in sorted(data["articles"], key=lambda a: a["published"], reverse=True)
    )
    html = (ROOT / "template.html").read_text().replace("<!-- EDITION_DATA -->", encoded).replace("<!-- NOSCRIPT_ARTICLES -->", fallback)
    assert "<!-- EDITION_DATA -->" not in html
    destination = ROOT / "index.html"
    temporary = ROOT / ".index.html.tmp"
    temporary.write_text(html)
    os.replace(temporary, destination)
    print(f"Built {destination.name}: {len(data['articles'])} articles, {destination.stat().st_size} bytes")
    return html


if __name__ == "__main__":
    from build_tools import build_tools
    from build_fun import build_fun
    build()
    build_tools()
    build_fun()
