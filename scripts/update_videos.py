"""Refresh assets/data/videos.json from the YouTube channel's public RSS feed.

The feed only lists the latest 15 uploads, so known videos are kept in
videos.json and new ones are merged in. Shorts are skipped. The featured video
is chosen by hand in assets/data/stage-config.json; the cover grid is the
newest `count` videos whose title matches one of `keywords`, minus the featured
one and anything in `exclude`.

Uses only the standard library. If the feed cannot be fetched, the existing
file is left untouched and the script exits successfully, so a deploy never
fails because of YouTube.
"""
import json
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "assets" / "data" / "stage-config.json"
OUTPUT = ROOT / "assets" / "data" / "videos.json"
NS = {
    "a": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "homepage-video-sync"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def feed_videos(channel_id):
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id
    root = ET.fromstring(fetch(url))
    videos = []
    for entry in root.findall("a:entry", NS):
        link = entry.find("a:link", NS).get("href", "")
        if "/shorts/" in link:
            continue
        videos.append({
            "id": entry.find("yt:videoId", NS).text,
            "title": entry.find("a:title", NS).text.strip(),
            "published": entry.find("a:published", NS).text[:10],
        })
    return videos


def oembed_title(video_id):
    url = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
        "https://www.youtube.com/watch?v=" + video_id, safe="")
    return json.loads(fetch(url))["title"]


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    current = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    known = {v["id"]: v for v in current.get("videos", [])}

    try:
        for video in feed_videos(config["channel_id"]):
            known[video["id"]] = video
    except Exception as error:  # network or feed problem: keep what we have
        print("feed unavailable, keeping existing list:", error, file=sys.stderr)
        return

    videos = sorted(known.values(), key=lambda v: v["published"], reverse=True)

    featured_id = config["featured"]
    featured = known.get(featured_id) or current.get("featured")
    if not featured or featured.get("id") != featured_id:
        try:
            featured = {"id": featured_id, "title": oembed_title(featured_id)}
        except Exception:
            featured = {"id": featured_id, "title": "Featured video"}
    featured = {"id": featured["id"], "title": featured["title"]}

    keywords = [k.lower() for k in config.get("keywords", [])]
    skip = set(config.get("exclude", [])) | {featured_id}
    covers = [
        {"id": v["id"], "title": v["title"]}
        for v in videos
        if v["id"] not in skip and any(k in v["title"].lower() for k in keywords)
    ][: config.get("count", 8)]

    result = {"featured": featured, "covers": covers, "videos": videos}
    if result != {k: current.get(k) for k in result}:
        OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("videos.json updated:", ", ".join(c["id"] for c in covers))
    else:
        print("videos.json unchanged")


if __name__ == "__main__":
    main()
