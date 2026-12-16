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
    top, ph, pw = 20, 690, 326
    xs = [20 + i * 346 for i in range(5)]
    sz = 18

    def station(i, title, tag, rec, mid, bot, e1, e2, note):
        x = xs[i]
        s.panel(x, top, pw, ph, title, tag)
        r = s.node(x + 16, 100, pw - 32, 140, rec[0], rec[1], GREY, sz)
        m = s.node(x + 40, 300, pw - 80, 96, mid[0], mid[1], mid[2], 20)
        c = s.node(x + 40, 470, pw - 80, 96, bot[0], bot[1], bot[2], 20)
        s.link(r, m, e1[0], "b", "t", 0.5)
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
    station(1, "2 Geoscience", "geo-lod as RO-Crate",
            ("Findspot records", ["Campanian Ignimbrite findspots, RDF and GeoSPARQL", "crm:E31 Document"]),
            ("CI findspot", ["geoscience term, crm:E55 Type"], PURPLE),
            ("crm:E53", ["Place"], ORANGE),
            ("P2 has type",), ("P2 has type", "up"),
            "Findspots and Ogham sites share places, and the eruption in Wikidata links both fields.")
    station(2, "3 Software", "Chublets and notebooks",
            ("Software record", ["Chublet item or MD.cff of a notebook", "crm:E73 Information Object"]),
            ("Software", ["the tool itself, crmdig:D14"], GREEN),
            ("Keyword", ["Ogham stone, skos:Concept"], PURPLE),
            ("P129 is about",), ("P2 has type", "down"),
            "The same keywords tie a notebook to the stone and to the eruption.")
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

    s.legend([(PURPLE, "term"), (ORANGE, "CIDOC CRM class"), (GREEN, "real object"), (GREY, "record or file"), (AMBER, "CIDOC CRM property")], 30, 745, 18)
    return s


def main():
    OUT.mkdir(exist_ok=True)
    s = fig1()
    svg_path = OUT / "fig1_five_stations.svg"
    s.save(svg_path)
    svg = svg_path.read_text(encoding="utf-8")
    png = bytes(resvg_py.svg_to_bytes(svg_string=svg, font_files=FONTS, skip_system_fonts=True, zoom=1.0))
    (OUT / "fig1_five_stations.png").write_bytes(png)
    print("written", svg_path.name, "and png")


if __name__ == "__main__":
    main()
