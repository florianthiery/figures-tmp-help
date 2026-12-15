"""ToTh 2027 extended abstract: figures (Words that Hold the Graph Together).

Fig. 1: one term (Ogham stone) on its way through three stations: emerges (R1 Meaning), is anchored (R2 Anchor),
becomes findable (R3 Findability). Edge labels are CIDOC CRM properties (amber chips centred on the arrows),
colours follow the house scheme (term purple, CRM class orange, records and labels grey, source vocabularies light green).
Run (Windows cmd, one line):
  cd /d C:\\git\\figures-tmp-help\\toth2027\\figures && pip install resvg_py pillow && python figures.py
Output: out/fig1_three_stations.svg and .png (1760 px wide, Fira Sans, English, no title or footer inside the figure).
"""
from pathlib import Path

import resvg_py

import svgkit
from fira import chip_w, tw
from svgkit import AMBER, GREY, INK, MUTED, ORANGE, PURPLE, WHITE, Svg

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
    W, H = 1760, 880
    s = Fig(W, H)
    top, ph = 20, 690

    # Station one: the term emerges (R1 Meaning)
    x0 = 20
    s.panel(x0, top, 480, ph, "Station one: the term emerges", "R1 Meaning: labels and a definition")
    grown = s.node(x0 + 20, 100, 210, 190, "Grown", ["Ogham concepts, EpiDoc, Wikidata", "crm:E32 Authority Document"], SOURCE, 20)
    designed = s.node(x0 + 250, 100, 210, 190, "Designed", ["Minimal Brick Ontology, SKOS thesaurus", "crm:E32 Authority Document"], SOURCE, 20)
    term1 = s.node(x0 + 90, 390, 300, 104, "Ogham stone", ["crm:E55 Type, skos:Concept"], PURPLE, 22)
    labels = s.node(x0 + 60, 570, 360, 104, "Labels and definition", ["crm:E41 Appellation, SKOS labels"], GREY, 20)
    s.link(grown, term1, "P71 lists", "b", "t", 0.5)
    s.arrow([designed["b"], (x0 + 330, term1["t"][1])], ends=(designed["name"], term1["name"]), sw=2.2)
    s.chip((designed["b"][0] + x0 + 330) / 2, (designed["b"][1] + term1["t"][1]) / 2, "P71 lists")
    s.link(term1, labels, "P1 is identified by", "b", "t", 0.5)

    # Station two: the term is anchored (R2 Anchor)
    x1 = 530
    s.panel(x1, top, 700, ph, "Station two: the term is anchored", "R2 Anchor: a class of CIDOC CRM")
    rows = [("crm:E22", "Human-Made Object", "Ogham stone"),
            ("crm:E26", "Physical Feature", "holy well"),
            ("crm:E25", "Human-Made Feature", "water well")]
    for i, (code, cname, term) in enumerate(rows):
        y = 100 + i * 150
        cls = s.node(x1 + 30, y, 250, 104, code, [cname], ORANGE, 22)
        trm = s.node(x1 + 440, y, 230, 104, term, ["crm:E55 Type"], PURPLE, 22)
        s.link(cls, trm, "P2 has type", "r", "l", 0.5)
    note = "The class follows the essential characteristics of the concept (ISO 704): a holy well and a water well are anchored differently."
    yy = 570
    for ln in svgkit.wrap(note, 19, 640):
        s.text(x1 + 30, yy, ln, 19, False, MUTED, maxw=650)
        yy += 28

    # Station three: the term becomes findable (R3 Findability)
    x2 = 1260
    s.panel(x2, top, 480, ph, "Station three: the term becomes findable", "R3 Findability: DCAT-AP record, facets")
    rec = s.node(x2 + 40, 100, 400, 112, "Registry record", ["dcat:Dataset (DCAT-AP), crm:E31 Document"], GREY, 20)
    term3 = s.node(x2 + 90, 300, 300, 104, "Ogham stone", ["crm:E55 Type, skos:Concept"], PURPLE, 22)
    facet = s.node(x2 + 40, 490, 400, 140, "Facet search", ["instance, region, CIDOC CRM class, source type", "crm:E73 Information Object"], GREY, 20)
    s.link(rec, term3, "P70 documents", "b", "t", 0.5)
    s.link(facet, term3, "P129 is about", "t", "b", 0.5)

    # SHACL gate over all three stations
    gate = "SHACL gate: every term needs a label and a definition (R1), a CRM anchor (R2) and a catalogue record (R3)"
    s.rect(20, 735, 1720, 72, WHITE, sw=1.6, rx=14, dash="9 7", check=False)
    s.text(880, 771, gate, 23, True, INK, anchor="middle", maxw=1680)

    s.legend([(PURPLE, "term"), (ORANGE, "CIDOC CRM class"), (GREY, "record or label"), (SOURCE, "source vocabulary"), (AMBER, "CIDOC CRM property")], 30, 835, 18)
    return s


def main():
    OUT.mkdir(exist_ok=True)
    s = fig1()
    svg_path = OUT / "fig1_three_stations.svg"
    s.save(svg_path)
    svg = svg_path.read_text(encoding="utf-8")
    png = bytes(resvg_py.svg_to_bytes(svg_string=svg, font_files=FONTS, skip_system_fonts=True, zoom=1.0))
    (OUT / "fig1_three_stations.png").write_bytes(png)
    print("written", svg_path.name, "and png")


if __name__ == "__main__":
    main()
