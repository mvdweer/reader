"""Build minicourses, per-tool update pages and compatible overview URLs."""
import json
import os
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ("obsidian", "readwise", "drafts")
KINDS = {"major": "Grote verandering", "navigation": "Menu & bediening", "fix": "Kleine verbetering"}


def navigation(data, current):
    links = [("index.html", "Leesselectie"), ("tools.html", "Minicursussen")]
    links += [(slug + "-updates.html", data[slug]["name"] + " updates") for slug in TOOLS]
    links.append(("fun.html", "Fun"))
    return ''.join('<a href="' + href + '"' + (' aria-current="page"' if href == current else '') + '>' + escape(label) + '</a>' for href, label in links)


def fill(template, replacements):
    for key, value in replacements.items():
        template = template.replace('<!-- ' + key + ' -->', value)
    assert '<!-- ' not in template, "Unresolved template placeholder"
    return template


def build_tools():
    data = json.loads((ROOT / "tools.json").read_text())
    assert set(data) == set(TOOLS), "Expected three tools"
    pages, histories, recent = {}, {}, {}
    template = (ROOT / "tools-template.html").read_text()
    update_template = (ROOT / "tool-updates-template.html").read_text()
    styles = template.split('<style>', 1)[1].split('</style>', 1)[0]
    script = template.split('<script>', 1)[1].split('</script>', 1)[0]
    for slug, tool in data.items():
        checked = date.fromisoformat(tool["checkedAt"])
        assert tool["updates"] and tool["history"] and tool["features"] and tool["lessons"]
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
        def render_updates(items):
            result = []
            for item in items:
                kind = item["kind"]
                assert kind in KINDS
                if item.get("date"):
                    assert date.fromisoformat(item["date"]) <= checked
                label = item.get("date") or "Releasedatum niet vermeld"
                result.append('<article class="update ' + kind + '" data-kind="' + kind + '"><p class="meta"><span class="tag">' + KINDS[kind] + '</span> ' + escape(label) + ' · ' + escape(item["version"]) + '</p><h3>' + escape(item["title"]) + '</h3><p>' + escape(item["text"]) + '</p><p class="try"><strong>Wat kun je ermee?</strong> ' + escape(item["action"]) + '</p>' + refs(item) + '</article>')
            return ''.join(result)
        recent[slug] = render_updates(tool["updates"])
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
        histories[slug] = ''.join(history)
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
        tool_nav = ''.join('<a href="' + s + '.html"' + (' aria-current="page"' if slug == s else '') + '>' + escape(data[s]["name"]) + '</a>' for s in TOOLS)
        source_list = ''.join('<li>' + link(s) + '</li>' for s in sources)
        replacements = {"SLUG": slug, "NAME": escape(tool["name"]), "INTRO": escape(tool["intro"]), "START": escape(tool["start"]), "CHECKED": checked.strftime('%d-%m-%Y'), "NAV": navigation(data, "tools.html"), "TOOL_NAV": tool_nav, "FEATURES": ''.join(features), "LESSONS": ''.join(lessons), "SOURCES": source_list}
        pages[slug + '.html'] = fill(template, replacements)
        # Only nonempty editions are allowed. The two archives above stay frozen.
        weekly, edition_ids = [], set()
        for edition in sorted(tool.get("weeklyUpdates", []), key=lambda e: e["date"], reverse=True):
            issued = date.fromisoformat(edition["date"])
            iso = issued.isocalendar()
            expected_id = f"{iso.year}-W{iso.week:02d}"
            assert edition["id"] == expected_id and expected_id not in edition_ids, "Invalid or duplicate weekly edition"
            assert issued <= checked, "Weekly edition cannot follow the source check"
            assert edition["updates"], "Do not add an empty weekly overview"
            edition_ids.add(expected_id)
            title = f"Updates {issued:%Y-%m} week {iso.week}"
            ordered = sorted(edition["updates"], key=lambda item: list(KINDS).index(item["kind"]))
            weekly.append('<section class="weekly-edition" id="' + expected_id + '"><h3>' + title + '</h3><div class="update-grid">' + render_updates(ordered) + '</div></section>')
        weekly_html = ''.join(weekly) or '<p class="empty-weeks">Nieuwe weekoverzichten verschijnen hier zodra er relevante updates zijn.</p>'
        replacements = {"SLUG": slug, "NAME": escape(tool["name"]), "CHECKED": checked.strftime('%d-%m-%Y'), "NAV": navigation(data, slug + "-updates.html"), "STYLES": styles, "SCRIPT": script, "WEEKLY": weekly_html, "UPDATES": recent[slug], "HISTORY": histories[slug], "SOURCES": source_list}
        pages[slug + '-updates.html'] = fill(update_template, replacements)
    cards = []
    descriptions = {"obsidian": "Werk aan bronnotities, verbanden, templates, een leeslijst met Bases en Web Clipper.", "readwise": "Lees gericht, verwerk markeringen, maak een leesplank en verbind je leeswerk met Obsidian.", "drafts": "Vang gedachten op en werk met tags, acties, dicteren en een eigen schrijfwerkruimte."}
    for slug in TOOLS:
        tool = data[slug]
        cards.append('<article class="tool-card"><p class="eyebrow">' + str(len(tool["lessons"])) + ' korte lessen</p><h2><a href="' + slug + '.html">' + escape(tool["name"]) + '</a></h2><p>' + descriptions[slug] + '</p><div class="tool-links"><a href="' + slug + '.html#minicursus">Open de minicursus →</a></div></article>')
    overview = fill((ROOT / "tools-overview-template.html").read_text(), {"STYLES": styles, "CARDS": ''.join(cards), "NAV": navigation(data, "tools.html")})
    pages['tools.html'] = overview
    # Keep previously published overview URLs useful without putting them on the course page.
    prefix, rest = overview.split('<main class="wrap" id="inhoud">', 1)
    suffix = rest.split('</main>', 1)[1]
    for period, title, anchor in (("drie-jaar", "Updates laatste drie jaar", "terugblik"), ("laatste-maand", "Updates 2026-12", "updates-2026-12")):
        links = ''.join('<article class="tool-card"><h2>' + escape(data[slug]["name"]) + '</h2><a href="' + slug + '-updates.html#' + anchor + '">Open ' + title + ' →</a></article>' for slug in TOOLS)
        page_prefix = prefix.replace('<title>Minicursussen | Reader</title>', '<title>' + title + ' | Reader</title>').replace('href="tools.html" aria-current="page"', 'href="tools.html"')
        pages['tools-updates-' + period + '.html'] = page_prefix + '<main class="wrap" id="inhoud"><section class="hero"><h1>' + title + '</h1><p class="intro">De overzichten staan nu op de eigen updatepagina van elke tool.</p></section><div class="tools-grid">' + links + '</div></main>' + suffix
    # Validate the complete site before replacing any outputs.
    for filename, page in pages.items():
        temporary = ROOT / ('.' + filename + '.tmp')
        temporary.write_text(page)
        os.replace(temporary, ROOT / filename)
    print('Built tool pages: ' + ', '.join(pages))


if __name__ == '__main__':
    build_tools()
