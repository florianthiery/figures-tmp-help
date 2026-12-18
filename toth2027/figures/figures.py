"""ToTh 2027 extended abstract: figures (Words that Hold the Graph Together).

Fig. 1: the biography of one Ogham stone in five stations (archaeology and hubs, geoscience, software, designed ontology, SHACL gate).
Edge labels are CIDOC CRM properties (amber chips centred on the arrows), colours follow the house scheme
(term purple, CRM class orange, real object green, records and files grey).
Run (Windows cmd, one line):
  cd /d C:\\git\\figures-tmp-help\\toth2027\\figures && pip install resvg_py pillow && python figures.py
Output: out/fig1_five_stations.svg and .png (1760 px wide, Fira Sans, English, no title or footer inside the figure).
"""
from pathlib import Path

import resvg_py

import svgkit
from fira import chip_w, tw
from svgkit import AMBER, GREEN, GREY, INK, MUTED, ORANGE, PURPLE, WHITE, Svg

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FONTS = [str(HERE / "fonts" / "FiraSans-Regular.ttf"), str(HERE / "fonts" / "FiraSans-Medium.ttf")]
PANEL, SOURCE = "#f0f0ec", "#a7d9a5"
svgkit.ON[SOURCE] = INK


class Fig(Svg):
    """Svg with chips sized for a 1760 px canvas (the toolkit default is for small figures)."""

    def chip(self, cx, cy, t, size=18):
        w, h = tw(t, size) + 28, round(size * 1.9)
        self.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{AMBER}" stroke="#000" stroke-width="1.4"/>'
                      f'<text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central" font-size="{size}" fill="#000">{svgkit.escape(t)}</text>')
        self.chips.append((t, (cx - w / 2, cy - h / 2, w, h)))

    def panel(self, x, y, w, h, title, tag):
        self.rect(x, y, w, h, PANEL, stroke="none", sw=0, rx=26, check=False)
        self.text(x + 24, y + 28, title, 22, True, INK, maxw=w - 40)
        self.text(x + 24, y + 56, tag, 18, False, MUTED, maxw=w - 40)

    def note(self, x, y, text, w, size=17):
        """Muted note, wrapped by measured width; returns the y below it."""
        for ln in svgkit.wrap(text, size, w):
            self.text(x, y, ln, size, False, MUTED, maxw=w)
            y += 24
        return y

    def node(self, x, y, w, h, head, lines, fill, size=20):
        self.block(x, y, w, h, lines, fill, head=head, size=size, pad=12)
        return {"l": (x, y + h / 2), "r": (x + w, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h), "name": head[:30]}

    def link(self, a, b, label, a_side="b", b_side="t", at=0.5, dx=0):
        """Arrow from node a to node b, amber chip centred on the middle of the arrow."""
        p, q = a[a_side], b[b_side]
        if dx:
            p = (p[0] + dx, p[1])
        self.arrow([p, q], ends=(a["name"], b["name"]), sw=2.2)
        self.chip(p[0] + (q[0] - p[0]) * at, p[1] + (q[1] - p[1]) * at, label)


def fig1():
    W, H = 1760, 900
    s = Fig(W, H)
    top, ph, pw = 20, 690, 326
    xs = [20 + i * 346 for i in range(5)]
    sz = 18

    def station(i, title, tag, rec, mid, bot, e1, e2, note):
        x = xs[i]
        s.panel(x, top, pw, ph, title, tag)
        r = s.node(x + 16, 100, pw - 32, 140, rec[0], rec[1], GREY, sz)
        m = s.node(x + 40, 300, pw - 80, 96, mid[0], mid[1], mid[2], 20)
        c = s.node(x + 40, 470, pw - 80, 96, bot[0], bot[1], bot[2], 20)
        s.link(r, m, e1[0], "b", "t", 0.5) if len(e1) < 2 else s.link(m, r, e1[0], "t", "b", 0.5)
        s.link(m, c, e2[0], "b", "t", 0.5) if e2[1] == "down" else s.link(c, m, e2[0], "t", "b", 0.5)
        yy = 606
        for ln in svgkit.wrap(note, 17, pw - 40):
            s.text(x + 18, yy, ln, 17, False, MUTED, maxw=pw - 30)
            yy += 24

    station(0, "1 Archaeology and hubs", "wikibase-static binds the hubs",
            ("Hub records", ["Wikidata item, OSM node, EpiDoc edition", "crm:E31 Document"]),
            ("Ogham stone", ["hub term, crm:E55 Type"], PURPLE),
            ("crm:E22", ["Human-Made Object"], ORANGE),
            ("P2 has type",), ("P2 has type", "up"),
            "Subsumption keeps distinctions: a holy well is anchored to E26, a water well to E25.")
    station(1, "2 Geoscience", "geo-lod, Dingle strand",
            ("Proxy dataset", ["pollen, stalagmite or tephra", "crm:E31 Document"]),
            ("crm:E13", ["Attribute Assignment"], ORANGE),
            ("local proxy for", ["term, crm:E55 Type"], PURPLE),
            ("P141 assigned", "up"), ("P177 assigned property of type", "down"),
            "The term, not a class, carries the claim; the hub is found by geometry.")
    station(2, "3 Software", "Chublets and notebooks",
            ("Software record", ["Chublet item or MD.cff of a notebook", "crm:E73 Information Object"]),
            ("Software", ["the tool itself, crmdig:D14"], GREEN),
            ("Keyword", ["Ogham stone, skos:Concept"], PURPLE),
            ("P129 is about",), ("P2 has type", "down"),
            "Keywords carry Wikidata identifiers; the notebook, not the graph, links.")
    station(3, "4 Designed ontology", "for AI-made models and readings",
            ("Interpretation", ["belief with confidence", "crminf:I4 Proposition Set"]),
            ("LEGO pyramid", ["the real object"], GREEN),
            ("Brick term", ["designed, crm:E55 Type"], PURPLE),
            ("P129 is about",), ("P2 has type", "down"),
            "Every concept names its source and a verification status; AI output stays a belief.")
    station(4, "5 The gate", "SHACL across all stations",
            ("Shapes", ["label, CRM anchor, record", "crm:E73 Information Object"]),
            ("Graph", ["stations one to four"], GREY),
            ("Validation report", ["crm:E73 Information Object"], GREY),
            ("P67 refers to",), ("P129 is about", "up"),
            "Failing output returns to curation and is not repaired downstream.")

    # bridge between stations 1 and 2: one place hub, found by geometry (Dingle strand)
    b = s.node(206, 775, 300, 100, "Place hub", ["Corkaguiny barony (Q59419929)", "256 Ogham items, 4 proxy datasets"], GREY, 18)
    for px, tx, lab in ((183, 262, "P89 falls within"), (529, 450, "P140 assigned attribute to")):
        s.arrow([(px, 710), (tx, 775)], ends=(b["name"],), sw=2.2)
        s.chip((px + tx) / 2, 742.5, lab)
    s.text(540, 825, "Stones and proxies meet at a place found by geometry (December 2026).", 18, False, MUTED, maxw=760)
    s.legend([(PURPLE, "term"), (ORANGE, "CIDOC CRM class"), (GREEN, "real object"), (GREY, "record or file"), (AMBER, "CIDOC CRM property")], 540, 850, 18)
    return s


def load(name):
    import json
    return json.loads((HERE.parent / "eval" / "out" / name).read_text(encoding="utf-8"))


def fig2():
    """Evaluation at a glance: (a) meaning at the anchor, (b) the gate with seeded faults, (c) doubt by type. Data from eval/out."""
    ret = {r["station"]: r for r in load("retention.json")}
    gate = {r["fault"]: r for r in load("gate_faults.json")}
    cross = {r["id"]: r for r in load("cross_queries.json")}
    br = load("bridge_wikidata.json")
    W, H = 1760, 590
    s = Fig(W, H)
    top, ph, pw = 20, 550, 556
    xs = [20, 596, 1172]
    for x, t, tag in zip(xs, ("a Meaning at the anchor", "b The gate", "c Doubt"),
                         ("terms that reach a CIDOC CRM class", "seeded faults that were found", "what the type and the age model keep")):
        s.panel(x, top, pw, ph, t, tag)

    def bar(x, y, w, k, n, fill, label, nums):
        s.text(x, y + 12, label, 18, False, INK, maxw=250)
        bx, bw = x + 262, 190
        s.rect(bx, y, bw, 24, GREY, sw=1, rx=4, check=False)
        if k:
            s.rect(bx, y, bw * k / n, 24, fill, sw=1, rx=4, check=False)
        s.text(bx + bw + 12, y + 12, nums, 18, True, INK)

    rows = [("Ogham classes", "1 Ogham ontology (classes)"), ("geo-lod instance types", "2a geo-lod CI (instance types)"),
            ("geo-lod spatial types", "2b geo-lod CI (spatial type values)"), ("MBO classes", "4a MBO ontology (classes)"),
            ("MBO concept types", "4b MBO thesaurus (concept types)")]
    y = 110
    for lab, key in rows:
        r = ret[key]
        bar(xs[0] + 24, y, pw, r["reach_crm"], r["terms"], ORANGE, lab, f"{r['reach_crm']} of {r['terms']}")
        y += 52
    y = s.note(xs[0] + 24, y + 20, "Orange: reaches a CRM class. Grey: stays a label.", pw - 48)
    s.note(xs[0] + 24, y + 6, "20 of 74 findspots carry the spatial type UnknownCategory.", pw - 48)

    g = [("Source removed", "source removed (dct:source)"), ("Status removed", "verification status removed"),
         ("Status outside the list", "verification status outside the list"), ("English label removed", "English label removed"),
         ("Second English label", "second English label added"), ("Scheme removed", "concept scheme removed"),
         ("Colour value malformed", "colour value malformed"), ("Part category removed", "part category removed from a design"),
         ("Parent swapped", "parent swapped for another valid category"), ("Label swapped", "English label swapped with another design's label")]
    y = 110
    for lab, key in g:
        r = gate[key]
        bar(xs[1] + 24, y, pw, r["found"], r["injected"], GREEN, lab, f"{r['found']} of {r['injected']}")
        y += 36
        if lab == "Part category removed":
            s.arrow([(xs[1] + 24, y - 5), (xs[1] + pw - 24, y - 5)], head=False, color="#8a8a84", sw=1, dash="4 4")
            y += 6
    y = s.note(xs[1] + 24, y + 10, "Above the line: faults of form. Below: faults of meaning.", pw - 48)
    s.note(xs[1] + 24, y + 6, "Catalogue: 16 of 16 missing required fields flagged; keyword and licence, 11 of 11 as warning.", pw - 48)

    # panel c: doubt by type (Ogham AMT prototype, 7 stones) and Dingle sensitivity to the age model
    cx = xs[2] + 24
    s.text(cx, 106, "Ogham readings by type of doubt (19 statements)", 18, True, INK, maxw=pw - 48)
    types = [("Uncertainty", 10, ORANGE), ("Fuzzy/wobbly", 5, GREEN), ("Vagueness", 3, "#4c1d95"), ("No doubt marked", 1, GREY)]
    y = 130
    for lab, n, col in types:
        s.text(cx, y + 12, lab, 18, False, INK, maxw=190)
        s.rect(cx + 200, y, 24 * n, 24, col, sw=1, rx=4, check=False)
        s.text(cx + 200 + 24 * n + 12, y + 12, str(n), 18, True, INK)
        y += 34
    s.text(cx, y + 24, "Dingle: samples inside AD 400-700 by age model", 18, True, INK, maxw=pw - 48)
    y += 48
    rng = [("Kilmore", 6, 7), ("Crag Cave", 3, 7), ("BALLIN", 0, 1), ("Ballygisheen", 0, 0), ("All four", 9, 15)]
    ux = 24
    for lab, lo, hi in rng:
        s.text(cx, y + 12, lab, 18, lab == "All four", INK, maxw=190)
        s.rect(cx + 200, y, ux * 15 / 1.0 * 0.0 + 15 * 16, 24, GREY, sw=1, rx=4, check=False)
        if hi:
            s.rect(cx + 200 + lo * 16, y, max((hi - lo) * 16, 6), 24, ORANGE, sw=1, rx=4, check=False)
        s.text(cx + 200 + 15 * 16 + 12, y + 12, f"{lo}-{hi}" if hi != lo else str(lo), 18, True, INK)
        y += 34
    y = s.note(cx, y + 10, "Orange: range across age models (grey: 0 to 15 scale).", pw - 48)
    s.note(cx, y + 4, "Weights are a modelling rule, not probabilities.", pw - 48)
    return s


def fig3():
    """What the ontoterminological reading keeps at the anchor and what stays a label (schematic, no data)."""
    W, H = 1760, 740
    s = Fig(W, H)
    cols = [(20, 330), (440, 760), (1290, 450)]
    for (x, w), t in zip(cols, ("Ontoterminology", "Stated at the anchor", "Stays a label")):
        s.text(x + 6, 36, t, 24, True, INK, maxw=w)
    rows = [
        (("Concept", ["unit of knowledge with essential characteristics"]), ("crm:E22 Human-Made Object", ["made by people; a holy well sits under E26, a water well under E25"], ORANGE),
         ("Hub class", ["Ogham stone (Q2016147) and its place in the hub's tree"], PURPLE)),
        (("Term", ["name of the concept"]), ("Label", ["Ogham stone"], PURPLE),
         ("Variants", ["aliases and labels in other languages"], PURPLE)),
        (("Definition", ["says what the concept is"]), ("Scope note", ["of the class in CIDOC CRM"], GREY),
         ("Hub definition", ["the community's own wording"], GREY)),
        (("Resource", ["the thing the term describes"]), ("DCAT-AP record", ["names source, licence and version"], GREY),
         ("Uncertainty", ["a leading and an alternative reading, each with its source"], GREY)),
        (("Check", ["is the term complete and anchored?"]), ("SHACL gate", ["class declared, record complete"], GREY),
         ("Right meaning?", ["remains a task for curation"], WHITE)),
    ]
    y = 70
    for a, b, c in rows:
        na = s.node(cols[0][0], y, cols[0][1], 106, a[0], a[1], WHITE, 20)
        nb = s.node(cols[1][0], y, cols[1][1], 106, b[0], b[1], b[2], 20)
        nc = s.node(cols[2][0], y, cols[2][1], 106, c[0], c[1], c[2], 20)
        s.arrow([na["r"], nb["l"]], ends=(na["name"], nb["name"]), sw=2.2)
        s.arrow([nb["r"], nc["l"]], ends=(nb["name"], nc["name"]), sw=2.2, dash="7 6")
        y += 124
    s.legend([(PURPLE, "term"), (ORANGE, "CIDOC CRM class"), (GREY, "record or note")], 20, 700, 18)
    return s


def render(fig, name):
    OUT.mkdir(exist_ok=True)
    svg_path = OUT / f"{name}.svg"
    fig.save(svg_path)
    svg = svg_path.read_text(encoding="utf-8")
    png = bytes(resvg_py.svg_to_bytes(svg_string=svg, font_files=FONTS, skip_system_fonts=True, zoom=1.0))
    (OUT / f"{name}.png").write_bytes(png)
    print("written", name)


def main():
    render(fig1(), "fig1_five_stations")
    render(fig2(), "fig2_evaluation")
    render(fig3(), "fig3_term_to_class")


if __name__ == "__main__":
    main()
