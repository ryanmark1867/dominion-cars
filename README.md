# Protect Canada's Auto Industry - Look for the 2

<img src="media/look-for-the-2.gif" alt="Animation: VINs starting with 1, 4 or 5 are built in the U.S., 2 is built in Canada" width="320">

A website and media kit that encourage Canadians to buy vehicles built in Canada (the VIN starts with 2), and to avoid U.S.-built ones when there is no Canadian option.

Watch the videos: [Look for the 2 playlist](https://www.youtube.com/watch?v=7AjVALEOuBA&list=PLcYcPc65qVL8)

Open `index.html` in a browser. There is nothing to build or install.

| Path | What it holds |
|---|---|
| `index.html` | VIN checker, vehicles built in Canada, what to do at the dealership |
| `why.html` | Why origin matters, U.S. statements, tariffs and history |
| `faq.html` | Questions and answers |
| `media.html` | Media kit downloads and post text |
| `js/data.js` | The vehicle list. Edit this when plants change |
| `js/vin.js` | VIN rules. Test with `node --test` |
| `js/feedback.js` | The Feedback form. Posts to a small Cloudflare relay that files anonymous GitHub issues: see [tools/feedback-relay](tools/feedback-relay/README.md) |
| `media/` | Videos (vertical and widescreen), captions, GIF, share card, logo |
| `docs/SOURCES.md` | The source of every claim, with caveats |

## Keep it current

Re-check the vehicle list each model year, and the tariff table and its dated note on `why.html` whenever trade news breaks. Update "Facts checked" in every page's footer.

After changing anything in `css/` or `js/`, raise the `?v=` number on those files in all four pages. Otherwise returning visitors can get a new page with old styles for about 10 minutes.

## Traffic

Every page counts visits with GoatCounter, which uses no cookies. See the numbers at https://lookforthe2.goatcounter.com. A new page needs the same snippet before `</body>`.

## Rebuild the media

Edit `tools/video/scripts.json`, then:

```
pip install playwright edge-tts imageio-ffmpeg numpy
playwright install chromium
python tools/video/make.py
```

The narration is a synthetic voice from Microsoft's online speech service.

To change how a narration line is said without changing its caption, add `speak` to it in `tools/video/scripts.json`: `|` is a pause (`|0.8` sets its seconds), a take can start with a speed such as `-10%`, `+` joins two takes with no pause, and words in `[brackets]` are spoken to set the intonation, then cut. The voice ignores requests to stress a word, so find a phrasing where it does so by itself and join that take on.

The site is published by GitHub Pages at https://lookforthe2.ca. The `CNAME` file holds that address, so keep it. The DNS records are at Webnames.ca. If the address changes, update the `og:url` and `og:image` addresses in the four pages too.

## Tools used

Cohere North Mini Code 1.0 and Claude Code were used in the creation of this site.
