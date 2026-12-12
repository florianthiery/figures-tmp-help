"""Draft for the deRSE26 revision (Fig. 3): the Research Software Marketplace in the context of the NFDI WG RSE.
All other WG activities sit in ONE calm grey block; the marketplace is the only coloured part. Every label is centred
horizontally and (by measured cap height / baselines) vertically.
Produces: img/wgrse-pillars-nfdi.svg / .png.  Runnable standalone: `python py/step_wgrse_v3.py`"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import four_steps as fs  # noqa: E402
import model_graphics as g  # noqa: E402
from visuals_utils import CATEGORY_COLORS, FOUR_STEPS  # noqa: E402
NAME = "wgrse-pillars-nfdi"
INK = fs.INK
MUTE, MUTE_BG, MUTE_INK, CHIP_BG = "#a3acb9", "#eceef2", "#4b5563", "#f8f9fb"
CAP = 0.72          # cap height of Fira Sans relative to font size
TS, BS = 18, 15.5   # title / body size


def lines_of(w, title, body, tsize=TS, size=BS):
    tl = []
    for t in ([title] if isinstance(title, str) else title or []):
        tl += g.wrap(t, tsize, w - 24, bold=True)
    bl = []
    for ln in body:
        bl += g.wrap(ln, size, w - 24)
    return tl, bl


def extent(tl, bl, tsize=TS, size=BS):
    """Distance from the cap line of the first line to the baseline of the last one, plus the first baseline offset."""
    first = CAP * (tsize if tl else size)
    n = 0.0
    if tl:
        n += (len(tl) - 1) * (tsize + 4)
        if bl:
            n += 24
    if bl:
        n += (len(bl) - 1) * (size + 6)
    return first, n


def need(w, title, body, pad=30, tsize=TS, size=BS):
    tl, bl = lines_of(w, title, body, tsize, size)
    f, n = extent(tl, bl, tsize, size)
    return f + n + pad


def cbox(x, y, w, h, title, body, col, bg, ink=INK, sw=2.5, tsize=TS, size=BS):
    tl, bl = lines_of(w, title, body, tsize, size)
    f, n = extent(tl, bl, tsize, size)
    out = g.rect(x, y, w, h, fill=bg, stroke=col, sw=sw, rx=10)
    b = y + (h - (f + n)) / 2 + f            # first baseline
    for i, ln in enumerate(tl):
        out += g.text(x + w / 2, b, ln, tsize, bold=True, fill=ink, anchor="middle")
        b += tsize + 4 if i < len(tl) - 1 else 0
    if tl and bl:
        b += 24
    for i, ln in enumerate(bl):
        out += g.text(x + w / 2, b, ln, size, fill=ink, anchor="middle")
        b += size + 6
    return out


def build():
    cv = g.Canvas()
    W, pad, gap = 1016, 18, 16
    cw = (W - 2 * pad - 2 * gap) / 3
    SHAFT = "#d5dae1"
    # --- heading (NFDI context)
    HT, HB = "NFDI Working Group Research Software Engineering", ["Research Software Engineering in the Research Data Infrastructure (RDI)"]
    ht = need(W, HT, HB, pad=22)
    cv.add(cbox(0, 0, W, ht, HT, HB, MUTE, "#ffffff", ink=MUTE_INK, sw=2), 0, 0, W, ht)
    # --- the three pillars, labelled in bold above
    ly = ht + 34
    cv.add(g.text(W / 2, ly, "Pillars", 19, bold=True, anchor="middle"), 0, ht, W, ly + 8)
    py_ = ly + 16
    pil = [("Research Software", ["as Research Data"]), ("Research Software", ["as FAIRification Service"]), ("Research Software", ["as NFDI Basic Service"])]
    ph = max(need(cw, t, b, pad=30) for t, b in pil)
    # --- grey block (no title): cross-cutting topics + supporting activities
    rows = [("Cross-cutting topics", [(["Research Software", "Metadata"], []), (["Research Software", "(Quality) Criteria"], []), (["Research Software", "Infrastructure & Archiving"], [])]),
            ("Supporting activities", [("RSE Training & Guidelines", []), ("RSE Community", [])])]
    gy = py_ + ph + 34
    y = gy + 12
    placed = []
    for label, chips in rows:
        n = len(chips)
        w = (W - 2 * pad - (n - 1) * gap) / n
        h = max(need(w, t, b, pad=26) for t, b in chips)
        placed.append((label, y, h, w, chips))
        y += 22 + h + 12
    gh = y - gy + 2
    ym = gy + gh + 56
    lv = [("Generic Level", ["reach across all disciplines:", "Wikidata, find.software"], FOUR_STEPS[0]["color"]),
          ("NFDI Level", ["shared standards, crosswalks,", "links between consortia"], FOUR_STEPS[1]["color"]),
          ("Domain Level", ["task vocabulary and curation:", "chublets.software"], FOUR_STEPS[2]["color"])]
    ibw = (W - 2 * pad - 2 * gap) / 3
    ih = max(need(ibw, t, ls, pad=34) for t, ls, _ in lv)
    mh = 52 + ih + pad
    # pillar shafts run behind block and marketplace frame (everything rests on them)
    for i in range(3):
        x = pad + i * (cw + gap)
        cv.add(g.rect(x + 14, py_ + ph - 6, cw - 28, ym - (py_ + ph - 6) + 4, fill=SHAFT), x, py_, x + cw, ym)
    for i, (t, b) in enumerate(pil):
        x = pad + i * (cw + gap)
        cv.add(cbox(x, py_, cw, ph, t, b, "#6b7686", CHIP_BG, ink=INK, sw=2.5), x, py_, x + cw, py_ + ph)
    cv.add(g.rect(0, gy, W, gh, fill=MUTE_BG, stroke=MUTE, sw=2, rx=12), 0, gy, W, gy + gh)
    for label, ry, h, w, chips in placed:
        cv.add(g.text(pad + 4, ry + 16, label, 14, fill=MUTE_INK), pad, ry, pad + 200, ry + 20)
        for i, (t, b) in enumerate(chips):
            x = pad + i * (w + gap)
            cv.add(cbox(x, ry + 22, w, h, t, b, MUTE, CHIP_BG, ink=MUTE_INK, sw=2), x, ry + 22, x + w, ry + 22 + h)
    # --- interplay arrows between block and marketplace, in the gaps between the pillar shafts
    xa, xb = pad + cw + gap / 2, pad + 2 * cw + 1.5 * gap
    cv.add(fs._arrow(xa, gy + gh + 2, xa, ym - 2, "#5b6472", 3), xa - 12, gy + gh, xa + 12, ym)
    cv.add(fs._arrow(xb, ym - 2, xb, gy + gh + 2, "#5b6472", 3), xb - 12, gy + gh, xb + 12, ym)
    # --- marketplace (the only coloured part)
    c = FOUR_STEPS[3]["color"]
    cv.add(g.rect(0, ym, W, mh, fill="#d9e4ee", stroke=c, sw=4, rx=12), 0, ym, W, ym + mh)
    cv.add(g.text(W / 2, ym + 33, "Research Software Marketplace", 20, bold=True, anchor="middle"), 0, ym, W, ym + 48)
    for i, (t, ls, col) in enumerate(lv):
        x = pad + i * (ibw + gap)
        cv.add(cbox(x, ym + 52, ibw, ih, t, ls, col, fs.tint(col, 0.9), sw=4 if i == 2 else 2.5), x, ym + 52, x + ibw, ym + 52 + ih)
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
