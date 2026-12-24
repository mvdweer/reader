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
        history = []
        start, end = date.fromisoformat(tool["coverageStart"]), date.fromisoformat(tool["coverageEnd"])
        for year in sorted({item["year"] for item in tool["history"]}, reverse=True):
            rows = []
            entries = [item for item in tool["history"] if item["year"] == year]
            for item in sorted(entries, key=lambda x: x.get("date") or "", reverse=True):
                assert item["sources"] and item["kind"] in KINDS
                if item.get("date"):
                    released = date.fromisoformat(item["date"])
                    assert start <= released <= end <= checked
                    assert released.year == year
                when = item.get("date") or "Datum niet vermeld"
                rows.append('<tr><td class="history-when">' + escape(when) + '<br>' + escape(item["version"]) + '</td><th scope="row"><span class="history-topic">' + escape(item["topic"]) + ' · ' + KINDS[item["kind"]] + '</span>' + escape(item["title"]) + '</th><td>' + escape(item["text"]) + '<p class="history-action"><strong>Voor jouw gebruik:</strong> ' + escape(item["action"]) + '</p></td><td>' + " · ".join(link(s) for s in item["sources"]) + '</td></tr>')
            history.append('<details class="year"' + (' open' if year == max(x["year"] for x in tool["history"]) else '') + '><summary>' + str(year) + ' <span>' + str(len(entries)) + ' veranderingen</span></summary><div class="table-wrap" tabindex="0" role="region" aria-label="Terugblik ' + str(year) + ', horizontaal scrollbaar"><table><caption>Belangrijke veranderingen in ' + str(year) + '</caption><thead><tr><th scope="col">Datum & versie</th><th scope="col">Verandering</th><th scope="col">Betekenis voor je gebruik</th><th scope="col">Bron</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div></details>')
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
        nav = '<a href="index.html">Leesselectie</a><a href="tools.html" class="section-current">Tools &amp; minicursussen</a>'
        tool_nav = ''.join('<a href="' + s + '.html"' + (' aria-current="page"' if slug == s else '') + '>' + escape(data[s]["name"]) + '</a>' for s in TOOLS)
        replacements = {"SLUG": slug, "NAME": escape(tool["name"]), "INTRO": escape(tool["intro"]), "START": escape(tool["start"]), "CHECKED": checked.strftime('%d-%m-%Y'), "CHECK_NOTE": escape(tool["checkNote"]), "NAV": nav, "TOOL_NAV": tool_nav, "UPDATES": ''.join(updates), "HISTORY": ''.join(history), "FEATURES": ''.join(features), "LESSONS": ''.join(lessons), "SOURCES": ''.join('<li>' + link(s) + '</li>' for s in sources)}
        page = template
        for name, value in replacements.items():
            page = page.replace('<!-- ' + name + ' -->', value)
        assert '<!-- ' not in page, "Unresolved template placeholder"
        pages[slug + '.html'] = page
    cards = []
    for slug in TOOLS:
        tool = data[slug]
        checked = date.fromisoformat(tool["checkedAt"]).strftime('%d-%m-%Y')
        cards.append('<article class="tool-card"><p class="eyebrow">' + str(len(tool["lessons"])) + ' korte lessen</p><h2><a href="' + slug + '.html">' + escape(tool["name"]) + '</a></h2><p>' + escape(tool["intro"]) + '</p><p class="meta">Bronnen gecontroleerd: ' + checked + '</p><div class="tool-links"><a href="' + slug + '.html#updates">Updates →</a><a href="' + slug + '.html#minicursus">Minicursus →</a></div></article>')
    overview = (ROOT / "tools-overview-template.html").read_text()
    styles = template.split('<style>', 1)[1].split('</style>', 1)[0]
    overview = overview.replace('<!-- STYLES -->', styles).replace('<!-- CARDS -->', ''.join(cards))
    assert '<!-- ' not in overview, "Unresolved overview placeholder"
    pages['tools.html'] = overview
    # Complete validation before replacing any output.
    for filename, page in pages.items():
        temporary = ROOT / ('.' + filename + '.tmp')
        temporary.write_text(page)
        os.replace(temporary, ROOT / filename)
    print('Built tool guides: ' + ', '.join(pages))


if __name__ == '__main__':
    build_tools()
