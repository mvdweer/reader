"""Check navigation, frozen archives, unchanged lessons and weekly editions."""
import hashlib
import json
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_tools
import deploy

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.ids, self.hrefs = [], []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.hrefs.append(attrs.get('href', ''))


def temporary_build(data):
    directory = tempfile.TemporaryDirectory()
    root = Path(directory.name)
    (root / 'tools.json').write_text(json.dumps(data))
    for name in ('tools-template.html', 'tools-overview-template.html', 'tool-updates-template.html'):
        (root / name).write_text((ROOT / name).read_text())
    return directory, root


class ToolPageTests(unittest.TestCase):
    def test_all_local_links_and_anchors_resolve(self):
        pages = {name: Page((ROOT / name).read_text()) for name in deploy.PAGES}
        for name, page in pages.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), name)
            for href in page.hrefs:
                if href.startswith('https://'):
                    continue
                target, _, anchor = href.partition('#')
                self.assertIn(target or name, pages, (name, href))
                if anchor:
                    self.assertIn(anchor, pages[target or name].ids, (name, href))
        overview = (ROOT / 'tools.html').read_text()
        self.assertIn('<h1>Minicursussen</h1>', overview)
        self.assertNotIn('Updateoverzichten', overview)
        for slug in build_tools.TOOLS:
            self.assertIn(slug + '.html', pages['tools.html'].hrefs)
            self.assertIn(slug + '-updates.html', pages['index.html'].hrefs)
            self.assertNotIn('nieuwste-updates', pages[slug + '.html'].ids)
            update_ids = pages[slug + '-updates.html'].ids
            self.assertLess(update_ids.index('nieuwste-updates'), update_ids.index('updates-2026-12'))
            self.assertLess(update_ids.index('updates-2026-12'), update_ids.index('terugblik'))

    def test_fixed_archives_are_unchanged_and_fully_rendered(self):
        data = json.loads((ROOT / 'tools.json').read_text())
        expected = json.loads((ROOT / 'scripts/archives.sha256.json').read_text())
        for slug, tool in data.items():
            frozen = {key: tool[key] for key in ('history', 'updates', 'coverageStart', 'coverageEnd')}
            digest = hashlib.sha256(json.dumps(frozen, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
            self.assertEqual(digest, expected[slug], 'Frozen archives changed: ' + slug)
            html = (ROOT / (slug + '-updates.html')).read_text()
            self.assertIn('<h2>Updates 2026-12</h2>', html)
            for item in tool['history'] + tool['updates']:
                self.assertIn(escape(item['title']), html)
            if not tool['weeklyUpdates']:
                self.assertNotIn('class="weekly-edition"', html)

    def test_lessons_and_progress_ids_are_preserved(self):
        data = json.loads((ROOT / 'tools.json').read_text())
        for slug, tool in data.items():
            content = (ROOT / (slug + '.html')).read_text()
            for lesson in tool['lessons']:
                self.assertIn('data-lesson="' + lesson['id'] + '"', content)
                for text in [lesson['title'], lesson['exercise'], lesson['result']] + lesson['steps']:
                    self.assertIn(escape(text), content)
            for item in tool['history'] + tool['updates'] + tool['features'] + tool['lessons']:
                self.assertTrue(item['sources'])
                for source in item['sources']:
                    self.assertIn(source, tool['sources'])

    def test_weekly_editions_use_iso_week_and_place_important_changes_first(self):
        data = json.loads((ROOT / 'tools.json').read_text())
        tool = data['obsidian']
        tool['checkedAt'] = '2027-01-02'
        major = dict(tool['updates'][0], title='Nieuwe hoofdwijziging', kind='major')
        fix = dict(tool['updates'][0], title='Kleine reparatie', kind='fix')
        tool['weeklyUpdates'] = [
            {'id': '2026-W52', 'date': '2026-12-26', 'updates': [major]},
            {'id': '2026-W53', 'date': '2027-01-02', 'updates': [fix, major]},
        ]
        directory, root = temporary_build(data)
        with directory, patch.object(build_tools, 'ROOT', root):
            build_tools.build_tools()
            html = (root / 'obsidian-updates.html').read_text()
            self.assertLess(html.index('Updates 2027-01 week 53'), html.index('Updates 2026-12 week 52'))
            self.assertLess(html.index('Nieuwe hoofdwijziging'), html.index('Kleine reparatie'))
            self.assertLess(html.index('Updates 2026-12 week 52'), html.index('<h2>Updates 2026-12</h2>'))

    def test_empty_weekly_editions_are_rejected(self):
        data = json.loads((ROOT / 'tools.json').read_text())
        data['obsidian']['weeklyUpdates'] = [{'id': '2026-W52', 'date': '2026-12-24', 'updates': []}]
        directory, root = temporary_build(data)
        with directory, patch.object(build_tools, 'ROOT', root):
            with self.assertRaisesRegex(AssertionError, 'empty weekly'):
                build_tools.build_tools()
            self.assertFalse((root / 'obsidian-updates.html').exists())

    def test_content_is_escaped_before_insertion(self):
        data = json.loads((ROOT / 'tools.json').read_text())
        data['obsidian']['updates'][0]['title'] = '<img src=x onerror="alert(1)">'
        directory, root = temporary_build(data)
        with directory, patch.object(build_tools, 'ROOT', root):
            build_tools.build_tools()
            html = (root / 'obsidian-updates.html').read_text()
            self.assertNotIn('<img src=x', html)
            self.assertIn('&lt;img src=x', html)


if __name__ == '__main__':
    unittest.main()
