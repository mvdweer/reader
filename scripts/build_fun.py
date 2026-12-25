"""Build the separate, curated video page using the existing Reader design."""
import json
import os
import re
from datetime import date
from html import escape
from pathlib import Path

from build_tools import navigation, fill

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {"panda": "Panda’s", "golf-fun": "Golfhumor", "golf-shot": "Bijzondere golfshots"}


def render_video(video):
    video_id = video["id"]
    title = escape(video["title"])
    url = "https://www.youtube.com/watch?v=" + video_id
    return (
        '<article class="video-card">'
        '<div class="video-stage ' + video["category"] + '">'
        '<button class="play-video" data-video="' + video_id + '" data-title="' + escape(video["title"], quote=True) + '" hidden>'
        '<span class="play-icon" aria-hidden="true">▶</span><span>Video laden</span></button>'
        '</div><div class="video-copy"><p class="video-category">' + CATEGORIES[video["category"]] + '</p>'
        '<h3>' + title + '</h3><p>' + escape(video["description"]) + '</p>'
        '<p class="video-source">Bron: ' + escape(video["source"]) + ' · <a href="' + url + '" target="_blank" rel="noopener noreferrer">Bekijk op YouTube ↗</a></p>'
        '</div></article>'
    )


def build_fun():
    data = json.loads((ROOT / "fun.json").read_text())
    assert isinstance(data["editions"], list) and data["editions"], "At least one edition required"
    seen_dates, seen_videos, rendered = set(), set(), []
    for edition in sorted(data["editions"], key=lambda e: e["date"], reverse=True):
        day = date.fromisoformat(edition["date"])
        assert day.isoformat() == edition["date"] and day not in seen_dates, "Invalid or duplicate edition date"
        assert day.weekday() in (0, 2, 4, 6), "Fun editions are Monday, Wednesday, Friday or Sunday"
        seen_dates.add(day)
        videos = edition["videos"]
        assert isinstance(videos, list) and 1 <= len(videos) <= 8, "Each edition needs 1–8 videos"
        for video in videos:
            assert re.fullmatch(r"[A-Za-z0-9_-]{11}", video["id"]), "Invalid YouTube video ID"
            assert video["id"] not in seen_videos, "Duplicate video"
            seen_videos.add(video["id"])
            assert video["category"] in CATEGORIES, "Unknown video category"
            for field in ("title", "description", "source"):
                assert isinstance(video[field], str) and video[field].strip(), field
        title = day.strftime("%d-%m-%Y")
        grid = '<div class="video-grid">' + ''.join(render_video(video) for video in videos) + '</div>'
        if not rendered:
            rendered.append('<section aria-labelledby="latest"><h2 id="latest">Nieuwe selectie · ' + title + '</h2>' + grid + '</section>')
        else:
            rendered.append('<details class="past-edition"><summary>' + title + ' · ' + str(len(videos)) + ' filmpjes</summary>' + grid + '</details>')
    archive = ''.join(rendered[1:])
    if archive:
        archive = '<section class="video-archive" aria-labelledby="archive"><h2 id="archive">Eerdere selecties</h2>' + archive + '</section>'
    styles = (ROOT / "tools-template.html").read_text().split("<style>", 1)[1].split("</style>", 1)[0]
    tool_data = json.loads((ROOT / "tools.json").read_text())
    html = fill((ROOT / "fun-template.html").read_text(), {
        "STYLES": styles, "NAV": navigation(tool_data, "fun.html"),
        "LATEST": rendered[0], "ARCHIVE": archive
    })
    temporary = ROOT / ".fun.html.tmp"
    temporary.write_text(html)
    os.replace(temporary, ROOT / "fun.html")
    print(f"Built fun.html: {len(seen_videos)} videos in {len(seen_dates)} editions")
    return html


if __name__ == "__main__":
    build_fun()
