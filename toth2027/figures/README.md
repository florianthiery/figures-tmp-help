# figures.py: figures for the ToTh 2027 extended abstract

Builds `out/fig*.svg` and `out/fig*.png` (Fira Sans, 1760 px wide, English, no title or footer inside the figure). Fonts and the drawing toolkit (`svgkit.py`, `fira.py`) are included.

## Setup and run (Windows cmd, one line)

```
cd /d C:\git\figures-tmp-help\toth2027\figures && pip install resvg_py pillow && python figures.py
```

## Figures

- `fig1_four_stations`: the biography of one Ogham stone in four stations. Station one: community hubs (Wikidata item, OSM node, EpiDoc edition; the hub term `Ogham stone` typed by `P2 has type` and anchored to `crm:E22`; holy well (E26) against water well (E25) as the contrast), bound by wikibase-static. Station two: the stone as a FAIR Digital Object (registry record `P70 documents` the FDOx bundle, which `P138 represents` the stone; keywords are `skos:Concept` below `crm:E28`, never `crm:E55`). Station three: a designed ontology (LEGO pyramid; the interpretation `P129 is about` the model, the brick term typed by `P2 has type`). Station four: the SHACL gate (shapes `P67 refers to` the graph, the validation report `P129 is about` it).
- `fig1_three_stations`: the earlier three-station draft (R1 Meaning, R2 Anchor, R3 Findability), kept for reference; superseded.

All edge labels are CIDOC CRM properties (P2, P67, P70, P129, P138) as amber chips centred on the arrows. Colours: term purple, CRM class orange, real object green, record or file grey, property amber. Not yet checked against the CRM and CRMinf scope notes: the domains of P138 (E36 Visual Item) and of P67 and P129 for the CRMinf classes.

## Status

First draft. The class anchors for holy well (E26) and water well (E25) follow the decisions of 2026-11-18 in the `wd-` satellites; check them against the current `data/crm.csv` before the paper is submitted.
