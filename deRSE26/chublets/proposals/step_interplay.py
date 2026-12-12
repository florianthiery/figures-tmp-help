"""Proposal for the revision (deRSE26): how the components of the prototype work together.
Drawn in the CRMdig pattern of the Linked Pipes figures: a software execution (D10) has input (L10) and output (L11),
data are D1 Digital Objects; the federated Wikibase refers to Wikidata (P67). White PNG, English, no header or footer.
Run: python3 py/step_interplay.py"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_graphics as g  # noqa: E402
from visuals_utils import INK, MUTED  # noqa: E402

NAME = "chublets-interplay"
STROKE, TEAL, GREY, AMBER = "#3b1a4a", "#0f766e", "#5b6472", "#fbbf24"
W, H, GX, GY = 300, 86, 80, 84
X = [0, W + GX, 2 * (W + GX) + 90]
Y = [i * (H + GY) for i in range(5)]
CT, CB, CD = 13.5, 16.5, 14      # class line, title, detail


def box(cv, x, y, w, cls, title, detail, dash=None):
    s = g.rect(x, y, w, H, fill="#ffffff", stroke=STROKE, sw=2.4, rx=11, dash=dash)
    cx = x + w / 2
    s += g.text(cx, y + 24, cls, CT, fill=GREY, anchor="middle")
    s += g.text(cx, y + 47, title, CB, bold=True, fill=STROKE, anchor="middle")
    for i, ln in enumerate(g.wrap(detail, CD, w - 24)[:2]):
        s += g.text(cx, y + 68 + i * 17, ln, CD, fill=TEAL, anchor="middle")
    cv.add(s, x, y, x + w, y + H)


def arrow(cv, x0, y0, x1, y1, label):
    """Line from (x0, y0) to (x1, y1) with the arrowhead at the end and an amber chip on the middle."""
    dx, dy = (x1 - x0), (y1 - y0)
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    s = g.line([(x0, y0), (x1 - ux * 9, y1 - uy * 9)], stroke=MUTED, sw=2.4)
    s += g.arrowhead(x1, y1, ux, uy, size=13, fill=MUTED)
    cw = g.text_w(label, 14.5) + 18
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c, _ = g.chip(cx - cw / 2, cy - 12, label, size=14.5, fill=AMBER, color=INK, pad=9, h=24)
    cv.add(s + c, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def build():
    cv = g.Canvas()
    full = X[2] + W
    box(cv, X[0], Y[0], full, "D1 Digital Object", "open-archaeo and Wikidata", "community inventory as CSV, selected Wikidata entities")
    box(cv, X[0], Y[1], W, "D10 Software Execution", "Importers", "Python")
    box(cv, X[2], Y[1], W, "D10 Software Execution", "Route to Wikidata", "Python, OpenRefine; partly in use", dash="9 6")
    box(cv, X[0], Y[2], 2 * W + GX, "D1 Digital Object", "Tables", "entities, statements, qualifiers, references and merges")
    box(cv, X[0], Y[3], W, "D10 Software Execution", "Build", "Python; rdflib under Pyodide")
    box(cv, X[1], Y[3], W, "D10 Software Execution", "Push", "Wikibase and MediaWiki Action API")
    box(cv, X[0], Y[4], W, "D1 Digital Object", "Static copy", "pages, search index, RDF, query page")
    box(cv, X[1], Y[4], W, "D1 Digital Object", "Wikibase prototype", "chublets-wikibase.de, SPARQL endpoint")
    box(cv, X[2], Y[4], W, "D1 Digital Object", "Wikidata", "reference for identity and vocabulary")
    cx = lambda i: X[i] + W / 2
    # Importers: input above, output below
    arrow(cv, cx(0), Y[1], cx(0), Y[0] + H, "L10 had input")
    arrow(cv, cx(0), Y[1] + H, cx(0), Y[2], "L11 had output")
    # Route: input above, output down to Wikidata
    arrow(cv, cx(2), Y[1], cx(2), Y[0] + H, "L10 had input")
    arrow(cv, cx(2), Y[1] + H, cx(2), Y[4], "L11 had output")
    # Build and Push: input = tables above, output below
    for i in (0, 1):
        arrow(cv, cx(i), Y[3], cx(i), Y[2] + H, "L10 had input")
        arrow(cv, cx(i), Y[3] + H, cx(i), Y[4], "L11 had output")
    # federation: the Wikibase refers to Wikidata
    arrow(cv, X[1] + W, Y[4] + H / 2, X[2], Y[4] + H / 2, "P67 refers to")
    return cv


def flatten(name):
    from PIL import Image
    p = Path(__file__).resolve().parent.parent / "img" / f"{name}.png"
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); bg.convert("RGB").save(p)


if __name__ == "__main__":
    print(g.save(NAME, build())); flatten(NAME)
