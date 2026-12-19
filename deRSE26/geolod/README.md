# geolod: figures of "Two Sides of the FAIR4RS Coin" (deRSE26 / ECEASST)

Comparison gallery of the figures of the paper on the geo-lod pipeline (Thiery & Schenk): submitted version (v1) next to the revised version (v2), with captions and notes.
The paper figures are made in the geo-lod project and come with the paper repository (`img/paper-*.png`); this folder collects them for review. Proposals for new or reworked figures are built here (`figs.py`, same house style as `../geographs`, whose building blocks it imports) and shown in the gallery as *Proposal* next to the figure they would replace.

## Layout

| Path | Content |
|---|---|
| `figures.yaml` | one entry per submitted figure (number as in the submitted PDF), its new counterpart, status and notes; `additions` are figures that are new in the revision |
| `captions_old.yaml`, `captions.yaml` | captions of v1 and v2, read from `sections/*.tex` of the two paper repositories (generated, do not edit) |
| `gallery/old/` | the submitted figures, downsized to 1600 px wide (JPEG) |
| `out/` | the new figures as used in the paper (PNG) |
| `prep_from_paper.py` | fills `gallery/old/`, `out/` and both caption files from the two paper repositories |
| `figs.py`, `prep_mis.py`, `data/` | proposals built here: `python figs.py mis_model` (MIS modelling figure, data cut from the geo-lod graph by `prep_mis.py`); `captions_proposed.yaml` holds their captions |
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
| Proposal | `mis_model` | replaces `paper-mis-depths` (v2 Fig. 4) |
| (new) | `paper-crm-family` (Fig. 1), `paper-workflow` (Fig. 3), `paper-mis-depths` (Fig. 4), `paper-linked-graph` (Fig. 14) | new in the revision |

## Sources

- v1: `florianthiery/derse26-eceasst-twosidescoin_v1` (submitted version, `img/`)
- v2: `florianthiery/derse26-eceasst-twosidescoin_v2` (revised version, `img/paper-*.png`, commit ac89b8c of 2 Dec 2026)

## Additional CI figures (December 2026)
`python figs.py ci_campania ci_eifel` builds `out/ci_campania.*` (Campania map and Castelcivita Cave in the graph) and `out/ci_eifel.*` (West Eifel map on GÜK250, schematic cores AU3/AU4/DE3, Auel Maar close-up, AU3 in the graph). Inputs: `data/ci_findspots.ttl`, `data/osm_*.json` (see `data/overpass_queries.md`), `data/wevf_geology.json`. The MIS modelling figure (`mis_model`) is kept as a reserve for an appendix.

## Overview map of all CI findspots (December 2026)
`python prep_dem_region.py` loads the Terrain Tiles (about 70 tiles, cached in `data/dem_cache/`) and writes `data/dem_region.json`; `python figs.py ci_region` builds `out/ci_region.*` (all 74 tephra findspots, great-circle distance rings, shaded relief, no archaeology). Without the relief file the map is drawn without relief.
