[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/huahhhas/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/huahhhas/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Image — Saturday 5 December 2026

A small Python program (standard library only, no network access at run time)
that draws one 1024×1024 picture summarising the world news of
**Saturday 5 December 2026** — a newspaper-style front page with the day's
six biggest stories, each with a short headline and a hand-drawn pictogram.

![The world news of 5 December 2026 in one image](entry.png)

## The six stories

| # | Story |
|---|-------|
| 1 | **Bitcoin slides below $50,000** — crypto fear hits a record low as the coin falls under $50k. |
| 2 | **Fort Hood execution goes ahead** — the US Supreme Court clears the first US Army execution in 65 years. |
| 3 | **Bolton jailed for six months** — the ex-Trump adviser is sentenced over classified material. |
| 4 | **Blast hits troops in Lebanon** — a grenade attack wounds soldiers amid Hezbollah protests. |
| 5 | **Kyiv hit as 25 killed in strikes** — Russian attacks damage the German embassy in Kyiv. |
| 6 | **Chess: Game 9 ends in a draw** — Sindarov still leads Gukesh 5.5–3.5 in Geneva. |

Sources: BBC, Reuters, WSJ, Al Jazeera, The Hindu — 5 December 2026.

## Run it

```sh
python3 main.py            # writes entry.png in the current directory
python3 main.py out.png    # or any path you like
```

The output is deterministic: two runs produce a byte-identical PNG
(17,846 bytes, SHA-256
`bff4eb5eaf1d1beedd7043b1fb65b28cde8f09d30678be69676db00c72f56ad0`).

## How it works

`main.py` draws everything itself: a tiny built-in 5×7 bitmap font for the
text, simple shape primitives (rectangles, lines, circles, triangles) for
the masthead and the six pictograms, and a hand-rolled PNG encoder
(`zlib` + `struct`, filter 0, compression level 9). No images are copied
in and nothing is fetched at run time.

## Licence

MIT — see [LICENSE](LICENSE).
