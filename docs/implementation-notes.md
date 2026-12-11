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
- Easter egg (`assets/js/easter-egg.js`): ↑↑↓↓←→←→ followed by any other key or a click (on a phone: the same arrows as swipes, then one tap), switches the whole site into a "Side B / guitarist" stage mode: dark stage theme with display fonts, YouTube channel avatar, a featured video embed (youtube-nocookie, loaded only on entry) and a cover grid linking to the @DowonMan channel. The same code or "Back to research" returns. Videos: the featured one is set by hand in `assets/data/stage-config.json` (`featured`); the cover grid is the newest 8 non-Shorts uploads whose title contains a keyword (cover / medley / 메들리), written to `assets/data/videos.json` by `scripts/update_videos.py`. The Pages workflow runs it daily (03:00 KST) and on every push, and commits the file when it changes. The cards in `index.html` are only a fallback if the JSON cannot load.
- Typography: IBM Plex Sans / IBM Plex Sans KR throughout (a serif heading font was tried and dropped: Korean fell back to a 궁서-like serif), chosen to look distinct from `marinelay.github.io` (Inter, uppercase section labels). The profile photo is stretched to the exact height of the text column next to it.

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
