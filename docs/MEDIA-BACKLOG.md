# Media backlog

Changes waiting for the next rebuild of the videos, GIF, share card and logo PNG. The website already has them. Do not rebuild until the owner says so.

- [ ] **Crown marker:** replace the U.S.-style shield with the Ontario-style crown in `img/logo.svg`. Affects all six videos, the three posters, the GIF, the share card, `media/logo.png` and the GIF in the README. The scene page already loads `img/logo.svg`, but its sizes were set for the taller shield, so check the layout.
- [ ] **35% tariff:** "Why it matters" says "a 25 per cent tariff on cars from Canada" and shows "25%". Update the line and figure in `tools/video/scripts.json` for the order signed December 31, 2026. Check first whether it is in force, because that decides the wording. Affects both versions of the video, its captions and its poster.
- [ ] **Car drawings:** use the 11 redrawn models in `js/art.js`. The video scripts already name them, so a rebuild picks them up; check how they sit on dark backgrounds. Affects "Built in Canada right now" and the small car driving along the road in every video.
- [ ] **Site name:** the campaign is now "Look for the 2", not "Dominion Cars". The scene page already has the new name, so a rebuild picks it up in the corner of every video, the GIF and the share card. Add lookforthe2.ca to the end cards once the address works.
