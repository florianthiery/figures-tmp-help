"""Proposal for the revision (deRSE26): how the components of the prototype work together.
A component diagram: boxes are components with their technology, arrows show the direction of the data, no edge labels.
White PNG, English, no header or footer.
Run: python3 py/step_interplay.py"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_graphics as g  # noqa: E402
import four_steps as fs  # noqa: E402
from visuals_utils import MUTED, CATEGORY_COLORS  # noqa: E402

NAME = "chublets-interplay-v4"
TEAL, PURPLE, GOLD, BLUE, GREY = CATEGORY_COLORS[2], CATEGORY_COLORS[0], CATEGORY_COLORS[1], CATEGORY_COLORS[4], CATEGORY_COLORS[5]
W, H, GX = 255, 96, 56
X = [i * (W + GX) for i in range(3)]
Y = [40, 190, 380, 530, 710, 860]
TS, DS = 17, 14.5


def box(cv, x, y, title, lines, col, dash=None):
    """Same box style as the former architecture figure: tinted fill, coloured frame, dark text."""
    if dash is None:
        svg, _ = fs._box(x, y, W, title, lines, col, fill=0.9, size=15.5, min_h=H)
    else:  # planned component: same look, dashed frame
        svg = g.rect(x, y, W, H, fill=fs.tint(col, 0.9), stroke=col, sw=2.5, rx=10, dash=dash)
        yy = y + 14 + 18 * 0.85
        svg += g.text(x + W / 2, yy, title, 18, bold=True, fill=fs.INK, anchor="middle")
        yy += 18 + 8
        for ln in lines:
            svg += g.text(x + W / 2, yy, ln, 15.5, fill=fs.INK, anchor="middle")
            yy += 21.5
    cv.add(svg, x, y, x + W, y + H)


def frame(cv, x0, y0, x1, y1, col, title, sub):
    """Light group frame (Outputs) drawn behind its boxes."""
    svg = g.rect(x0, y0, x1 - x0, y1 - y0, fill=fs.tint(col, 0.97), stroke=col, sw=1.6, rx=14, dash="7 5")
    svg += g.text(x1 - 16, y1 - 14, sub, 15.5, fill=fs.INK, anchor="end")
    svg += g.text(x1 - 16 - g.text_w(sub, 15.5) - 10, y1 - 14, title, 18, bold=True, fill=col, anchor="end")
    cv.add(svg, x0, y0, x1, y1)


def arrow(cv, pts, dash=None):
    """Polyline with the arrowhead at the last point."""
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    n = ((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5
    ux, uy = (xb - xa) / n, (yb - ya) / n
    body = pts[:-1] + [(xb - ux * 9, yb - uy * 9)]
    s = g.line(body, MUTED, sw=3.5, dash=dash) + g.arrowhead(xb, yb, ux, uy, 13, MUTED)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cv.add(s, min(xs), min(ys), max(xs), max(ys))


def build():
    cv = g.Canvas()
    R, L = lambda i: X[i] + W, lambda i: X[i]
    cx = lambda i: X[i] + W / 2
    mid = lambda r: Y[r] + H / 2
    frame(cv, X[1] - 20, Y[2] - 44, X[2] + W + 20, Y[3] + H + 44, BLUE, "Outputs", "Wikibase prototype, static site, RDF and SPARQL")
    box(cv, X[2], Y[0], "Data model", ["168 properties, 13 classes,", "Wikidata links"], GOLD)
    box(cv, X[0], Y[1], "Sources", ["open-archaeo CSV,", "Wikidata entities"], TEAL)
    box(cv, X[1], Y[1], "Importers", ["Python"], PURPLE)
    box(cv, X[2], Y[1], "Tables", ["entities, statements,", "references, merges"], PURPLE)
    box(cv, X[2], Y[2], "Build", ["Python; reads no clock", "and needs no network"], BLUE)
    box(cv, X[1], Y[2], "Push", ["Python; Wikibase and", "MediaWiki Action API"], BLUE)
    box(cv, X[2], Y[3], "Static copy", ["pages, search index, RDF;", "query page: rdflib/Pyodide"], BLUE)
    box(cv, X[1], Y[3], "Wikibase prototype", ["Query Service,", "SPARQL endpoint"], BLUE)
    box(cv, X[0], Y[4], "Route to Wikidata", ["Python,", "OpenRefine"], GREY)
    box(cv, X[1], Y[4], "Wikidata", ["reference for identity", "and vocabulary"], GREY)
    box(cv, X[1], Y[5], "Discovery (planned)", ["through Wikidata", "to find.software"], GREY, dash="9 6")
    arrow(cv, [(R(0), mid(1)), (L(1), mid(1))])
    arrow(cv, [(R(1), mid(1)), (L(2), mid(1))])
    arrow(cv, [(cx(2), Y[0] + H), (cx(2), Y[1])])                      # the data model gives the tables their structure
    yb = Y[2] - 26                                                      # tables to build and push
    arrow(cv, [(cx(2), Y[1] + H), (cx(2), Y[2])])
    arrow(cv, [(cx(2), yb), (cx(1), yb), (cx(1), Y[2])])
    arrow(cv, [(cx(2), Y[2] + H), (cx(2), Y[3])])
    arrow(cv, [(cx(1), Y[2] + H), (cx(1), Y[3])])
    arrow(cv, [(cx(1), Y[3] + H), (cx(1), Y[4])], dash="9 6")           # the Wikibase refers to Wikidata
    ox = R(2) + 40                                                      # the static pages link to Wikidata
    arrow(cv, [(R(2), mid(3)), (ox, mid(3)), (ox, mid(4)), (R(1), mid(4))], dash="9 6")
    arrow(cv, [(cx(0), Y[1] + H), (cx(0), Y[4])])                       # route: from the sources to Wikidata
    arrow(cv, [(R(0), mid(4)), (L(1), mid(4))])
    arrow(cv, [(cx(1), Y[4] + H), (cx(1), Y[5])])                       # planned: discovery
    lx, ly = X[2] - 10, Y[5] + H / 2 - 12
    arrow(cv, [(lx, ly), (lx + 70, ly)], dash="9 6")
    for k, ln in enumerate(["refers to a Wikidata", "item or links to it"]):
        cv.add(g.text(lx + 84, ly + 5 + 20 * k, ln, 15.5, fill=fs.INK, anchor="start"), lx + 84, ly - 12 + 20 * k, lx + 84 + 190, ly + 14 + 20 * k)
    return cv


def flatten(name):
    from PIL import Image
    p = Path(__file__).resolve().parent.parent / "img" / f"{name}.png"
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); bg.convert("RGB").save(p)


if __name__ == "__main__":
    print(g.save(NAME, build())); flatten(NAME)
