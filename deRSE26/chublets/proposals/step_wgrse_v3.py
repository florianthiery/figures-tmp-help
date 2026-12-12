"""Draft for the deRSE26 revision (Fig. 3): the pillars and cross-cutting topics of the NFDI WG RSE, the marketplace highlighted.
Same structure as wgrse-pillars, but every label is centred horizontally AND vertically and the NFDI context is named in the top box.
Produces: img/wgrse-pillars-nfdi.svg / .png.  Runnable standalone: `python py/step_wgrse_v3.py`"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import four_steps as fs  # noqa: E402
import model_graphics as g  # noqa: E402
from visuals_utils import CATEGORY_COLORS, FOUR_STEPS  # noqa: E402
NAME = "wgrse-pillars-nfdi"
NEUTRAL = CATEGORY_COLORS[5]
MUTE, MUTE_BG, MUTE_INK, SHAFT = "#a3acb9", "#f3f4f6", "#4b5563", "#d5dae1"  # context: calm grey; marketplace: colour
INK = fs.INK


def natural_h(w, title, lines, size=15.5, tsize=18):
    tl = g.wrap(title, tsize, w - 24, bold=True) if title else []
    wl = []
    for ln in lines:
        wl += g.wrap(ln, size, w - 24)
    return len(tl) * (tsize + 4) + (4 if wl else 0) + len(wl) * (size + 6), tl, wl


def cbox(x, y, w, h, title, lines, col, fill=0.9, size=15.5, tsize=18, sw=2.5, ink=None, bg=None):
    """Box of fixed height; the text block is centred horizontally and vertically."""
    blk, tl, wl = natural_h(w, title, lines, size, tsize)
    ink = ink or INK
    out = g.rect(x, y, w, h, fill=bg or fs.tint(col, fill), stroke=col, sw=sw, rx=10)
    yy = y + (h - blk) / 2 + tsize * 0.8
    for ln in tl:
        out += g.text(x + w / 2, yy, ln, tsize, bold=True, fill=ink, anchor="middle")
        yy += tsize + 4
    if wl:
        yy += 4 - (tsize * 0.8 - size * 0.8)
    for ln in wl:
        out += g.text(x + w / 2, yy, ln, size, fill=ink, anchor="middle")
        yy += size + 6
    return out


def need(w, title, lines, pad=28, **k):
    return natural_h(w, title, lines, **k)[0] + pad


def build():
    cv = g.Canvas()
    bw, gap, x0 = 300, 28, 30
    W = 3 * bw + 2 * gap + 2 * x0
    # top: NFDI context
    top = ("NFDI Working Group Research Software Engineering", ["Research Software Engineering in the Research Data Infrastructure (RDI)"])
    tw = 760
    th = need(tw, *top)
    cv.add(cbox(W / 2 - tw / 2, 0, tw, th, *top, MUTE, sw=2, ink=MUTE_INK, bg=MUTE_BG), W / 2 - tw / 2, 0, W / 2 + tw / 2, th)
    y0 = th + 16
    pillars = ["as Research Data", "as FAIRification Service", "as NFDI Basic Service"]
    ph = max(need(bw, "Research Software", [p]) for p in pillars)
    bars, y = [], y0 + ph + 16
    for t in ("Research Software Metadata", "Research Software (Quality) Criteria", "Research Software Infrastructure / Archiving"):
        bh = need(W, t, [], pad=26)
        bars.append((y, bh, t)); y += bh + 16
    pad, head = 14, 44
    lv = [("Generic Level", ["reach across all disciplines:", "Wikidata, find.software"], FOUR_STEPS[0]["color"]),
          ("NFDI Level", ["shared standards, crosswalks,", "links between consortia"], FOUR_STEPS[1]["color"]),
          ("Domain Level", ["task vocabulary and curation:", "chublets.software"], FOUR_STEPS[2]["color"])]
    ibw = (W - 2 * pad - 2 * 16) / 3
    ih = max(need(ibw, t, ls) for t, ls, _ in lv)
    H = head + ih + pad
    ym = y; y += H + 16
    bt = need(W, "RSE Training + Guidelines", [], pad=26)
    yt = y; y += bt + 16
    bc = need(W, "RSE Community", [], pad=26)
    ybot = y + bc
    for i in range(3):
        x = x0 + i * (bw + gap)
        cv.add(g.rect(x, y0 + ph - 6, bw, ybot - (y0 + ph - 6), fill=SHAFT), x, y0, x + bw, ybot)
        cv.add(cbox(x, y0, bw, ph, "Research Software", [pillars[i]], MUTE, sw=2, ink=MUTE_INK, bg=MUTE_BG), x, y0, x + bw, y0 + ph)
    for by, bh2, t in bars:
        cv.add(cbox(0, by, W, bh2, t, [], MUTE, sw=2, ink=MUTE_INK, bg=MUTE_BG), 0, by, W, by + bh2)
    c = FOUR_STEPS[3]["color"]
    cv.add(g.rect(0, ym, W, H, fill="#d9e4ee", stroke=c, sw=4), 0, ym, W, ym + H)
    t = "Research Software Marketplace"
    cv.add(g.text(W / 2, ym + head / 2 + 7, t, 19, bold=True, anchor="middle"), 0, ym, W, ym + head)
    for i, (t, ls, col) in enumerate(lv):
        x = pad + i * (ibw + 16)
        cv.add(cbox(x, ym + head, ibw, ih, t, ls, col, fill=0.9, sw=4 if i == 2 else 2.5), x, ym + head, x + ibw, ym + head + ih)
    cv.add(cbox(0, yt, W, bt, "RSE Training + Guidelines", [], MUTE, sw=2, ink=MUTE_INK, bg=MUTE_BG), 0, yt, W, yt + bt)
    cv.add(cbox(0, y, W, bc, "RSE Community", [], MUTE, sw=2, ink=MUTE_INK, bg=MUTE_BG), 0, y, W, ybot)
    return cv


if __name__ == "__main__":
    print(g.save(NAME, build()))
