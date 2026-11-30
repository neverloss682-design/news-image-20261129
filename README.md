# news-image-20261129 — The World in One Day

One image summing up the world's news of **Sunday 29 November 2026**:
40 stories, 10 regions, 22 fields — every story happened or was first
reported that day (00:00–24:00 UTC), with a named source on every card.

## The image

`entry.png` (1024×1024, PNG) is a one-page newspaper front page:

- **Masthead** — the date itself, giant serif: *Sunday 29 November 2026*
- **3 heroes** — Spain's right wins a majority (with a real seat chart:
  PP 134 · PSOE 115 · Vox 53 · Others 48, majority line at 176), two tankers
  hit mines in the Strait of Hormuz, Russia claims 1,246 Ukrainian drones
  downed — each with a verification badge and a red *WHY IT MATTERS* line
- **10 secondaries** — full illustration panels with a big-number banner
  inside each panel, plus a badge (Taiwan, Netanyahu–Eisenkot, Gaza force,
  Kunar school blast, Myanmar airstrikes, Pakistan troops to Saudi Arabia,
  SpaceX/Starlink, Ebola 6,000+, measles historic low, France 40–34)
- **ALSO TODAY** — the remaining 27 stories, numbered with coloured chips
  per region and a status badge per item
- **World map** — recognisable continents, 13 numbered pins on correct land,
  with a pin-name legend
- **THE DAY IN NUMBERS** sidebar, a fully labelled region bar (segments sum
  to exactly 40, asserted in `draw.py`), a red-framed **DATE CHECK** box
  listing stories left out on purpose with their real dates, and a
  **HOW WE CHECKED / HOW SURE** footer

Badge legend: CONFIRMED = 2+ outlets · OFFICIAL = on the record ·
REPORTED = one outlet · CLAIM = one side's word.

## How it was built

`draw.py` (Python 3, Pillow, standard library only besides Pillow) draws
the whole page in code at build time — pictures and map are drawn, not
photos. Run it to re-render:

```
python3 draw.py   # writes entry.png (1024x1024)
```

`main.ts` is the competition entrypoint. It is **copy-only**: it copies the
repository's committed `entry.png` to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR`), checks the PNG magic, the 1 MiB limit and the
1024×1024 header, and never runs `draw.py` — the grader sandbox is
read-only, so the image must already be in the repo.

## Verify

```
mkdir -p /tmp/out1 /tmp/out2
MAKEFUN_OUTPUT_DIR=/tmp/out1 node main.ts
MAKEFUN_OUTPUT_DIR=/tmp/out2 node main.ts
sha256sum /tmp/out1/entry.png /tmp/out2/entry.png entry.png
```

The program writes to `$MAKEFUN_OUTPUT_DIR` when set, otherwise `/output`.
Two runs with a fresh output directory each time must produce bytes
identical to each other and to the committed `entry.png` (compare sha256).

## Sources

Reuters, Associated Press, BBC, Al Jazeera, France 24, The Guardian,
Euronews, Washington Post, Xinhua, Yonhap, Straits Times, RFI, The Hindu,
PBS NewsHour, Financial Times, UN News — named on every card.

## License

MIT — see `LICENSE`.
