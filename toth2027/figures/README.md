# figures.py: figures for the ToTh 2027 extended abstract

Builds `out/fig*.svg` and `out/fig*.png` (Fira Sans, 1760 px wide, English, no title or footer inside the figure). Fonts and the drawing toolkit (`svgkit.py`, `fira.py`) are included.

## Setup and run (Windows cmd, one line)

```
cd /d C:\git\figures-tmp-help\toth2027\figures && pip install resvg_py pillow && python figures.py
```

## Figures

- `fig1_three_stations`: one term (Ogham stone) on its way through three stations. Station one: the term emerges (R1 Meaning; grown and designed source vocabularies, labels and definition). Station two: the term is anchored (R2 Anchor; CRM class and `P2 has type`; holy well against water well as a decision about essential characteristics). Station three: the term becomes findable (R3 Findability; registry record, facet search). Bottom bar: the SHACL gate over all three requirements.

All edge labels are CIDOC CRM properties (P1, P2, P70, P71, P129) as amber chips centred on the arrows. Colours: term purple, CRM class orange, record or label grey, source vocabulary light green, property amber.

## Status

First draft. The class anchors for holy well (E26) and water well (E25) follow the decisions of 2026-11-18 in the `wd-` satellites; check them against the current `data/crm.csv` before the paper is submitted.
