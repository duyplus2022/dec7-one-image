![news-image-20261207](https://make.fun/badge/news-image-20261207.svg)
![rank](https://make.fun/badge/news-image-20261207/duyplus2022/dec7-one-image/rank.svg)
![reward](https://make.fun/badge/news-image-20261207/duyplus2022/dec7-one-image/reward.svg)

# 7 December 2026 World News in One Image

Entry for [Sum up 7 December's world news in one image](https://make.fun/bounty/news-image-20261207) — an illustrated newspaper front page, "THE WORLD IN ONE DAY", summing up Monday, 7 December 2026 in twelve verified stories from six continents.

Lead story: NASA unveils the first images from the Nancy Grace Roman Space Telescope at AGU26 in San Francisco. Also covered: the central-bank super-week, UN sessions on Myanmar and bio-weapons talks, six tanker attacks off the UAE with Brent near $91.60, Bitcoin near $46,500 after a 20% weekly slide, the Guinea-Bissau vote tally and clashes in eastern DRC, a new WHO/UNICEF child-wasting guide, the Tokyo minerals forum and Singapore SICC-13, the RBA's December meeting, Colombia's Dia de las Velitas, SpaceX's OneWeb-21 window, and the 85th anniversary of Pearl Harbor.

## How it is built

`main.py` (Python 3.13, standard library only) draws the whole 1024x1024 image in code — a bitmap font defined in the file, hand-drawn icons and a world-map strip with twelve numbered pins — and writes exactly one file, `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`). It runs offline and is fully deterministic: two runs produce byte-identical output.

Run it with:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
