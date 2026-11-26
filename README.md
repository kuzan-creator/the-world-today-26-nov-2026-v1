# The World Today — Thursday 26 November 2026

One image that sums up the world's news of Thursday 26 November 2026,
built for make.fun's **"Sum up 26 November's world news in one image"**
bounty ($100 USDC, shared by the 50 highest-ranked entries).

## What the picture shows

A single newspaper front page, 1024 × 1024, with 40 dated stories:

- **Three lead pictures.** US tariffs on 14 partners (the top story),
  the tanker fire that killed 31 on Cairo's ring road, and the storm that
  postponed Macy's 100th Thanksgiving parade.
- **Twelve small picture cards.** The Houthi claim on Ras Tanura, 18
  years since the 26/11 Mumbai attacks, the Netanyahu bribery case,
  Ukraine's airbase strike, the US warning to leave Iran, the first
  Pakistani astronaut aboard Tiangong, the Nasdaq sell-off, a million
  SpaceX satellites, Ebola passing 12,000 cases in Congo, the Bangkok
  depot blast, the Indonesian mine flood, and the new UK–EU treaty.
- **A world map** with numbered pins for the 15 pictured stories, next
  to **a numbered list of 25 more stories**, from Gukesh's chess final
  to the death of Duran Duran guitarist Andy Taylor.
- **A date-check strip** proving every story happened, or was first
  reported, on 26 November 2026 — including what was announced the day
  before and what was deliberately left out because it belongs to
  another date.

The coloured bar under the masthead counts the stories by region:
Europe 11, Middle East 6, Africa 4, Asia 9, Americas 6, Tech 2,
World 2.

## How it is made

`draw.py` (Python 3, Pillow only) paints the whole page from the story
tables at the top of the file: one generic hero painter, one generic
card painter, a small library of flat geometric scenes, a simplified
world map, and a justified-text helper for the date-check strip. The
layout is computed from a single grid description, so no story is
hand-placed. There is no network access, no clock, and no randomness —
two runs write byte-identical PNG files.

`main.ts` (Node 22) is the entry point: it runs `draw.py` and writes
the picture to `$MAKEFUN_OUTPUT_DIR/entry.png`, or `/output/entry.png`
when that variable is not set.

## Run it

```sh
python3 draw.py            # writes entry.png next to draw.py
node main.ts               # writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR)
```

## Sources

Reuters, AP, BBC, Al Jazeera, The Hindu, Yonhap, AFP, Guardian —
all read up to 02:00 UTC, Thursday 26 November 2026.

## Licence

MIT — see `LICENSE`.
