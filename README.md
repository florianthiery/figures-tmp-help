# figures-tmp-help

Working repository for figures that are made and checked in the open (deRSE26, CAA 2026, DH 2027, MOSAIC 2026). The published pages are in `docs/` (GitHub Pages, folder `/docs`); the start page lists every gallery and overview.

| Folder | Content | Page in `docs/` |
|---|---|---|
| `deRSE26/geographs`, `deRSE26/geolod` | figures of the two deRSE26 / ECEASST papers, submitted and new | `derse26_geographs`, `derse26_geolod` |
| `caa2026_chublets-software` | figures of the chublets.software contribution | `caa2026_chublets` |
| `dh2027` | poster abstract and short paper | `dh2027` |
| `mosaic2026` | slide figures for the MOSAIC Winter School | `mosaic2026` |
| `toth2027/figures` | figures of the ToTh 2027 extended abstract (Words that Hold the Graph Together) | not yet in `docs/` |
| `aiucd2027/figures` | draft figures of the AIUCD 2027 proposal | not yet in `docs/` |
| `docs/caa2026_crosswalks`, `docs/caa2026_dragons` | figure lists of the two CAA 2026 proceedings papers (hand-maintained) | same names |
| `docs_build` | `build_site.py`: start page, overviews of mosaic2026 and chublets, link back to the start page on every gallery | `index.html` |

## Rebuild the site (Windows cmd, one line)

```
cd /d C:\git\figures-tmp-help\docs_build && pip install pillow pyyaml && python build_site.py
```

The gallery scripts (`deRSE26/*/build_gallery.py`, `dh2027/build_gallery.py`) call `build_site.py` at the end, so the start page stays current after each of them.
