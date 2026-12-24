"""Build the three standalone tool guides from researched content."""
import json
import os
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ("obsidian", "readwise", "drafts")
KINDS = {"major": "Grote verandering", "navigation": "Menu & bediening", "fix": "Kleine verbetering"}


def build_tools():
    data = json.loads((ROOT / "tools.json").read_text())
    assert set(data) == set(TOOLS), "Expected three tool guides"
    pages = {}
    template = (ROOT / "tools-template.html").read_text()
    for slug, tool in data.items():
        checked = date.fromisoformat(tool["checkedAt"])
        assert tool["updates"] and tool["features"] and tool["lessons"]
        sources = tool["sources"]
        for source in sources.values():
            parsed = urlparse(source["url"])
            assert parsed.scheme == "https" and parsed.hostname
        def link(source_id):
            source = sources[source_id]
            return '<a href="' + escape(source["url"], quote=True) + '" target="_blank" rel="noopener noreferrer">' + escape(source["label"]) + ' ↗</a>'
        def refs(item):
            assert item["sources"], "Each factual item needs a source"
            return '<p class="source">Bron: ' + " · ".join(link(s) for s in item["sources"]) + '</p>'
        updates = []
        for update in tool["updates"]:
            kind = update["kind"]
            assert kind in KINDS
            if update.get("date"):
                assert date.fromisoformat(update["date"]) <= checked
            label = update.get("date") or "Releasedatum niet vermeld"
            updates.append('<article class="update ' + kind + '" data-kind="' + kind + '"><p class="meta"><span class="tag">' + KINDS[kind] + '</span> ' + escape(label) + ' · ' + escape(update["version"]) + '</p><h3>' + escape(update["title"]) + '</h3><p>' + escape(update["text"]) + '</p><p class="try"><strong>Wat kun je ermee?</strong> ' + escape(update["action"]) + '</p>' + refs(update) + '</article>')
        features = []
        for f in tool["features"]:
            assert f["sources"]
            features.append('<tr><th scope="row">' + escape(f["name"]) + '</th><td>' + escape(f["use"]) + '</td><td>' + escape(f["access"]) + '</td><td>' + " · ".join(link(s) for s in f["sources"]) + '</td></tr>')
        lessons = []
        ids = set()
        for n, lesson in enumerate(tool["lessons"], 1):
            assert lesson["id"] not in ids
            ids.add(lesson["id"])
            lesson_id = slug + '-' + lesson["id"]
            lessons.append('<details class="lesson" id="' + escape(lesson_id, quote=True) + '"' + (' open' if n == 1 else '') + '><summary><span class="lesson-number">' + str(n) + '</span><span>' + escape(lesson["title"]) + '<small>' + escape(lesson["time"]) + ' · ' + escape(lesson["access"]) + '</small></span></summary><div class="lesson-body"><p>' + escape(lesson["intro"]) + '</p><ol>' + ''.join('<li>' + escape(s) + '</li>' for s in lesson["steps"]) + '</ol><div class="exercise"><strong>Probeer het zelf</strong><p>' + escape(lesson["exercise"]) + '</p><p><strong>Klaar als:</strong> ' + escape(lesson["result"]) + '</p></div>' + refs(lesson) + '<label class="complete" hidden><input type="checkbox" data-lesson="' + escape(lesson["id"], quote=True) + '"> Deze oefening heb ik gedaan</label></div></details>')
        nav = '<a href="index.html">Leesselectie</a>' + ''.join('<a href="' + s + '.html"' + (' aria-current="page"' if slug == s else '') + '>' + escape(data[s]["name"]) + '</a>' for s in TOOLS)
        replacements = {"SLUG": slug, "NAME": escape(tool["name"]), "INTRO": escape(tool["intro"]), "START": escape(tool["start"]), "CHECKED": checked.strftime('%d-%m-%Y'), "CHECK_NOTE": escape(tool["checkNote"]), "NAV": nav, "UPDATES": ''.join(updates), "FEATURES": ''.join(features), "LESSONS": ''.join(lessons), "SOURCES": ''.join('<li>' + link(s) + '</li>' for s in sources)}
        page = template
        for name, value in replacements.items():
            page = page.replace('<!-- ' + name + ' -->', value)
        assert '<!-- ' not in page, "Unresolved template placeholder"
        pages[slug + '.html'] = page
    # Complete validation before replacing any output.
    for filename, page in pages.items():
        temporary = ROOT / ('.' + filename + '.tmp')
        temporary.write_text(page)
        os.replace(temporary, ROOT / filename)
    print('Built tool guides: ' + ', '.join(pages))


if __name__ == '__main__':
    build_tools()
