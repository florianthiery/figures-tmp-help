"""Draft for the deRSE26 revision (Fig. 8): Alligator (Q359) in the static copy (wikibase-static), redrawn after its page.

Colours and layout follow the stylesheet of wikibase-static (berry accent, cream background, light sidebar with the raven),
so that the figure is clearly not a Wikibase page. Data: the demo repository (CHUBLETS_DEMO, default model_data.DEMO).
Produces: img/static-page.svg / .png.  Runnable standalone: `CHUBLETS_DEMO=/path/to/chublets-wikibase-demo python py/step_static_page.py`"""
from __future__ import annotations
import base64, csv, io, os, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_data  # noqa: E402
import model_graphics as g  # noqa: E402

NAME = "static-page"
ITEM = "Q359"
DEMO = Path(os.environ.get("CHUBLETS_DEMO", model_data.DEMO))
BG, SURF, HEAD, TEXT, MUTED, BORDER, SOFT = "#FBF7F4", "#FFFFFF", "#EFE3DC", "#2B1B24", "#6A5560", "#C9B7AE", "#E0D2CA"
PRIMARY, LINK, DOT = "#8E3A63", "#7A3157", "#C2B0A8"
SB, W = 150, 1060
SHOWN = ["instance of", "Wikidata equivalent", "collection", "developer", "readable file format", "writable file format"]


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

def logo(x, y, h):
    from PIL import Image
    im = Image.open(DEMO / "assets" / "logo.png").convert("RGBA")
    w = int(im.size[0] * h / im.size[1])
    im = im.resize((w * 2, h * 2))
    buf = io.BytesIO(); im.save(buf, "PNG")
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'


def tri(x, y, s=4):
    return f'<polygon points="{x},{y} {x},{y + 2 * s} {x + s * 1.2},{y + s}" fill="{MUTED}"/>'


def build():
    D = DEMO / "data" / "csv"
    ents = {e["id"]: e for e in model_data.read_csv(D / "entities.csv") + model_data.read_csv(model_data.STATIC_KERNEL / "entities.csv")}
    stm = item_statements(D, ITEM)
    refs = defaultdict(set)
    for x in model_data.read_csv(D / "references.csv"):
        refs[x["sid"]].add(x["group"])
    qual = defaultdict(list)
    for x in model_data.read_csv(D / "qualifiers.csv"):
        qual[x["sid"]].append(x)
    by = defaultdict(list)
    for s in stm:
        by[ents[s["property"]]["label_en"]].append(s)
    prop_id = {ents[s["property"]]["label_en"]: s["property"] for s in stm}
    idmap = {r["source_id"]: r["target_id"] for r in csv.DictReader(open(DEMO / "data/counterpart/idmap-chublets-wikibase.de.csv", encoding="utf8"))}
    e = ents[ITEM]
    cv = g.Canvas()
    MX, MW = SB + 24, W - SB - 24 - 20
    out = g.rect(0, 0, W, 2000, fill=BG)
    # page frame: sidebar, top line
    out = g.rect(0, 0, W, 4, fill=PRIMARY)
    cv.add(out, 0, 0, W, 4)
    cv.add(logo(24, 20, 96), 0, 0, SB, 130)
    nav = ""
    for i, t in enumerate(["Home", "Items", "Overview", "Properties", "SPARQL", "Query"]):
        nav += g.text(18, 170 + 24 * i, t, 14, fill=LINK)
    cv.add(nav, 0, 150, SB, 320)
    # tabs, search, switches
    top = g.rect(MX, 14, 54, 30, fill="#ffffff", stroke=BORDER, sw=1.2, rx=3) + g.text(MX + 27, 35, "Item", 13.5, fill=TEXT, anchor="middle")
    top += g.rect(MX + 300, 8, 72, 36, fill="#ffffff", stroke=BORDER, sw=1.2, rx=3) + g.text(MX + 336, 33, "Read", 13.5, fill=TEXT, anchor="middle")
    top += g.text(MX + 410, 33, "Source rows", 13.5, fill=LINK)
    top += g.rect(MX + 530, 14, 210, 28, fill="#ffffff", stroke=BORDER, sw=1.2, rx=3) + g.text(MX + 542, 34, "Search", 13.5, fill=MUTED)
    top += g.rect(MX + 752, 18, 60, 22, fill="#ffffff", stroke=BORDER, sw=1.2, rx=3) + g.text(MX + 782, 34, "Light", 12, fill=TEXT, anchor="middle")
    top += g.rect(MX + 820, 16, 34, 26, fill=PRIMARY, rx=3) + g.text(MX + 837, 34, "EN", 12.5, fill="#ffffff", anchor="middle")
    top += g.rect(MX + 854, 16, 34, 26, fill="#ffffff", stroke=BORDER, sw=1.2, rx=3) + g.text(MX + 871, 34, "DE", 12.5, fill=TEXT, anchor="middle")
    cv.add(top, MX, 8, W, 46)
    # title, description, links
    ty = 96
    t = g.text(MX, ty, e["label_en"], 32, fill=PRIMARY) + g.text(MX + g.text_w(e["label_en"], 32) + 10, ty, f"({ITEM})", 17, fill=MUTED)
    t += g.line([(MX, ty + 12), (W - 20, ty + 12)], BORDER, sw=1.2)
    for i, ln in enumerate(g.wrap(e["description_en"], 15, MW)):
        t += g.text(MX, ty + 42 + 23 * i, ln, 15, fill=TEXT)
    yy = ty + 42 + 23 * 2 + 18
    t += g.text(MX, yy, "Download:", 13, fill=MUTED) + g.text(MX + 76, yy, "RDF (Turtle)", 13.5, fill=LINK) + g.text(MX + 170, yy, "JSON", 13.5, fill=LINK) + g.text(MX + 224, yy, "Copy concept URI", 13.5, fill=LINK)
    yy += 38
    t += g.text(MX, yy, "The same entity in chublets-wikibase.de:", 15, fill=MUTED) + g.text(MX + g.text_w("The same entity in chublets-wikibase.de:", 15) + 8, yy, idmap[ITEM], 15, fill=LINK)
    yy += 36
    t += g.text(MX, yy, "CIDOC CRM class:", 13.5, fill=MUTED) + g.text(MX + 122, yy, "crmdig:D14_Software", 12.5, fill=TEXT) + g.text(MX + 262, yy, "(from software)", 13.5, fill=MUTED)
    yy += 36
    t += tri(MX, yy - 9) + g.text(MX + 12, yy, "In other languages", 13.5, fill=LINK)
    cv.add(t, MX, ty - 30, W, yy + 8)
    y = yy + 56
    cv.add(g.text(MX, y, "Statements", 26, fill=PRIMARY), MX, y - 26, W, y + 8)
    y += 20
    ROW = 62
    for name in sorted(SHOWN, key=lambda n: int(prop_id[n][1:])):
        ss = by[name]
        rows = []
        for s in ss:
            n = len([q for x in s["_sids"] for q in qual.get(x, [])])
            rows.append(ROW + 24 * len([q for x in s["_sids"] for q in qual.get(x, [])]))
        h = sum(rows) + 12
        out = g.rect(MX, y, MW, h, fill=SURF, stroke=BORDER, sw=1.2) + g.rect(MX, y, 160, h, fill=HEAD, stroke=BORDER, sw=1.2)
        lab = f"{name} ({prop_id[name]})"
        for i, ln in enumerate(g.wrap(lab, 15, 144)):
            out += g.text(MX + 12, y + 28 + 22 * i, ln, 15, fill=LINK)
        yy = y + 6
        for s, rh in zip(ss, rows):
            v = s["value"]; ve = ents.get(v)
            txt = f"{ve['label_en']} ({v})" if ve else v
            for dy in (12, 19, 26):
                out += f'<circle cx="{MX + 175}" cy="{yy + dy + 6}" r="2.2" fill="{DOT}"/>'
            out += g.text(MX + 188, yy + 24, txt, 15.5, fill=LINK)
            ly = yy + 24
            for q in [q for x in s["_sids"] for q in qual.get(x, [])]:
                ly += 24
                ql = ents[q["property"]]["label_en"]; qv = q["value"]
                out += g.text(MX + 188, ly, f"{ql} ({q['property']})", 13.5, fill=LINK) + g.text(MX + 188 + 190, ly, qv, 14, fill=TEXT)
            n = sum(len(refs.get(x, ())) for x in s["_sids"])
            out += tri(MX + 188, ly + 17) + g.text(MX + 200, ly + 26, f"{n} reference" + ("s" if n > 1 else ""), 13, fill=LINK)
            yy += rh
        cv.add(out, MX, y, W, y + h)
        y += h + 20
    rest = len(by) - len(SHOWN)
    cv.add(g.text(MX, y + 12, f"and {rest} more kinds of statements, such as copyright license, main subject, source code repository URL and software version identifier", 14, italic=True, fill=MUTED), MX, y, W, y + 22)
    return cv


def flatten(name):
    from PIL import Image
    p = Path(__file__).resolve().parent.parent / "img" / f"{name}.png"
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    bg.convert("RGB").save(p)


if __name__ == "__main__":
    print(g.save(NAME, build()))
    flatten(NAME)
