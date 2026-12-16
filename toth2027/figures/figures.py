"""ToTh 2027 extended abstract: figures (Words that Hold the Graph Together).

Fig. 1: the biography of one Ogham stone in four stations (community hubs, FAIR Digital Object, designed ontology, SHACL gate).
Edge labels are CIDOC CRM properties (amber chips centred on the arrows), colours follow the house scheme
(term purple, CRM class orange, real object green, records and files grey).
Run (Windows cmd, one line):
  cd /d C:\\git\\figures-tmp-help\\toth2027\\figures && pip install resvg_py pillow && python figures.py
Output: out/fig1_four_stations.svg and .png (1760 px wide, Fira Sans, English, no title or footer inside the figure).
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
    W, H = 1760, 800
    s = Fig(W, H)
    top, ph, pw = 20, 690, 412
    xs = [20, 456, 892, 1328]

    # Station one: community hubs
    x = xs[0]
    s.panel(x, top, pw, ph, "Station one: community hubs", "bound by wikibase-static")
    rec = s.node(x + 20, 100, pw - 40, 124, "Hub records", ["Wikidata item, OSM node, EpiDoc edition", "crm:E31 Document"], GREY, 20)
    term = s.node(x + 56, 290, pw - 112, 96, "Ogham stone", ["hub term, crm:E55 Type"], PURPLE, 22)
    cls = s.node(x + 56, 470, pw - 112, 96, "crm:E22", ["Human-Made Object"], ORANGE, 22)
    s.link(rec, term, "P2 has type", "b", "t", 0.5)
    s.link(cls, term, "P2 has type", "t", "b", 0.5)
    yy = 600
    for ln in svgkit.wrap("Subsumption keeps distinctions: a holy well is anchored to E26, a water well to E25.", 19, pw - 50):
        s.text(x + 24, yy, ln, 19, False, MUTED, maxw=pw - 40)
        yy += 28

    # Station two: the stone as a FAIR Digital Object
    x = xs[1]
    s.panel(x, top, pw, ph, "Station two: FAIR Digital Object", "FDOx bundle and registry")
    reg = s.node(x + 20, 100, pw - 40, 124, "Registry record", ["dcat:Dataset (DCAT-AP)", "crm:E31 Document"], GREY, 20)
    bun = s.node(x + 20, 290, pw - 40, 110, "FDOx bundle", ["MD.cff, RDF, RO-Crate", "crmdig:D1 Digital Object"], GREY, 20)
    stone = s.node(x + 56, 478, pw - 112, 96, "Ogham stone", ["the real object, CIIC 81"], GREEN, 22)
    s.link(reg, bun, "P70 documents", "b", "t", 0.5)
    s.link(bun, stone, "P138 represents", "b", "t", 0.5)
    yy = 600
    for ln in svgkit.wrap("Keywords are skos:Concept below crm:E28, never crm:E55 Type.", 19, pw - 50):
        s.text(x + 24, yy, ln, 19, False, MUTED, maxw=pw - 40)
        yy += 28

    # Station three: a designed ontology
    x = xs[2]
    s.panel(x, top, pw, ph, "Station three: designed ontology", "same pipeline, LEGO pyramid")
    prop = s.node(x + 20, 100, pw - 40, 124, "Interpretation", ["what the model represents", "crminf:I4 Proposition Set"], GREY, 20)
    model = s.node(x + 56, 290, pw - 112, 96, "LEGO pyramid", ["the real object"], GREEN, 22)
    bterm = s.node(x + 56, 470, pw - 112, 96, "Brick term", ["designed, crm:E55 Type"], PURPLE, 22)
    s.link(prop, model, "P129 is about", "b", "t", 0.5)
    s.link(model, bterm, "P2 has type", "b", "t", 0.5)
    yy = 600
    for ln in svgkit.wrap("Every concept names its source and a verification status; a belief carries its confidence.", 19, pw - 50):
        s.text(x + 24, yy, ln, 19, False, MUTED, maxw=pw - 40)
        yy += 28

    # Station four: the gate
    x = xs[3]
    s.panel(x, top, pw, ph, "Station four: the gate", "SHACL across the stations")
    shp = s.node(x + 20, 100, pw - 40, 124, "Shapes", ["label and definition, CRM anchor, catalogue record", "crm:E73 Information Object"], GREY, 20)
    gr = s.node(x + 56, 290, pw - 112, 96, "Graph", ["stations one to three"], GREY, 22)
    rep = s.node(x + 20, 470, pw - 40, 96, "Validation report", ["crm:E73 Information Object"], GREY, 22)
    s.link(shp, gr, "P67 refers to", "b", "t", 0.5)
    s.link(rep, gr, "P129 is about", "t", "b", 0.5)
    yy = 600
    for ln in svgkit.wrap("Failing output returns to curation and is not repaired downstream.", 19, pw - 50):
        s.text(x + 24, yy, ln, 19, False, MUTED, maxw=pw - 40)
        yy += 28

    s.legend([(PURPLE, "term"), (ORANGE, "CIDOC CRM class"), (GREEN, "real object"), (GREY, "record or file"), (AMBER, "CIDOC CRM property")], 30, 745, 18)
    return s


def main():
    OUT.mkdir(exist_ok=True)
    s = fig1()
    svg_path = OUT / "fig1_four_stations.svg"
    s.save(svg_path)
    svg = svg_path.read_text(encoding="utf-8")
    png = bytes(resvg_py.svg_to_bytes(svg_string=svg, font_files=FONTS, skip_system_fonts=True, zoom=1.0))
    (OUT / "fig1_four_stations.png").write_bytes(png)
    print("written", svg_path.name, "and png")


if __name__ == "__main__":
    main()
