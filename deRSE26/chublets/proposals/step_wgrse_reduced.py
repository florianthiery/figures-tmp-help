"""Draft for the deRSE26 revision (Reviewer B, Fig. 3): the marketplace and the WG RSE topics it builds on, without the other WG activities.
Produces: img/wgrse-marketplace.svg / .png.  Runnable standalone: `python py/step_wgrse_reduced.py`"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import four_steps as fs  # noqa: E402
import model_graphics as g  # noqa: E402
import oa_graphics as oa  # noqa: E402
from visuals_utils import CATEGORY_COLORS, FOUR_STEPS  # noqa: E402
NAME = "wgrse-marketplace"
NEUTRAL = CATEGORY_COLORS[5]


def build():
    cv = g.Canvas()
    W, gap = 1016, 28
    bw = (W - 2 * gap) / 3
    feeds = ["Metadata", "(Quality) Criteria", "Infrastructure / Archiving"]
    fh = max(oa.box_height(bw, "Research Software", [t]) for t in feeds)
    y = 0
    for i, t in enumerate(feeds):
        x = i * (bw + gap)
        svg, _ = fs._box(x, y, bw, "Research Software", [t], NEUTRAL, fill=0.9, size=15.5, min_h=fh)
        cv.add(svg, x, y, x + bw, y + fh)
    ym = y + fh + 54
    pad, head = 14, 44
    lv = [("Generic Level", ["reach across all disciplines:", "Wikidata, find.software"], FOUR_STEPS[0]["color"]),
          ("NFDI Level", ["shared standards, crosswalks,", "links between consortia"], FOUR_STEPS[1]["color"]),
          ("Domain Level", ["task vocabulary and curation:", "chublets.software"], FOUR_STEPS[2]["color"])]
    ibw = (W - 2 * pad - 2 * 16) / 3
    ih = max(oa.box_height(ibw, t, ls) for t, ls, _ in lv)
    H = head + ih + pad
    c = FOUR_STEPS[3]["color"]
    # arrows from the three topics into the marketplace (pointing down)
    for i in range(3):
        cx = i * (bw + gap) + bw / 2
        cv.add(fs._arrow(cx, y + fh, cx, ym, NEUTRAL, 3), cx - 12, y + fh, cx + 12, ym)
    cv.add(g.rect(0, ym, W, H, fill="#d9e4ee", stroke=c), 0, ym, W, ym + H)
    t = "Research Software Marketplace"
    cv.add(g.text(W / 2 - g.text_w(t, 17, True) / 2, ym + 30, t, 17, bold=True), 0, ym, W, ym + 40)
    oa.row(cv, pad, ym + head, lv, ibw, 16, NEUTRAL, h=ih, arrows=False)
    yb = ym + H + 54
    sup = [("RSE Training + Guidelines", NEUTRAL, 0.95), ("RSE Community", FOUR_STEPS[0]["color"], 0.85)]
    sw = (W - gap) / 2
    sh = max(oa.box_height(sw, t, []) for t, _, _ in sup) + 14
    for i, (t, col, fl) in enumerate(sup):
        x = i * (sw + gap)
        cx = x + sw / 2
        cv.add(fs._arrow(cx, yb, cx, ym + H, NEUTRAL, 3), cx - 12, ym + H, cx + 12, yb)
        svg, _ = fs._box(x, yb, sw, t, [], col, fill=fl, size=15.5, min_h=sh)
        cv.add(svg, x, yb, x + sw, yb + sh)
    return cv


if __name__ == "__main__":
    print(g.save(NAME, build()))
