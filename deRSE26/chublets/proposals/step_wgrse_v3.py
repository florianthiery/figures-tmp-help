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
    tl = g.wrap(title, tsize, w - 24, bold=True) if title else []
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
    # --- heading of the whole figure (NFDI context)
    ht = need(W - 60, "NFDI Working Group Research Software Engineering", ["Research Software Engineering in the Research Data Infrastructure (RDI)"], pad=22)
    cv.add(cbox(0, 0, W, ht, "NFDI Working Group Research Software Engineering", ["Research Software Engineering in the Research Data Infrastructure (RDI)"], MUTE, "#ffffff", ink=MUTE_INK, sw=2), 0, 0, W, ht)
    y = ht + 18
    # --- ONE grey block with all other activities
    rows = [("Cross-cutting topics", [("Research Software Metadata", []), ("Research Software (Quality) Criteria", []), ("Research Software Infrastructure / Archiving", [])]),
            ("Supporting activities", [("RSE Training + Guidelines", []), ("RSE Community", [])])]
    gy = y
    head = 40
    y = gy + head
    placed = []
    for label, chips in rows:
        n = len(chips)
        w = (W - 2 * pad - (n - 1) * gap) / n
        h = max(need(w, t, b, pad=26) for t, b in chips)
        placed.append((label, y, h, w, chips))
        y += 22 + h + 12
    gh = y - gy + 6
    cv.add(g.rect(0, gy, W, gh, fill=MUTE_BG, stroke=MUTE, sw=2, rx=12), 0, gy, W, gy + gh)
    t = "Other activities of the Working Group"
    cv.add(g.text(W / 2, gy + 27, t, 17, bold=True, fill=MUTE_INK, anchor="middle"), 0, gy, W, gy + head)
    for label, ry, h, w, chips in placed:
        cv.add(g.text(pad + 4, ry + 16, label, 14, fill=MUTE_INK), pad, ry, pad + 200, ry + 20)
        for i, (t, b) in enumerate(chips):
            x = pad + i * (w + gap)
            cv.add(cbox(x, ry + 22, w, h, t, b, MUTE, CHIP_BG, ink=MUTE_INK, sw=2), x, ry + 22, x + w, ry + 22 + h)
    # --- interplay arrows
    ay0 = gy + gh
    ym = ay0 + 62
    ac = "#5b6472"
    cv.add(fs._arrow(W / 2 - 60, ay0 + 2, W / 2 - 60, ym - 2, ac, 3), W / 2 - 72, ay0, W / 2 - 48, ym)
    cv.add(fs._arrow(W / 2 + 60, ym - 2, W / 2 + 60, ay0 + 2, ac, 3), W / 2 + 48, ay0, W / 2 + 72, ym)
    # --- marketplace (the only coloured part)
    lv = [("Generic Level", ["reach across all disciplines:", "Wikidata, find.software"], FOUR_STEPS[0]["color"]),
          ("NFDI Level", ["shared standards, crosswalks,", "links between consortia"], FOUR_STEPS[1]["color"]),
          ("Domain Level", ["task vocabulary and curation:", "chublets.software"], FOUR_STEPS[2]["color"])]
    ibw = (W - 2 * pad - 2 * gap) / 3
    ih = max(need(ibw, t, ls, pad=34) for t, ls, _ in lv)
    mh = 52 + ih + pad
    c = FOUR_STEPS[3]["color"]
    cv.add(g.rect(0, ym, W, mh, fill="#d9e4ee", stroke=c, sw=4, rx=12), 0, ym, W, ym + mh)
    cv.add(g.text(W / 2, ym + 33, "Research Software Marketplace", 20, bold=True, anchor="middle"), 0, ym, W, ym + 48)
    for i, (t, ls, col) in enumerate(lv):
        x = pad + i * (ibw + gap)
        cv.add(cbox(x, ym + 52, ibw, ih, t, ls, col, fs.tint(col, 0.9), sw=4 if i == 2 else 2.5), x, ym + 52, x + ibw, ym + 52 + ih)
    # --- the three pillars everything rests on (foundation, arrows point up)
    py_ = ym + mh + 56
    pil = [("Research Software", ["as Research Data"]), ("Research Software", ["as FAIRification Service"]), ("Research Software", ["as NFDI Basic Service"])]
    ph = max(need(cw, t, b, pad=30) for t, b in pil)
    for i, (t, b) in enumerate(pil):
        x = pad + i * (cw + gap)
        cx = x + cw / 2
        cv.add(fs._arrow(cx, py_ - 2, cx, ym + mh + 2, ac, 3), cx - 12, ym + mh, cx + 12, py_)
    fy = py_ + ph + 18
    cv.add(g.rect(0, py_ - 14, W, ph + 28 + 30, fill="#e3e7ec", stroke=MUTE, sw=2, rx=12), 0, py_ - 14, W, fy + 30)
    for i, (t, b) in enumerate(pil):
        x = pad + i * (cw + gap)
        cv.add(cbox(x, py_, cw, ph, t, b, "#6b7686", CHIP_BG, ink=INK, sw=2.5), x, py_, x + cw, py_ + ph)
    cv.add(g.text(W / 2, py_ + ph + 22, "The three pillars of the Working Group", 14, fill=MUTE_INK, anchor="middle"), 0, py_ + ph, W, py_ + ph + 28)
    return cv


if __name__ == "__main__":
    print(g.save(NAME, build()))
