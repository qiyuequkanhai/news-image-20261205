# The World Today — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/qiyuequkanhai/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/qiyuequkanhai/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

SPDX-License-Identifier: MIT

A one-page newspaper front page summing up Saturday 5 December 2026 —
drawn entirely by hand in code. No photos, no downloaded assets, no
libraries: `tools/build_image.py` (pure Python standard library) draws
every pixel itself — its own 5×7 bitmap font, its own filled-polygon and
circle routines, its own PNG encoder — and writes a deterministic
1024×1024 `entry.png`. `main.py` copies that committed image into
`$MAKEFUN_OUTPUT_DIR` and writes nowhere else.

## Design

The page is a classic broadsheet front page on newsprint cream:

- **Masthead** — "THE WORLD TODAY" over the date line, double rule.
- **Lead story, Pakistan** — the Reko Diq mine attack, with a hand-drawn
  desert scene: dusk sun, ridges, spoil heaps, a mine headframe with its
  conveyor and a red warning beacon.
- **Strait of Hormuz** — a jet silhouette over a dusk sea, waves drawn
  from sine curves, and the small rescue boat that picked the pilot up.
- **Fujian tunnel fire** — a tunnel mouth in the dark, flames in three
  colours, smoke curling out, road markings below.
- **Markets strip** — Friday's closes as horizontal bars: S&P 500
  −1.47%, Nasdaq −2.37%, Dow −0.77%, Nikkei −2.70%, gold +0.33%, and the
  November jobs miss (−6,000 against +90,000 expected).
- **Kyiv and climate** — the Russian strikes on the Ukrainian capital,
  and a hand-drawn globe for the record El Niño.
- **Footer** — the Gambia presidential election, and the sources line.

## Stories (all verified on 5 December 2026)

1. **Militants seize hostages at Pakistan's Reko Diq mine** — gunmen
   attacked Barrick Mining's Reko Diq copper-gold project in Balochistan,
   killing five people and taking about two dozen workers hostage,
   including foreign nationals; security forces launched a rescue
   operation. Sources: Reuters, WION.
2. **US F-16 crashes near the Strait of Hormuz; pilot rescued** — the jet
   went down on Friday and the pilot ejected off Oman's coast, picked up
   by a US drone boat; Iran's military said the jet was mistakenly shot
   down by another US F-16. Sources: Reuters (Wall Street Journal report),
   WION.
3. **Truck fire in Fujian highway tunnel kills 26** — a semi-trailer
   caught fire inside the Jikeng Tunnel on the Shenyang–Haikou Expressway
   late on Friday; heavy smoke trapped vehicles behind it. Source: Reuters
   (CCTV).
4. **US employers cut 6,000 jobs in November; stocks fall** — nonfarm
   payrolls fell 6,000 against 90,000 expected; unemployment eased to
   4.0%; the S&P 500 closed down 1.47% and the Nasdaq 2.37%.
   Sources: Reuters, US Bureau of Labor Statistics.
5. **Russian strikes kill four in Kyiv** — missiles hit Kyiv and Kaniv as
   winter arrives; the EU said recent strikes on civilians could amount
   to war crimes. Sources: euronews, One Turn.
6. **UN: this El Niño is the strongest on record** — the UN weather agency
   (WMO) said this year's El Niño is the strongest since records began in
   1950. Source: One Turn.
7. **Gambians vote in a presidential election** — voters went to the polls
   on President Barrow's bid for a third term. Source: One Turn.

## How to build

```sh
python3 tools/build_image.py   # writes entry.png (1024x1024, <= 1 MiB)
```

Run it twice and the bytes are identical — no randomness, no clock, no
network. Then:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # copies entry.png there
```

## Files

- `main.py` — entry point; copies `entry.png` to `$MAKEFUN_OUTPUT_DIR`.
- `entry.png` — the front page, 1024×1024.
- `tools/build_image.py` — the generator (stdlib only, deterministic).
- `LICENSE` — MIT.
