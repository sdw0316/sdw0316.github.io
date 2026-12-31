"""Build the blog at /posts/ from the Brunch RSS feed.

Which posts appear is chosen by hand: list their numbers (the last part of
https://brunch.co.kr/@@<user>/<number>) in assets/data/writing-config.json.
Title, subtitle, date, summary and thumbnail are filled in from the feed.

Every post the feed has ever shown is kept in assets/data/writing.json, so a
chosen post stays listed after it drops out of the feed. The list is written
into posts/index.html between the writing:start and writing:end markers.

Posts whose full text was imported into writing/src/<number>.html also get
their own page at /posts/<number>/, built here from that source with the
site's header and footer; the list links to that page instead of Brunch.
The old writing.html and writing/<number>.html URLs redirect to the blog.
Brunch blocks scripted page fetches, so the source files are imported by hand
(see docs/implementation-notes.md) and only rebuilt here.

Uses only the standard library. If the feed cannot be fetched, the page is
still rebuilt from the saved data, and the script exits successfully.
"""
import email.utils
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "assets" / "data" / "writing-config.json"
DATA = ROOT / "assets" / "data" / "writing.json"
POST_DIR = ROOT / "posts"
PAGE = POST_DIR / "index.html"
LEGACY_DIR = ROOT / "writing"
SRC_DIR = LEGACY_DIR / "src"
EDITS = ROOT / "assets" / "data" / "writing-edits.json"
IMG_PREFIX = "https://img1.kakaocdn.net/thumb/R1280x0/?fname=http://t1.kakaocdn.net/brunch/service/user/"
START, END = "<!-- writing:start -->", "<!-- writing:end -->"
SUMMARY_CHARS = 170


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "homepage-writing-sync"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def shorten(text, limit):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(" ,.") + "…"


def feed_posts(user):
    root = ET.fromstring(fetch("https://brunch.co.kr/rss/@@" + user))
    posts = {}
    for item in root.iter("item"):
        link = item.findtext("link", "")
        match = re.search(r"/(\d+)$", link)
        if not match:
            continue
        number = int(match.group(1))
        full_title = html.unescape(item.findtext("title", "")).strip()
        title, _, subtitle = full_title.partition(" - ")
        description = item.findtext("description", "")
        image = re.search(r'<img[^>]+src=\s*"([^"]+)"', description)
        summary = html.unescape(re.sub(r"<[^>]+>", " ", description))
        # Book reviews open with a "책 제목 … 출판일: YYYY.MM.DD" header; skip it, and bare links.
        summary = re.sub(r"^\s*책 제목:.*?출판일:\s*[\d.]+\s*", "", summary, flags=re.S)
        summary = re.sub(r"https?://\S+", "", summary)
        date = email.utils.parsedate_to_datetime(item.findtext("pubDate"))
        posts[str(number)] = {
            "number": number,
            "url": "https://brunch.co.kr/@@%s/%d" % (user, number),
            "title": title.strip(),
            "subtitle": subtitle.strip(),
            "date": date.strftime("%Y-%m-%d"),
            "summary": shorten(summary, SUMMARY_CHARS),
            # Ask the image CDN for a smaller rendition than the feed's 1280px one.
            "image": image.group(1).replace("/R1280x0/", "/R640x0/") if image else "",
        }
    return posts


def nice_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return "%s %d, %d" % (months[m - 1], d, y)


def load_edits():
    if not EDITS.exists():
        return {}
    return {k: v for k, v in json.loads(EDITS.read_text(encoding="utf-8")).items() if not k.startswith("_")}


def apply_edits(number, body, edits):
    """Apply the approved wording changes for one post; stop if one no longer matches."""
    for old, new in edits.get(str(number), []):
        if old not in body:
            sys.exit("writing-edits.json: %r not found in writing/src/%d.html" % (old, number))
        body = body.replace(old, new)
    return body


def read_source(number):
    """Front matter (title, subtitle, cover) and body of writing/src/<number>.html, or None."""
    path = SRC_DIR / ("%d.html" % number)
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    meta_block, body = re.match(r"<!--\n(.*?)\n-->\n(.*)", text, re.S).groups()
    meta = {}
    for line in meta_block.split("\n"):
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, body


BOOK_FIELDS = ("책 제목", "지은이", "출판사", "출판일")


BOOK_BLOCK = re.compile(r'<hr class="hr-short">\n((?:<p>[^\n]*</p>\n)+)<hr class="hr-short">\n?')


def book_entry(match):
    """Replace the "책 제목 / 지은이 / 출판사 / 출판일" block, in place, with an entry styled
    as the book title in 『』 with author, publisher and date under it."""
    rows = re.findall(r"<p>([^<:]+):\s*(.*?)</p>", match.group(1))
    fields = {k.strip(): v.strip() for k, v in rows}
    if not rows or any(k not in BOOK_FIELDS for k in fields):
        return match.group(0)
    author = fields.get("지은이")
    details = " · ".join(x for x in ((author + " 지음") if author else "", fields.get("출판사"), fields.get("출판일")) if x)
    return ('<div class="book-ref"><p class="book-ref-title">『%s』</p><p class="book-ref-meta">%s</p></div>\n'
            % (fields.get("책 제목", ""), details))


def expand(body):
    """Turn the compact source markup back into page markup."""
    body = BOOK_BLOCK.sub(book_entry, body, count=1)
    body = body.replace('src="brunch:', 'src="' + IMG_PREFIX)
    body = re.sub(r"<img ", '<img alt="" loading="lazy" ', body)
    body = re.sub(r'<a href="([^"]*)">', r'<a href="\1" target="_blank" rel="noopener">', body)
    return body


def reading_minutes(body):
    text = re.sub(r"<[^>]+>|&[a-z]+;|\s", "", body)
    return max(1, round(len(text) / 500))


def page_shell(title, description):
    """Reuse the blog's head, header, and footer with root-relative links."""
    page = PAGE.read_text(encoding="utf-8")
    head = page[: page.index("    <main")]
    foot = page[page.index("    <footer"):]
    head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(title + " · Dowon Song"), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title), head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(description), head)
    head = head.replace('<html lang="en"', '<html lang="ko"', 1)
    head = head.replace('href="/posts/" aria-current="page"', 'href="/posts/" aria-current="location"')
    return head, foot


def build_post(post, meta, body, newer, older):
    e = html.escape
    title, subtitle = meta.get("title") or post["title"], meta.get("subtitle") or post["subtitle"]
    head, foot = page_shell(title, subtitle or post["summary"])
    cover = meta.get("cover", "")
    cover_url = IMG_PREFIX + cover[len("brunch:"):] if cover.startswith("brunch:") else cover
    if cover_url:
        # Posts often open with the same art as the cover; with the cover now the title image,
        # drop an opening image that has no caption so it isn't shown twice.
        body = re.sub(r"^\s*<figure[^\n]*?</figure>\n", lambda m: "" if "<figcaption>" not in m.group(0) else m.group(0), body, count=1)
    nav = []
    for label, other, cls in (("Newer", newer, "newer"), ("Older", older, "older")):
        nav.append('<a class="%s" href="%s"><span>%s</span>%s</a>' % (cls, other["local"], label, e(other["title"]))
                   if other else "<span></span>")
    return (head
            + '    <main class="article-page">\n'
            + '      <header class="article-head%s">\n' % (" has-cover" if cover_url else "")
            + ('        <img class="article-cover" src="%s" alt="">\n' % e(cover_url) if cover_url else "")
            + '        <div class="article-title">\n'
            + '          <h1>%s</h1>\n' % e(title)
            + ('          <p class="article-sub">%s</p>\n' % e(subtitle) if subtitle else "")
            + '          <p class="article-meta"><time datetime="%s">%s</time> · %d min read</p>\n'
            % (post["date"], nice_date(post["date"]), reading_minutes(body))
            + "        </div>\n"
            + "      </header>\n"
            + '      <article class="article">\n' + expand(body).rstrip() + "\n      </article>\n"
            + '      <nav class="article-nav" aria-label="More posts">\n        '
            + "\n        ".join(nav)
            + "\n      </nav>\n"
            + "    </main>\n\n"
            + foot)


def render(posts):
    if not posts:
        return '        <p class="empty">No posts yet.</p>\n'
    rows = []
    for p in posts:
        nice = nice_date(p["date"])
        e = html.escape
        thumb = (
            '\n              <img class="post-thumb" src="%s" alt="" loading="lazy">' % e(p["image"])
            if p["image"] else "")
        sub = '\n                <p class="post-sub">%s</p>' % e(p["subtitle"]) if p["subtitle"] else ""
        rows.append(
            '          <li class="post">\n'
            '            <a class="post-link" href="%s"%s>\n'
            '              <div class="post-text">\n'
            '                <h2 class="post-title">%s</h2>%s\n'
            '                <p class="post-summary">%s</p>\n'
            '              </div>%s\n'
            '              <p class="post-meta"><time datetime="%s">%s</time>%s</p>\n'
            '            </a>\n'
            '          </li>\n' % (
                e(p["local"] or p["url"]), "" if p["local"] else ' target="_blank" rel="noopener"',
                e(p["title"]), sub, e(p["summary"]), thumb,
                p["date"], nice, " · %d min read" % p["minutes"] if p.get("minutes") else ""))
    return '        <ul class="posts" lang="ko">\n' + "".join(rows) + "        </ul>\n"


def write_if_changed(path, content):
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print("built", path.relative_to(ROOT))


def write_redirect(path, target):
    write_if_changed(path, f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="robots" content="noindex">
    <title>Redirecting to the blog</title>
    <link rel="canonical" href="https://sdw0316.github.io{target}">
    <script>location.replace({json.dumps(target)} + location.search + location.hash);</script>
    <noscript><meta http-equiv="refresh" content="0; url={target}"></noscript>
  </head>
  <body>
    <p><a href="{target}">Continue to the blog</a></p>
  </body>
</html>
""")


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    saved = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {"posts": {}}
    known = saved.get("posts", {})

    try:
        known.update(feed_posts(config["brunch_user"]))
    except Exception as error:  # network or feed problem: use what we have
        print("feed unavailable, using saved posts:", error, file=sys.stderr)

    chosen = [known[str(n)] for n in config["posts"] if str(n) in known]
    missing = [n for n in config["posts"] if str(n) not in known]
    if missing:
        print("not found in feed or saved data:", missing, file=sys.stderr)
    chosen.sort(key=lambda p: p["date"], reverse=True)

    # Full-text pages for posts that have an imported source.
    sources = {p["number"]: read_source(p["number"]) for p in chosen}
    edits = load_edits()
    for number, src in sources.items():
        if src:
            sources[number] = (src[0], apply_edits(number, src[1], edits))
    with_page = [p for p in chosen if sources[p["number"]]]
    for p in chosen:
        p["local"] = f"/posts/{p['number']}/" if sources[p["number"]] else ""
        p["minutes"] = reading_minutes(sources[p["number"]][1]) if sources[p["number"]] else 0
    for i, p in enumerate(with_page):
        meta, body = sources[p["number"]]
        out = POST_DIR / str(p["number"]) / "index.html"
        newer = with_page[i - 1] if i > 0 else None
        older = with_page[i + 1] if i + 1 < len(with_page) else None
        write_if_changed(out, build_post(p, meta, body, newer, older))
        write_redirect(LEGACY_DIR / f"{p['number']}.html", p["local"])

    data = {"posts": {k: {f: v for f, v in p.items() if f not in ("local", "minutes")}
                      for k, p in sorted(known.items(), key=lambda kv: -int(kv[0]))}}
    if data != saved:
        DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    page = PAGE.read_text(encoding="utf-8")
    head, rest = page.split(START, 1)
    _, tail = rest.split(END, 1)
    new_page = head + START + "\n" + render(chosen) + "        " + END + tail
    write_if_changed(PAGE, new_page)
    write_redirect(ROOT / "writing.html", "/posts/")


if __name__ == "__main__":
    main()
