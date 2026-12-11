# Implementation Notes

## Goal

This homepage was built as a faculty-application-oriented personal academic site for Dowon Song. The design emphasizes quick review by hiring committees: identity, position, research area, selected publications, background, and contact information appear in a predictable order.

## References Reviewed

- Current lab member page: https://prl.korea.ac.kr/members/dowon-song/
- Wonseok Oh: https://marinelay.github.io/
- Minseok Jeon: https://dgistpl.github.io/members/minseok.jeon/
- Formal Software Verification @ KU: https://ku-formal.github.io/
- Sooyoung Cha: https://sites.google.com/view/sooyoungcha

## Reflected Decisions

- Simplified the page toward the `ku-formal.github.io` style: compact header, text-first layout, bracket-style links, and minimal visual treatment.
- Kept the design restrained and readable because faculty-search readers need to scan credentials quickly.
- Replaced the large hero with a small floated portrait and a concise identity block.
- Prioritized selected publications from the existing SAL page, preserving paper, artifact, and venue links where available.
- Revised the research summary using the CV wording: automated software debugging with program analysis and program synthesis.
- Added education dates and a CV link from the supplied CV.
- Publications follow the `marinelay.github.io` pattern: a venue badge (blue = PL, green = SE) beside each entry, bold title, own name highlighted, and PDF / DOI / Code pill links.
- Top-tier venues are marked with a ⭐ next to the venue badge (hover shows the field), following `ku-formal.github.io/publications/`. The line under each paper is reserved for real paper awards (🏆), as on `marinelay.github.io`.
- Added an Honors & Awards section surfaced from the CV. The current postdoc position is shown in the profile header only, not as a separate Experience section.
- Following `marinelay.github.io`, merged About Me / Research Interests / Contact into a compact profile header (bio, research keywords, email · Scholar · CV), moved Publications right after it, kept only invited talks (paper presentations are implied by Publications) with right-aligned dates and no row separators, and gave Education right-aligned dates without row separators.
- Kept the top navigation minimal and removed the duplicate name from the left side of the header.
- Co-authors are muted so the owner's name stands out; section headings have a trailing rule; the footer shows a manual "Last updated" month (update it when editing).
- Easter egg (`assets/js/easter-egg.js`): ↑↑↓↓←→←→ followed by any other key or a click (on a phone: the same arrows as swipes, then one tap), switches the whole site into a "Side B / guitarist" stage mode: dark stage theme with display fonts, YouTube channel avatar, a cover grid that plays the selected video in the main player on desktop. On narrow screens the featured video and covers share one list. Selecting a video replaces its thumbnail with an inline embed and restores the previous thumbnail. The same code or "Back to research" returns. Hints: every page's footer (main, Blog list, posts) shows "↑↑↓↓←→←→" ("swipe …, then tap" on touch screens), the browser console prints the code, and from the first ← (after ↑↑↓↓, so plain scrolling never triggers it) a row of keycaps appears, presses one key per correct arrow, and then highlights the finishing key / tap. On Blog pages the code sends the visitor to `index.html#side-b`, which opens Side B on arrival. Videos: the featured one is set by hand in `assets/data/stage-config.json` (`featured`); the ordered `covers` list in the same file sets the eight cover cards. `scripts/update_videos.py` writes the selection and YouTube video metadata to `assets/data/videos.json`. The Pages workflow runs it daily (03:00 KST) and on every push, and commits the file when it changes. Keep the fallback cards in `index.html` in the same order for when the JSON cannot load.
- Typography: IBM Plex Sans for Latin text only, self-hosted as one 45KB variable woff2 (`assets/fonts/`, OFL licence alongside) and preloaded; Korean falls through to the device font (Apple SD Gothic Neo / Malgun Gothic / Noto Sans KR). The Google-hosted Plex Sans KR was dropped because its many Hangul slices arrived late and the text visibly swapped. Pages also set the saved theme in <head> and hold transitions for the first frame, so there is no light-to-dark flash.
- Blog (`/posts/`): hand-picked Brunch posts. List post numbers in `assets/data/writing-config.json`; `scripts/update_writing.py` fills title, subtitle, date, summary and thumbnail from the Brunch RSS feed and writes the list into `posts/index.html` (between the `writing:start` / `writing:end` markers). It runs in the same daily Pages job.
- Full text: each post's body lives in `writing/src/<number>.html` (front matter + compact markup, images stay on Brunch's CDN as `brunch:` paths). The same script builds `posts/<number>/index.html` from it in a plain, typographic style of its own: the cover is the title image (title on the picture, inside the page column); a caption-less image that opens the body is dropped as a duplicate of the cover; the 책 제목/지은이/출판사/출판일 block becomes 『title』 with details under it; quotes are a thin rule, not tinted boxes; blank lines next to headings/quotes/images are dropped; the list links to `/posts/<number>/` instead of Brunch. `writing.html` and `writing/<number>.html` redirect to the new addresses. Brunch sends scripted page fetches to its login page, so sources are imported by hand: open the post in a browser and run `scripts/brunch-import.js` in the DevTools console, which copies the source to the clipboard. Re-import only when a post is edited on Brunch.
- Wording changes (profanity toned down, each approved by Dowon) live in `assets/data/writing-edits.json` as [source text, replacement] pairs per post and are applied at build time, so `writing/src/` stays an exact copy of Brunch and a re-import keeps the edits. The build stops if a source text no longer matches. Rule Dowon settled on: remove outright profanity whoever it is aimed at (씹-, 씨발/싯팔 forms); soften insults aimed at other people, authors, companies or characters; keep self-mockery and mild slang (개-, 새끼 in a quoted reaction, 미친놈인가?, 씹덕/씹뜨억, 정신병자 about himself). Every change still needs his OK.
- `assets/js/site.js` holds the theme toggle and mobile menu shared by both pages.

## Files Created

- `index.html`: homepage content and semantic structure.
- `styles.css`: responsive visual design.
- `assets/profile.jpg`: supplied portrait for the homepage.
- `assets/CV/cv.tex`: supplied LaTeX CV source.
- `assets/CV/cv_dowon_song.pdf`: supplied CV PDF linked from the homepage.
- `docs/implementation-notes.md`: this documentation.

## Recommended Next Content

- Add dissertation title when finalized.
- Add professional service, invited talks, teaching experience, awards, and mentoring only when they become important enough to surface outside the CV.
- Add Google Scholar, DBLP, GitHub, ORCID, and CV links if available.
- Consider adding separate pages for publications and teaching once the content grows.
