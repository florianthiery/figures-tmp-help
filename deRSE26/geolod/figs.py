"""Figures for the revised paper "Two Sides of the FAIR4RS Coin" (deRSE26 / ECEASST) that are built here and not in the geo-lod project.
Same house style as ../geographs/figs.py (STYLE.md there): this file imports its building blocks (Fig, badge, basemap, ...) and only writes into ./out.
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install resvg_py pillow rdflib pyyaml && python figs.py mis_model
Output: out/<name>.svg and out/<name>.png (use the PNG in LaTeX)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'geographs'))
import figs as G                                          # building blocks of the geographs figures
from figs import MIN_TYPE, INST, CLS, TERM, INK, MUT, tw, badge
from rdflib import Graph, URIRef, RDF, RDFS

class Fig(G.Fig):
    def done(s):                                          # same as the parent, but into ./out of this folder
        keep = G.HERE; G.HERE = HERE
        try: super().done()
        finally: G.HERE = keep

CRM = 'http://www.cidoc-crm.org/cidoc-crm/'; GL = 'http://w3id.org/geo-lod/'
PFX = {GL + 'vocab/mis/': 'mis:', GL + 'epica/': 'epica:', GL + 'trs/': 'trs:', GL: 'geolod:'}
def short(iri):
    for k in sorted(PFX, key=len, reverse=True):
        if str(iri).startswith(k): return PFX[k] + str(iri)[len(k):]
    return str(iri)
def U(ns, n): return URIRef(ns + n)

# ---------------------------------------------------------------- how the beginning of a Marine Isotope Stage is modelled
def mis_model():
    g = Graph(); g.parse(os.path.join(HERE, 'data/mis5_subset.ttl'))
    P140, P141, P177 = (U(CRM, n) for n in ('P140_assigned_attribute_to', 'P141_assigned', 'P177_assigned_property_of_type'))
    stage = U(GL + 'vocab/mis/', 'MIS_5'); assert (stage, RDF.type, U(GL, 'MarineIsotopeStage')) in g
    ages = sorted((a for a in g.subjects(P140, stage) if g.value(a, P177) == U(GL, 'PeriodBeginning')), key=lambda a: g.value(a, U(GL, 'assignmentStatus')) != U(GL, 'LeadingAssignment'))
    depths = [a for a in g.subjects(P140, stage) if g.value(a, P177) == U(GL, 'MISBoundaryDepth')]
    assert len(ages) == 2 and len(depths) == 5, (len(ages), len(depths))
    ORDER = ['EDC2-gas', 'EDC2-ice', 'EDC3-ice', 'AICC2023-ice', 'AICC2023-gas']               # same order as the columns of the old depth figure
    depths.sort(key=lambda a: ORDER.index(str(g.value(a, U(GL, 'inChronology'))).split('/')[-1]))
    TP = U('http://www.w3.org/2006/time#', 'numericPosition')
    lead_tp = g.value(ages[0], P141)
    for a in depths: assert g.value(a, U('http://www.w3.org/ns/prov#', 'wasDerivedFrom')) == lead_tp   # every depth comes from the leading age
    H = 1680; f = Fig('mis_model', H)
    def title(y, letter, text):
        badge(f, 20, y, letter, 40); f.text(76, y + 30, text, 28, 500, INK, 'start')
    def line(x1, y1, x2, y2): f.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#000" stroke-width="2.5"/>')
    # ---- (A) one boundary, two readings of its age
    title(16, 'A', 'One stage boundary, two readings of its age')
    SW, SH, sy = 420, 96, 96
    f.box(850 - SW / 2, sy, SW, SH, INST, [short(stage), 'a geolod:MarineIsotopeStage'])
    cols = [(30, ages[0]), (880, ages[1])]
    ay = 300; AW, AH = 470, 96
    for x0, a in cols:
        f.box(x0, ay, AW, AH, INST, [short(a), 'a geolod:MISAttributeAssignment'])
        tx = 700 if x0 < 800 else 1000                                                  # arrow ends at the stage box, off its centre so the two arrows do not meet
        f.arrow(x0 + AW / 2, ay, tx, sy + SH); f.chip((x0 + AW / 2 + tx) / 2, (ay + sy + SH) / 2, 'crm:P140_assigned_attribute_to')
        xb = x0 + 40
        tp = g.value(a, P141); st = g.value(a, U(GL, 'assignmentStatus')); so = g.value(a, U('http://purl.org/dc/terms/', 'source'))
        age = f'{float(g.value(tp, TP)):.1f} ka BP'; trs = short(g.value(tp, U('http://www.w3.org/2006/time#', 'hasTRS')))
        bx, bw = xb + 330, 380; kids = (('crm:P141_assigned', [age, 'a time:TimePosition', 'hasTRS ' + trs], INST, INK),
                                                 ('geolod:assignmentStatus', [short(st)], TERM, '#fff'), ('dct:source', [short(so)], '#fff', INK))
        top = ay + AH + 34; last = top
        for lab, lines, fill, tc in kids:
            h = 32 + 30.7 * len(lines) if len(lines) > 1 else 64
            yy = top + h / 2; last = yy; f.arrow(xb, yy, bx, yy); f.chip((xb + bx) / 2, yy, lab); f.box(bx, yy - h / 2, bw, h, fill, lines, tc=tc); top += h + 18
        line(xb, ay + AH, xb, last)
    # ---- divider
    f.o.append(f'<line x1="20" y1="780" x2="{G.W - 20}" y2="780" stroke="#d4d4d0" stroke-width="2"/>')
    # ---- (B) one age, five depths
    title(812, 'B', 'The leading age, carried into depth on five timescales')
    r0, RH = 900, 150; n = len(depths)
    cy = [r0 + RH * i + RH / 2 for i in range(n)]
    TPW = 270; ax, aw, ah = 600, 510, 96
    bus_l, bus_r = 320, 1135; ox, ow = 1420, 260
    mid = (cy[0] + cy[-1]) / 2
    f.box(20, mid - 75, TPW, 150, INST, ['mis:tp_railsback2015', '_MIS_5_begin', f'{float(g.value(lead_tp, TP)):.1f} ka BP'])
    line(bus_l, cy[0], bus_l, cy[-1]); f.arrow(bus_l, mid, 20 + TPW, mid)
    line(bus_r, cy[0] - 38, bus_r, cy[-1] + 38)
    for a, c in zip(depths, cy):
        f.box(ax, c - ah / 2, aw, ah, INST, [short(a), 'a geolod:MISAttributeAssignment'])
        line(ax, c, bus_l, c); f.chip((ax + bus_l) / 2, c, 'prov:wasDerivedFrom')
        line(ax + aw, c, bus_r, c)
        chron = g.value(a, U(GL, 'inChronology')); dp = g.value(a, P141); m = float(g.value(dp, U(GL, 'atDepth_m')))
        assert (dp, RDF.type, U(GL, 'DepthPosition')) in g and g.value(a, U(GL, 'interpolationMethod')) == U(GL, 'LinearInterpolation')
        for yy, lab, lines, fill, tc in ((c - 38, 'geolod:inChronology', [short(chron)], TERM, '#fff'), (c + 38, 'crm:P141_assigned', [f'{m:.2f} m', 'geolod:DepthPosition'], INST, INK)):
            h = 62 if len(lines) == 1 else 64
            f.arrow(bus_r, yy, ox, yy); f.chip((bus_r + ox) / 2, yy, lab); f.box(ox, yy - h / 2, ow, h, fill, lines, tc=tc, size=MIN_TYPE)
    f.done()

if __name__ == '__main__':
    want = sys.argv[1:] or ['mis_model']
    if 'mis_model' in want: mis_model()
