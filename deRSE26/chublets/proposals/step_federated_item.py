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
import os
import model_data  # noqa: E402
DEMO = Path(os.environ.get("CHUBLETS_DEMO", model_data.DEMO))   # current demo repository (the vendored snapshot may be older)
import model_graphics as g  # noqa: E402
from visuals_utils import INK, MUTED, tint  # noqa: E402

NAME = "federated-item"
SRC, TARGET_ID = "Q359", "Q811"
SHOWN = ["instance of", "collection", "copyright license", "developer"]
LINK, HEAD_BG = "#2a5db0", "#eaecf0"
W, XP, XV = 1060, 20, 300


def item_statements(D, item):
    """Statements of an item as the static copy shows them: its own, then those of the entries merged into it (merges.csv);
    item values that were merged away point to their target; duplicates collapse and keep references and qualifiers of both."""
    import csv as _csv
    mp = D / "merges.csv"
    rows = list(_csv.DictReader(open(mp, encoding="utf8"))) if mp.exists() else []
    to = {r["from"]: r["to"] for r in rows if r.get("from")}
    subj = [item] + [r["from"] for r in rows if r.get("to") == item and r.get("from")]
    seen, out = {}, []
    for sb in subj:
        for s in model_data.read_csv(D / "statements.csv"):
            if s["subject"] != sb:
                continue
            v = to.get(s["value"], s["value"])
            key = (s["property"], v)
            if key in seen:
                seen[key]["_sids"].append(s["sid"])
                continue
            s = dict(s, value=v, _sids=[s["sid"]])
            seen[key] = s; out.append(s)
    return out

def idmap():
    p = Path(__file__).resolve().parent.parent / "data/raw/wikibase-federation/usecases/chublets/idmap-chublets-wikibase.de.csv"
    return {r["source_id"]: r["target_id"] for r in csv.DictReader(open(p, encoding="utf8"))}


def logo(x, y, h):
    import base64, io
    from PIL import Image
    im = Image.open(DEMO / "assets" / "logo.png").convert("RGBA")
    w = int(im.size[0] * h / im.size[1])
    im = im.resize((w * 3, h * 3))
    buf = io.BytesIO(); im.save(buf, "PNG")
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>', w


def tri(x, y, size=6, down=False, fill=LINK):
    pts = f"{x},{y} {x + 2 * size},{y} {x + size},{y + size * 1.1}" if down else f"{x},{y} {x},{y + 2 * size} {x + size * 1.1},{y + size}"
    return f'<polygon points="{pts}" fill="{fill}"/>'


def pencil(x, y):
    return f'<polygon points="{x},{y + 10} {x + 2},{y + 6} {x + 9},{y - 1} {x + 12},{y + 2} {x + 5},{y + 9}" fill="#444"/>'


def build():
    assert idmap()[SRC] == TARGET_ID, "idmap changed"
    D = DEMO / "data" / "csv"
    ents = {e["id"]: e for e in model_data.read_csv(D / "entities.csv") + model_data.read_csv(model_data.STATIC_KERNEL / "entities.csv")}
    stm = item_statements(D, SRC)
    refs = defaultdict(set)
    for x in model_data.read_csv(D / "references.csv"):
        refs[x["sid"]].add(x["group"])
    by = defaultdict(list)
    for s in stm:
        by[ents[s["property"]]["label_en"]].append(s)
    e = ents[SRC]
    cv = g.Canvas()
    # --- Wikibase interface: tabs, title, description (drawn in the style of the Wikibase item page)
    bar = ""
    for dy in (6, 14, 22):
        bar += g.line([(0, dy), (22, dy)], INK, sw=2.4)
    lg, lw = logo(36, -4, 42)
    bar += lg + g.text(36 + lw + 8, 22, "Chublets", 17, bold=True, fill="#6a4fa3")
    bar += g.rect(230, 0, 520, 30, fill="#ffffff", stroke="#8a8f98", sw=1.5)
    bar += g.text(248, 21, "Search Chublets", 14, fill="#72777d") + g.rect(660, 0, 90, 30, fill="#f8f9fa", stroke="#8a8f98", sw=1.5)
    bar += g.text(705, 21, "Search", 14, bold=True, fill=INK, anchor="middle")
    out = g.text(0, 20, "Item", 14, fill=INK) + g.text(g.text_w("Item", 14) + 22, 20, "Discussion", 14, fill=LINK)
    out += g.line([(0, 30), (g.text_w("Item", 14), 30)], INK, sw=2)
    rx = W
    for lab, act in (("Tools", False), ("View history", False), ("Read", True)):
        if lab == "Tools":
            rx -= 14
            out += tri(rx - 12, 14, 4.5, down=True, fill=INK)
            rx -= 12
        w = g.text_w(lab, 14)
        out += g.text(rx - w, 20, lab, 14, fill=INK if act else LINK)
        if act:
            out += g.line([(rx - w, 30), (rx, 30)], INK, sw=2)
        rx -= w + 22
    out += g.line([(0, 32), (W, 32)], "#c8ccd1", sw=1)
    out += g.text(0, 84, e["label_en"], 30, bold=True, fill=INK)
    out += g.text(g.text_w(e["label_en"], 30, True) + 12, 84, f"({TARGET_ID})", 17, fill=MUTED)
    for i, ln in enumerate(g.wrap(e["description_en"], 14.5, 720)):
        out += g.text(0, 118 + 20 * i, ln, 14.5, fill=INK)
    out += g.text(0, 162, "Alligator", 14.5, fill=MUTED)
    out += tri(2, 186, 4.5, down=True) + g.text(18, 194, "In more languages", 13, fill=LINK)
    out += g.text(W - 26 - g.text_w("edit", 13.5), 118, "edit", 13.5, fill=LINK) + pencil(W - 24 - g.text_w("edit", 13.5) - 18, 108)
    out = '<g transform="translate(0,8)">' + bar + "</g>" + '<g transform="translate(0,64)">' + out + "</g>"
    cv.add(out, 0, 0, W, 268)
    y = 308
    cv.add(g.text(0, y, "Statements", 26, bold=True, fill=INK), 0, y - 26, W, y + 6)
    y += 22
    for name in SHOWN:
        ss = by[name]
        h = 54 * len(ss) + 34
        out = g.rect(0, y, W, h, fill="#ffffff", stroke="#c8ccd1", sw=1.5)
        out += g.rect(0, y, 270, h, fill=HEAD_BG, stroke="#c8ccd1", sw=1.5)
        out += g.rect(270, y + h - 34, W - 270, 34, fill=HEAD_BG, stroke="none")
        out += g.text(XP, y + 30, name, 16, fill=LINK)
        yy = y
        for k, s in enumerate(ss):
            v = s["value"]
            ve = ents.get(v)
            text = ve["label_en"] if ve else v
            fed = bool(ve) and ve["origin"] == "wikidata-stub"
            if k:
                out += g.line([(270, yy), (W, yy)], "#e1e3e7", sw=1)
            for dy in (14, 22, 30):   # drag handle
                out += f'<circle cx="{XV - 24}" cy="{yy + dy}" r="2" fill="#777"/>'
            out += g.text(XV - 8, yy + 26, text, 16, fill=LINK)
            x = XV - 8 + g.text_w(text, 16) + 10
            if fed:
                svg, cw = g.chip(x, yy + 10, "Wikidata", 11.5, fill="#ffffff", stroke="#8a8f98", color="#444")
                out += svg
            out += g.text(W - 56, yy + 26, "edit", 13.5, fill=LINK) + pencil(W - 76, yy + 15)
            n = sum(len(refs.get(x, ())) for x in s["_sids"])
            lab = f"{n} reference" + ("s" if n > 1 else "") if n else "0 references"
            out += tri(XV + 4, yy + 36, 4.5) + g.text(XV + 16, yy + 46, lab, 12.5, fill=LINK)
            yy += 54
        out += g.text(W - 20, yy + 22, "+ add value", 13.5, fill=LINK, anchor="end")
        cv.add(out, 0, y, W, y + h)
        y += h + 16
    rest = len(stm) - sum(len(by[n]) for n in SHOWN)
    cv.add(g.text(0, y + 14, f"and {rest} more statements. Values marked Wikidata are federated items that stay in Wikidata.", 14, italic=True, fill=MUTED), 0, y, W, y + 22)
    return cv


def flatten(name):
    """PNG of the redrawn figures of this revision: always on a white background."""
    from PIL import Image
    p = Path(__file__).resolve().parent.parent / "img" / f"{name}.png"
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    bg.convert("RGB").save(p)


if __name__ == "__main__":
    print(g.save(NAME, build()))
    flatten(NAME)
