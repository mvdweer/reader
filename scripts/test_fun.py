"""Validate the separate Fun page and its curated entries."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_fun
import deploy

ROOT = Path(__file__).resolve().parents[1]


class FunPageTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "fun.json").read_text())

    def build(self, data):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("fun-template.html", "tools-template.html", "tools.json"):
                (root / name).write_text((ROOT / name).read_text())
            (root / "fun.json").write_text(json.dumps(data))
            with patch.object(build_fun, "ROOT", root):
                return build_fun.build_fun()

    def test_fun_page_is_in_navigation_and_publication(self):
        self.assertIn("fun.html", deploy.PAGES)
        self.assertLess(deploy.PAGES.index("fun.html"), deploy.PAGES.index("index.html"))
        for path in deploy.PAGES:
            self.assertIn('href="fun.html"', (ROOT / path).read_text())
        page = (ROOT / "fun.html").read_text()
        self.assertIn('href="fun.html" aria-current="page"', page)
        self.assertNotIn("<iframe", page)  # Only load the player after user action.
        for edition in self.data["editions"]:
            for video in edition["videos"]:
                self.assertIn("https://www.youtube.com/watch?v=" + video["id"], page)

    def test_newest_selection_first_and_archive_is_collapsible(self):
        first = deepcopy(self.data["editions"][0])
        first["date"] = "2026-12-25"
        second = deepcopy(first)
        second["date"] = "2026-12-27"
        second["videos"] = [dict(first["videos"][0], id="ABCDEFGHIJK")]
        page = self.build({"editions": [first, second]})
        self.assertLess(page.index("27-12-2026"), page.index("25-12-2026"))
        self.assertIn('<details class="past-edition">', page)

    def test_duplicate_video_is_rejected(self):
        first = deepcopy(self.data["editions"][0])
        first["videos"].append(first["videos"][0])
        with self.assertRaisesRegex(AssertionError, "Duplicate video"):
            self.build({"editions": [first]})

    def test_invalid_video_id_and_day_are_rejected(self):
        first = deepcopy(self.data["editions"][0])
        first["date"] = "2026-12-26"
        with self.assertRaisesRegex(AssertionError, "Monday"):
            self.build({"editions": [first]})
        first["date"] = "2026-12-25"
        first["videos"][0]["id"] = "<injection>"
        with self.assertRaisesRegex(AssertionError, "YouTube video ID"):
            self.build({"editions": [first]})

    def test_titles_are_escaped(self):
        first = deepcopy(self.data["editions"][0])
        first["videos"][0]["title"] = '<img src=x onerror="alert(1)">'
        page = self.build({"editions": [first]})
        self.assertNotIn('<img src=x', page)
        self.assertIn('&lt;img src=x', page)


if __name__ == "__main__":
    unittest.main()
