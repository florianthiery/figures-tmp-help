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

NAME = "chublets-interplay"
TEAL, PURPLE, BLUE, GREY = CATEGORY_COLORS[2], CATEGORY_COLORS[0], CATEGORY_COLORS[4], CATEGORY_COLORS[5]
W, H, GX = 250, 96, 62
X = [i * (W + GX) for i in range(5)]
Y = [0, 150, 300, 470]            # build row, main row, push row, Wikidata row
TS, DS = 17, 14.5


def box(cv, x, y, title, lines, col):
    """Same box style as the former architecture figure: tinted fill, coloured frame, dark text."""
    svg, _ = fs._box(x, y, W, title, lines, col, fill=0.9, size=15.5, min_h=H)
    cv.add(svg, x, y, x + W, y + H)


def arrow(cv, pts, dash=None):
    """Polyline with the arrowhead at the last point."""
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    n = ((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5
    ux, uy = (xb - xa) / n, (yb - ya) / n
    body = pts[:-1] + [(xb - ux * 9, yb - uy * 9)]
    s = g.line(body, MUTED, sw=3.5) + g.arrowhead(xb, yb, ux, uy, 13, MUTED)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cv.add(s, min(xs), min(ys), max(xs), max(ys))


def build():
    cv = g.Canvas()
    box(cv, X[0], Y[1], "Sources", ["open-archaeo CSV,", "Wikidata entities"], TEAL)
    box(cv, X[1], Y[1], "Importers", ["Python"], PURPLE)
    box(cv, X[2], Y[1], "Tables", ["entities, statements,", "references, merges"], PURPLE)
    box(cv, X[3], Y[0], "Build", ["Python; rdflib", "under Pyodide"], BLUE)
    box(cv, X[4], Y[0], "Static copy", ["pages, search index,", "RDF, query page"], BLUE)
    box(cv, X[3], Y[2], "Push", ["Python; Wikibase and", "MediaWiki Action API"], BLUE)
    box(cv, X[4], Y[2], "Wikibase prototype", ["Query Service,", "SPARQL endpoint"], BLUE)
    box(cv, X[0], Y[3], "Route to Wikidata", ["Python,", "OpenRefine"], GREY)
    box(cv, X[4], Y[3], "Wikidata", ["reference for identity", "and vocabulary"], GREY)
    mid = lambda i, r: (X[i] + W / 2, Y[r] + H / 2)
    R, L = lambda i: X[i] + W, lambda i: X[i]
    ym = Y[1] + H / 2
    arrow(cv, [(R(0), ym), (L(1), ym)])
    arrow(cv, [(R(1), ym), (L(2), ym)])
    bx = (R(2) + L(3)) / 2
    arrow(cv, [(R(2), ym - 18), (bx, ym - 18), (bx, Y[0] + H / 2), (L(3), Y[0] + H / 2)])
    arrow(cv, [(R(2), ym + 18), (bx, ym + 18), (bx, Y[2] + H / 2), (L(3), Y[2] + H / 2)])
    arrow(cv, [(R(3), Y[0] + H / 2), (L(4), Y[0] + H / 2)])
    arrow(cv, [(R(3), Y[2] + H / 2), (L(4), Y[2] + H / 2)])
    # federation: the Wikibase refers to Wikidata
    arrow(cv, [(X[4] + W / 2, Y[2] + H), (X[4] + W / 2, Y[3])])
    # the static pages link to Wikidata: around the Wikibase on the right
    ox = R(4) + 44
    arrow(cv, [(R(4), Y[0] + H / 2), (ox, Y[0] + H / 2), (ox, Y[3] + H / 2), (R(4), Y[3] + H / 2)])
    # route: from the sources, down to the route, across to Wikidata
    arrow(cv, [(X[0] + W / 2, Y[1] + H), (X[0] + W / 2, Y[3])])
    arrow(cv, [(R(0), Y[3] + H / 2), (L(4), Y[3] + H / 2)])
    return cv


def flatten(name):
    from PIL import Image
    p = Path(__file__).resolve().parent.parent / "img" / f"{name}.png"
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); bg.convert("RGB").save(p)


if __name__ == "__main__":
    print(g.save(NAME, build())); flatten(NAME)
