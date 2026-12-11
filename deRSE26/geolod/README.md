# geolod: figures of "Two Sides of the FAIR4RS Coin" (deRSE26 / ECEASST)

Comparison gallery of the figures of the paper on the geo-lod pipeline (Thiery & Schenk): submitted version (v1) next to the revised version (v2), with captions and notes.
Unlike `../geographs`, the figures are not built here: they are made in the geo-lod project and come with the paper repository (`img/paper-*.png`). This folder only collects them for review.

## Layout

| Path | Content |
|---|---|
| `figures.yaml` | one entry per submitted figure (number as in the submitted PDF), its new counterpart, status and notes; `additions` are figures that are new in the revision |
| `captions_old.yaml`, `captions.yaml` | captions of v1 and v2, read from `sections/*.tex` of the two paper repositories (generated, do not edit) |
| `gallery/old/` | the submitted figures, downsized to 1600 px wide (JPEG) |
| `out/` | the new figures as used in the paper (PNG) |
| `prep_from_paper.py` | fills `gallery/old/`, `out/` and both caption files from the two paper repositories |
| `build_gallery.py` | builds `docs/derse26_geolod/index.html` (self-contained, fonts and images are copied next to it) and the start page `docs/index.html` via `../build_index.py` |

Gallery: `docs/derse26_geolod/index.html` (GitHub Pages: folder `/docs`).

## Run (Windows cmd, one line)

```
cd /d C:\git\figures-tmp-help\deRSE26\geolod && pip install pillow pyyaml && python prep_from_paper.py --v1 C:\git\derse26-eceasst-twosidescoin_v1 --v2 C:\git\derse26-eceasst-twosidescoin_v2 && python build_gallery.py
```

If only `figures.yaml` (notes, mapping) changed, `python build_gallery.py` is enough.

## Figures (numbers as in the submitted PDF)

| Submitted | New (revised number) | Change |
|---|---|---|
| Fig. 1 coin | `paper-coin` (Fig. 2) | AI-generated picture replaced by a drawn one |
| Fig. 2 pipeline outputs | `paper-fig2` (Fig. 5) | redrawn on a vertical age axis, five EPICA series and four SISAL profiles |
| Fig. 3 taxonomy | `paper-taxonomy` (Fig. 6) | read from the ontology files, 47 classes |
| Fig. 4 EPICA instance | `paper-epica-instance` (Fig. 7) | two panels |
| Fig. 5 SISAL instance | `paper-sisal-instance` (Fig. 8) | two panels |
| Fig. 6, Fig. 7 OntDoc screenshots | `paper-crosswalk` (Fig. 9) | two screenshots replaced by one crosswalk figure |
| Fig. 8 reconstruction | `paper-epica-series` (Fig. 10) | methane only |
| Fig. 9 SISAL map | `paper-sisal-map` (Fig. 11) | 365 caves |
| Fig. 10, Fig. 11 CI maps | `paper-ci-map` (Fig. 12) | two maps merged into one |
| Fig. 12 CI instance | `paper-ci-eruption` (Fig. 13) | two panels |
| (new) | `paper-crm-family` (Fig. 1), `paper-workflow` (Fig. 3), `paper-mis-depths` (Fig. 4), `paper-linked-graph` (Fig. 14) | new in the revision |

## Sources

- v1: `florianthiery/derse26-eceasst-twosidescoin_v1` (submitted version, `img/`)
- v2: `florianthiery/derse26-eceasst-twosidescoin_v2` (revised version, `img/paper-*.png`, commit ac89b8c of 2 Dec 2026)
