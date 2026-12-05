[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/velour-willow471/world-today-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/velour-willow471/world-today-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World Today — Saturday, 5 December 2026

A newspaper front page that sums up the world news of Saturday
5 December 2026 in one image. Entry for the make.fun competition
[`news-image-20261205`](https://make.fun/bounty/news-image-20261205) ("Sum up 5 December's world news in one image").

## What the image shows

Four verified stories from 5 December 2026, each with its own drawn
scene, headline and sub-headline:

1. **PAKISTAN — Hostages seized at copper mine.**
   Militants stormed Barrick's Reko Diq copper-gold camp in
   Balochistan; a rescue operation is under way.
2. **MIDDLE EAST — US F-16 down off Iran.**
   The jet went down near the Strait of Hormuz; the pilot was rescued
   by a drone boat; the cause is unclear.
3. **UNITED STATES — Firing squad at Fort Hood.**
   The US military's first execution since 1961: Nidal Hasan faces a
   firing squad, set for 1 p.m. today.
4. **SPACE — Spy satellites set to launch.**
   A SpaceX Falcon 9 is to lift the NROL-132 reconnaissance
   satellites from Vandenberg, California.

Every story was checked against at least two independent sources
before it was drawn; see HANDOFF.md for the source list and the
date notes (two of the four stories broke late on 4 December in US
time and were the morning's news on 5 December in Europe and Asia).

## How to run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` is pure Python 3 standard library (no network, no fonts on
disk, no third-party packages). It draws the page with a 5x7 bitmap
font defined in the file and encodes the PNG by hand. The output is
`out/entry.png`: 1024x1024, about 19 KB, byte-identical on every run
(verified: two runs produced the same SHA-256).

## Files

- `main.py` — the entry program (the only code file)
- `README.md` — this file
- `HANDOFF.md` — verified story list, sources, verification log
- `LICENSE` — MIT License, as shipped in the competition kit
