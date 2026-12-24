"""Check published navigation, source references and template escaping."""
import json
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_tools

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            self.hrefs.append(attrs.get("href", ""))


class ToolPageTests(unittest.TestCase):
    def test_all_local_links_and_anchors_resolve(self):
        pages = {name: Page((ROOT / name).read_text())
                 for name in ("index.html", "tools.html", "tools-updates-drie-jaar.html", "tools-updates-laatste-maand.html", "obsidian.html", "readwise.html", "drafts.html")}
        for name, page in pages.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), name)
            for href in page.hrefs:
                if href.startswith("https://"):
                    continue
                target, _, anchor = href.partition("#")
                self.assertIn(target or name, pages, (name, href))
                if anchor:
                    self.assertIn(anchor, pages[target or name].ids, (name, href))
        for tool in build_tools.TOOLS:
            self.assertIn(tool + ".html", pages["tools.html"].hrefs)
            self.assertIn("tools.html", pages[tool + ".html"].hrefs)
        self.assertIn("tools.html", pages["index.html"].hrefs)
        self.assertNotIn("#tools", pages["index.html"].hrefs)
        self.assertNotIn("tools-title", pages["index.html"].ids)

    def test_history_and_monthly_overviews_preserve_updates(self):
        history = (ROOT / "tools-updates-drie-jaar.html").read_text()
        monthly = (ROOT / "tools-updates-laatste-maand.html").read_text()
        overview = Page((ROOT / "tools.html").read_text())
        self.assertIn("tools-updates-drie-jaar.html", overview.hrefs)
        self.assertIn("tools-updates-laatste-maand.html", overview.hrefs)
        data = json.loads((ROOT / "tools.json").read_text())
        from html import escape
        from datetime import date
        from calendar import monthrange
        end = max(date.fromisoformat(t["checkedAt"]) for t in data.values())
        month = end.month - 1 or 12
        year = end.year if end.month > 1 else end.year - 1
        start = date(year, month, min(end.day, monthrange(year, month)[1]))
        for tool in data.values():
            for item in tool["history"] + tool["updates"]:
                self.assertIn(escape(item["title"]), history)
            for item in tool["updates"]:
                if not item.get("date") or start <= date.fromisoformat(item["date"]) <= end:
                    self.assertIn(escape(item["title"]), monthly)
                else:
                    self.assertNotIn(escape(item["title"]), monthly)
        self.assertIn("Recente releases zonder geverifieerde datum", monthly)

    def test_content_is_escaped_before_insertion(self):
        data = json.loads((ROOT / "tools.json").read_text())
        data["obsidian"]["updates"][0]["title"] = '<img src=x onerror="alert(1)">'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools.json").write_text(json.dumps(data))
            (root / "tools-template.html").write_text((ROOT / "tools-template.html").read_text())
            (root / "tools-overview-template.html").write_text((ROOT / "tools-overview-template.html").read_text())
            with patch.object(build_tools, "ROOT", root):
                build_tools.build_tools()
            content = (root / "obsidian.html").read_text()
            self.assertNotIn('<img src=x', content)
            self.assertIn('&lt;img src=x', content)

    def test_lesson_ids_and_update_sources_are_preserved(self):
        data = json.loads((ROOT / "tools.json").read_text())
        for slug, tool in data.items():
            content = (ROOT / (slug + ".html")).read_text()
            for lesson in tool["lessons"]:
                self.assertIn('data-lesson="' + lesson["id"] + '"', content)
                self.assertTrue(lesson["steps"] and lesson["exercise"] and lesson["result"])
            for item in tool["history"] + tool["updates"] + tool["features"] + tool["lessons"]:
                self.assertTrue(item["sources"])
                for source in item["sources"]:
                    self.assertIn(source, tool["sources"])


if __name__ == "__main__":
    unittest.main()
