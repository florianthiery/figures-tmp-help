"""Draft for the deRSE26 revision (Fig. 7): Alligator in the federated Wikibase chublets-wikibase.de (Q811), redrawn sharp.

An excerpt of the item page: header with label, description and aliases, then statements with the federated
values marked as Wikidata. Data: the demo CSV item Q359 (= Q811 in chublets-wikibase.de, see
data/raw/wikibase-federation/usecases/chublets/idmap-chublets-wikibase.de.csv).
Produces: img/federated-item.svg / .png.  Runnable standalone: `python py/step_federated_item.py`"""
from __future__ import annotations
import csv, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_data  # noqa: E402
import model_graphics as g  # noqa: E402
from visuals_utils import INK, MUTED, tint  # noqa: E402

NAME = "federated-item"
SRC, TARGET_ID = "Q359", "Q811"
SHOWN = ["instance of", "collection", "copyright license", "developer"]
LINK, HEAD_BG = "#2a5db0", "#eaecf0"
W, XP, XV = 1060, 20, 300


def idmap():
    p = Path(__file__).resolve().parent.parent / "data/raw/wikibase-federation/usecases/chublets/idmap-chublets-wikibase.de.csv"
    return {r["source_id"]: r["target_id"] for r in csv.DictReader(open(p, encoding="utf8"))}


def build():
    assert idmap()[SRC] == TARGET_ID, "idmap changed"
    D = model_data.DEMO / "data" / "csv"
    ents = {e["id"]: e for e in model_data.read_csv(D / "entities.csv") + model_data.read_csv(model_data.STATIC_KERNEL / "entities.csv")}
    stm = [s for s in model_data.read_csv(D / "statements.csv") if s["subject"] == SRC]
    refs = defaultdict(set)
    for x in model_data.read_csv(D / "references.csv"):
        refs[x["sid"]].add(x["group"])
    by = defaultdict(list)
    for s in stm:
        by[ents[s["property"]]["label_en"]].append(s)
    e = ents[SRC]
    cv = g.Canvas()
    # header
    out = g.text(0, 34, e["label_en"], 28, bold=True, fill=INK)
    out += g.text(g.text_w(e["label_en"], 28, True) + 12, 34, f"({TARGET_ID})", 17, fill=MUTED)
    for i, ln in enumerate(g.wrap(e["description_en"], 14.5, 700)):
        out += g.text(0, 62 + 20 * i, ln, 14.5, fill=INK)
    out += g.text(0, 106, "Also known as: Alligator", 13.5, fill=MUTED)
    cv.add(out, 0, 0, W, 112)
    y = 140
    cv.add(g.text(0, y, "Statements", 24, bold=True, fill=INK), 0, y - 24, W, y + 6)
    y += 20
    for name in SHOWN:
        ss = by[name]
        h = 18 + 40 * len(ss)
        out = g.rect(0, y, W, h, fill="#ffffff", stroke="#c8ccd1", sw=1.5)
        out += g.rect(0, y, 270, h, fill=HEAD_BG, stroke="#c8ccd1", sw=1.5)
        out += g.text(XP, y + 28, name, 16, fill=LINK)
        yy = y + 8
        for s in ss:
            v = s["value"]
            ve = ents.get(v)
            text = ve["label_en"] if ve else v
            fed = bool(ve) and ve["origin"] == "wikidata-stub"
            out += g.text(XV, yy + 22, text, 16, fill=LINK)
            x = XV + g.text_w(text, 16) + 10
            if fed:
                svg, cw = g.chip(x, yy + 6, "Wikidata", 11.5, fill="#ffffff", stroke="#8a8f98", color="#444")
                out += svg
            n = len(refs.get(s["sid"], ()))
            if n:
                out += g.text(XV + 18, yy + 40, f"{n} reference" + ("s" if n > 1 else ""), 12.5, fill=LINK)
            yy += 40
        cv.add(out, 0, y, W, y + h)
        y += h + 16
    rest = len(stm) - sum(len(by[n]) for n in SHOWN)
    cv.add(g.text(0, y + 14, f"and {rest} more statements; values marked Wikidata are federated items that stay in Wikidata", 14, italic=True, fill=MUTED), 0, y, W, y + 22)
    return cv


if __name__ == "__main__":
    print(g.save(NAME, build()))
