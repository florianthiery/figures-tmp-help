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

# ---------------------------------------------------------------- CI findspots: the source region, the West Eifel, one core as a graph node
import json, math, re
from rdflib import Namespace
LAND, SEA, COAST = G.LAND, G.SEA, G.COAST
RIVER, FOREST = '#8fb4cf', '#e1e8d3'
PYRO, EFF = '#8B2FC9', '#D9BFE8'                  # colours of the classification in fionaschenk/petrography-classification (same as the Walsdorf paper)
def J(name): return json.load(open(os.path.join(HERE, 'data', name), encoding='utf8'))
def mapview(f, mx, my, mw, lon0, lon1, lat0, lat1, cid, fill):
    latc = (lat0 + lat1) / 2; kx = mw / (lon1 - lon0); ky = kx / math.cos(math.radians(latc)); mh = (lat1 - lat0) * ky
    X = lambda lo: mx + (lo - lon0) * kx; Y = lambda la: my + (lat1 - la) * ky
    f.o.append(f'<clipPath id="{cid}"><rect x="{mx}" y="{my}" width="{mw}" height="{mh:.1f}"/></clipPath>')
    f.o.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh:.1f}" fill="{fill}"/><g clip-path="url(#{cid})">')
    return X, Y, mh, ky
def P(X, Y, pts): return ' '.join(('M' if i == 0 else 'L') + f'{X(p[0]):.1f},{Y(p[1]):.1f}' for i, p in enumerate(pts))
def endmap(f, mx, my, mw, mh): f.o.append('</g>'); f.o.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh:.1f}" fill="none" stroke="#000" stroke-width="2"/>')
def frange(a, b, step):
    v = math.ceil(a / step - 1e-9) * step
    while v <= b + 1e-9: yield round(v, 6); v += step
def graticule(f, X, Y, mx, my, mw, mh, lon0, lon1, lat0, lat1, dlon, dlat):
    for lo in frange(lon0, lon1, dlon): f.o.append(f'<line x1="{X(lo):.1f}" y1="{my}" x2="{X(lo):.1f}" y2="{my + mh:.1f}" stroke="#fff" stroke-width="1.6" stroke-dasharray="3 6" opacity="0.95"/>')
    for la in frange(lat0, lat1, dlat): f.o.append(f'<line x1="{mx}" y1="{Y(la):.1f}" x2="{mx + mw}" y2="{Y(la):.1f}" stroke="#fff" stroke-width="1.6" stroke-dasharray="3 6" opacity="0.95"/>')
def ticks(f, X, Y, mx, my, mw, mh, lon0, lon1, lat0, lat1, dlon, dlat):         # drawn after endmap: ticks and degree labels outside the frame
    for lo in frange(lon0, lon1, dlon):
        f.o.append(f'<line x1="{X(lo):.1f}" y1="{my + mh:.1f}" x2="{X(lo):.1f}" y2="{my + mh + 8:.1f}" stroke="#000" stroke-width="2"/>'); f.text(X(lo), my + mh + 34, f'{lo:g}°E', MIN_TYPE, 400, MUT)
    for la in frange(lat0, lat1, dlat):
        f.o.append(f'<line x1="{mx - 8}" y1="{Y(la):.1f}" x2="{mx}" y2="{Y(la):.1f}" stroke="#000" stroke-width="2"/>'); f.text(mx - 12, Y(la) + 8, f'{la:g}°N', MIN_TYPE, 400, MUT, 'end')
def halo(f, x, y, t, anchor='start', fill=INK, size=MIN_TYPE, w=400, bg=LAND):
    assert size >= MIN_TYPE
    f.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Fira Sans" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" stroke="{bg}" stroke-width="6" stroke-linejoin="round" paint-order="stroke">{G.esc(t)}</text>')
def star(f, cx, cy, r=24):
    pts = ' '.join(f'{cx + (r if i % 2 == 0 else r * 0.45) * math.sin(math.pi * i / 5):.1f},{cy - (r if i % 2 == 0 else r * 0.45) * math.cos(math.pi * i / 5):.1f}' for i in range(10))
    f.o.append(f'<polygon points="{pts}" fill="{TERM}" stroke="#000" stroke-width="1.5"/>')
def tri(f, cx, cy, r=11):
    f.o.append(f'<polygon points="{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy + r * 0.8:.1f} {cx - r:.1f},{cy + r * 0.8:.1f}" fill="{INK}" stroke="#fff" stroke-width="1.5"/>')
def dot(f, cx, cy, r=7, fill='#fff'): f.o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="#000" stroke-width="1.4"/>')
def mark(f, cx, cy, label, fill, r=25):                                   # numbered or lettered circle, as in the CI map of the paper
    f.o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="#000" stroke-width="1.5"/>'); f.text(cx, cy + 8.5, label, MIN_TYPE, 500, '#fff')
def leader(f, x1, y1, x2, y2): f.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#000" stroke-width="2"/><circle cx="{x1:.1f}" cy="{y1:.1f}" r="4.5" fill="#000"/>')
def credit(f, x, y, t, anchor='start'): f.o.append(f'<text x="{x}" y="{y}" font-family="Fira Sans" font-size="19" font-style="italic" fill="{MUT}" text-anchor="{anchor}">{G.esc(t)}</text>')
def plabel(f, x, y, n, right):
    if x + 14 + tw(n, MIN_TYPE) > right - 8: halo(f, x - 12, y + 8, n, 'end', INK)
    else: halo(f, x + 12, y + 8, n, 'start', INK)
def km(a, b): return math.hypot((a[0] - b[0]) * 111.32 * math.cos(math.radians((a[1] + b[1]) / 2)), (a[1] - b[1]) * 110.57)

RED = G.RED; INK = G.INK; MUT = G.MUT; CLS = G.CLS; TERM = G.TERM; INST = G.INST
SKOS = Namespace('http://www.w3.org/2004/02/skos/core#'); PROV = Namespace('http://www.w3.org/ns/prov#')
EXTRA = {'http://www.w3.org/ns/prov#': 'prov:', 'https://pleiades.stoa.org/places/vocab#': 'pleiades:', 'http://www.opengis.net/ont/sf#': 'sf:', 'http://www.ics.forth.gr/isl/CRMgeo/': 'crmgeo:'}
def sh(o):
    o = str(o)
    for k, v in EXTRA.items():
        if o.startswith(k): return v + o[len(k):]
    return G.short(o)
def extshort(o):
    o = str(o); m = re.search(r'wikidata\.org/entity/(Q\d+)', o)
    if m: return 'wd:' + m.group(1)
    m = re.search(r'openstreetmap\.org/(node|way|relation)/(\d+)', o)
    return f'osm:{m.group(1)}/{m.group(2)}' if m else G.short(o)

def site_graph(f, g, site, x_node, top, bus, bx0, bw, name_lines):
    """RDF detail of one findspot ('medium' level): classes, geometry, certainty, spatial type, literature, links, provenance. Everything read from the graph."""
    iri = site['iri']; gi = g.value(iri, G.GEO.hasGeometry)
    types = sorted(sh(t) for t in g.objects(iri, RDF.type)); lits = sorted(str(x) for x in g.objects(iri, G.GL.hasLiteratureReference))
    level = G.short(g.value(iri, G.GL.hasCertaintyLevel)); desc = str(g.value(iri, G.GL.hasCertaintyDescription)); spatial = G.short(g.value(iri, G.GL.hasSpatialType))
    links = sorted(extshort(x) for x in g.objects(iri, SKOS.closeMatch)); repo = str(g.value(iri, PROV.wasDerivedFrom)); wkt = re.search(r'POINT\s*\([^)]*\)', site['wkt']).group(0)
    assert lits and links and repo.startswith('https://github.com/') and len(types) >= 4
    L = lambda n: n * 30.7 + 26
    rows = [('rdf:type', 'box', types, CLS, '#fff', L(len(types))), ('geo:hasGeometry', 'geom', None, None, None, 184),
            ('geolod:hasCertaintyLevel', 'box', [level], TERM, '#fff', 64), ('geolod:hasCertaintyDescription', 'box', G.wrap(desc, bw - 40), '#fff', INK, None),
            ('geolod:hasSpatialType', 'box', [spatial], TERM, '#fff', 64), ('geolod:hasLiteratureReference', 'box', lits, '#fff', INK, L(len(lits))),
            ('skos:closeMatch', 'ext', links, '#fff', INK, L(len(links))), ('prov:wasDerivedFrom', 'ext', ['GitHub:'] + repo.replace('https://github.com/', '').split('/'), '#fff', INK, L(3))]
    hs = [max(64, r[5] if r[5] else L(len(r[2]))) for r in rows]
    gap = 16; ys = []; y = top
    for h_ in hs: ys.append(y); y += h_ + gap
    cs = [a + (32 if r[1] == 'geom' else h_ / 2) for a, h_, r in zip(ys, hs, rows)]; mid = (cs[0] + cs[-1]) / 2
    nw = bus - 40 - x_node
    f.box(x_node, mid - 55, nw, 110, INST, name_lines)
    f.o.append(f'<line x1="{x_node + nw}" y1="{mid:.1f}" x2="{bus}" y2="{mid:.1f}" stroke="#000" stroke-width="2.5"/><line x1="{bus}" y1="{cs[0]:.1f}" x2="{bus}" y2="{cs[-1]:.1f}" stroke="#000" stroke-width="2.5"/>')
    for (lab, kind, val, fill, tc, _), a, h_, c in zip(rows, ys, hs, cs):
        f.arrow(bus, c, bx0, c); f.chip((bus + bx0) / 2, c, lab)
        if kind in ('box', 'ext'): f.box(bx0, a, bw, h_, fill, val, tc=tc, dash=(kind == 'ext'))
        else:
            f.box(bx0, a, bw, 64, INST, [sh(gi), 'a sf:Point']); f.arrow(bx0 + bw / 2, a + 64, bx0 + bw / 2, a + 120); f.chip(bx0 + bw / 2, a + 92, 'geo:asWKT')
            f.box(bx0, a + 120, bw, 64, '#1f1f1d', [wkt], tc='#fff')
    return ys[-1] + hs[-1]

def legend(f, x0, y0, items, step=56):
    for i, (k, t) in enumerate(items):
        y = y0 + i * step; x = x0
        if k == 'star': star(f, x + 22, y, 20)
        elif k == 'dot': dot(f, x + 22, y, 8)
        elif k == 'arch': mark(f, x + 22, y, '1', CLS, 21)
        elif k == 'E': mark(f, x + 22, y, 'E', '#166534', 21)
        elif k == 'tri': tri(f, x + 22, y, 12)
        elif k == 'town': f.o.append(f'<rect x="{x + 17}" y="{y - 5}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>')
        elif k == 'lake': f.o.append(f'<rect x="{x}" y="{y - 16}" width="44" height="32" fill="{SEA}" stroke="#7fa7c4" stroke-width="1.6"/>')
        elif k == 'ring': f.o.append(f'<circle cx="{x + 22}" cy="{y}" r="17" fill="none" stroke="#8a877d" stroke-width="1.8" stroke-dasharray="8 6"/>')
        elif k == 'hl': f.o.append(f'<circle cx="{x + 22}" cy="{y}" r="16" fill="none" stroke="{RED}" stroke-width="4"/>')
        elif k in ('pyro', 'eff'): f.o.append(f'<rect x="{x}" y="{y - 16}" width="44" height="32" fill="{PYRO if k == "pyro" else EFF}" fill-opacity="{0.6 if k == "pyro" else 1}" stroke="#000" stroke-width="1.2"/>')
        elif k == 'green': f.o.append(f'<rect x="{x + 8}" y="{y - 16}" width="26" height="32" fill="#7fc400"/>')
        elif k == 'dash': f.o.append(f'<rect x="{x + 8}" y="{y - 16}" width="26" height="32" fill="url(#hatch)" stroke="#555" stroke-width="1.5"/>')
        f.text(x + 62, y + 8, t, MIN_TYPE, 400, INK, 'start')

def _ci_common():
    g, S = G.load_ci(); by = {s['id']: s for s in S}
    for s_ in S: s_['arch'] = (s_['iri'], RDF.type, U(G.GL, 'CIArchaeologicalSite')) in g
    A = sorted((s_ for s_ in S if s_['arch']), key=lambda s_: km((14.14, 40.83), (s_['lon'], s_['lat'])))
    assert A[0]['label'].startswith('Castelcivita') and len(A) == 12
    return g, S, by, A

def ci_campania():
    g, S, by, A = _ci_common(); SRC = (14.14, 40.83); cc = A[0]
    f = Fig('ci_campania', 1900)
    def title(x, y, letter, text): badge(f, x, y, letter, 40); f.text(x + 56, y + 30, text, 28, 500, INK, 'start')
    mxA, myA, mwA = 95, 90, 1000; lonA, latA = (13.85, 15.35), (40.38, 41.18)
    title(20, 16, 'A', 'Source region and nearest archaeological site')
    X, Y, mh, ky = mapview(f, mxA, myA, mwA, *lonA, *latA, 'mapA', SEA); D = J('osm_campania.json')
    for ring in D['land']: f.o.append(f'<path d="{P(X, Y, ring)}Z" fill="{LAND}" stroke="{COAST}" stroke-width="1.4"/>')
    for l in D['rivers']: f.o.append(f'<path d="{P(X, Y, l)}" fill="none" stroke="{RIVER}" stroke-width="1.8" stroke-linejoin="round"/>')
    graticule(f, X, Y, mxA, myA, mwA, mh, *lonA, *latA, 0.5, 0.5)
    sx, sy = X(SRC[0]), Y(SRC[1]); pk = ky / 110.57
    for r_km in (25, 50, 75, 100):
        f.o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r_km * pk:.1f}" fill="none" stroke="#8a877d" stroke-width="1.8" stroke-dasharray="8 6"/>')
        lx, ly = sx + r_km * pk * math.sin(math.radians(184)), sy - r_km * pk * math.cos(math.radians(184))
        if mxA + 60 < lx < mxA + mwA - 60 and myA + 30 < ly < myA + mh - 20: halo(f, lx, ly + 8, f'{r_km} km', 'middle', MUT)
    for v in D['volcanoes']:
        if v['n'] != 'Campi Flegrei': tri(f, X(v['x']), Y(v['y']), 10)
    mxR = mxA + mwA
    for c in D['places']:
        if c['t'] == 'city' and lonA[0] < c['x'] < lonA[1] and latA[0] < c['y'] < latA[1]:
            f.o.append(f'<rect x="{X(c["x"]) - 5:.1f}" y="{Y(c["y"]) - 5:.1f}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>'); plabel(f, X(c['x']), Y(c['y']), c['n'], mxR)
    cam = [s_ for s_ in S if lonA[0] < s_['lon'] < lonA[1] and latA[0] < s_['lat'] < latA[1] and not s_['arch']]
    for s_ in cam: dot(f, X(s_['lon']), Y(s_['lat']), 7)
    star(f, sx, sy, 26)
    cx_, cy_ = X(cc['lon']), Y(cc['lat'])
    f.o.append(f'<circle cx="{cx_:.1f}" cy="{cy_:.1f}" r="22" fill="none" stroke="{RED}" stroke-width="4"/>'); mark(f, cx_ + 3, cy_ + 3, '1', CLS, 17)
    d_km = km(SRC, (cc['lon'], cc['lat'])); assert 90 < d_km < 105
    halo(f, cx_ - 34, cy_ + 8, 'Castelcivita Cave', 'end', INK, w=500)
    endmap(f, mxA, myA, mwA, mh); ticks(f, X, Y, mxA, myA, mwA, mh, *lonA, *latA, 0.5, 0.5)
    credit(f, mxA + mwA - 6, myA + mh - 10, 'Map data: OpenStreetMap contributors', 'end')
    legend(f, 1140, myA + 20, [('star', 'Phlegraean Fields (source)'), ('dot', 'tephra findspot'), ('arch', 'archaeological site, numbered by'), ('', '   distance as in the CI map'), ('tri', 'volcano (OpenStreetMap)'), ('ring', 'distance from the source'), ('hl', 'example shown in B')], 58)
    y2 = myA + mh + 70
    title(20, y2, 'B', 'Castelcivita Cave in the graph (%d km from the source)' % round(d_km))
    bot = site_graph(f, g, cc, 20, y2 + 90, 420, 900, 770, [G.short(cc['iri']), 'Castelcivita Cave'])
    f.h = int(bot + 40); f.done(); print('ci_campania: findspots', len(cam), 'dist', round(d_km, 1), 'h', f.h)

CORES = {'AU3': dict(r=(68.0, 70.0), green=(68.60, 69.60), dash=(69.50, 69.60)),      # CI interval from Schenk et al. (2024); dashed interval read from their Fig. 3
         'AU4': dict(r=(68.0, 70.0), green=(69.05, 69.70), dash=(69.55, 69.70)),
         'DE3': dict(r=(49.5, 50.5), green=(50.00, 50.40), dash=(50.10, 50.40))}
def cores_panel(f, x0, y0, w, h):
    f.o.append('<defs><pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="10" height="10" fill="#fff"/><line x1="0" y1="0" x2="0" y2="10" stroke="#555" stroke-width="3"/></pattern></defs>')
    colw = w / 3
    for i, (k, c) in enumerate(CORES.items()):
        cx = x0 + i * colw; ax = cx + 70; col_x = ax + 10; cw_ = 70
        r0, r1 = c['r']; Yd = lambda d: y0 + 56 + (d - r0) / (r1 - r0) * (h - 56)
        f.text(col_x + cw_ / 2 + 30, y0 + 34, f'E{i + 1} · {k}', 28, 700, INK)
        f.o.append(f'<rect x="{col_x}" y="{Yd(r0):.1f}" width="{cw_}" height="{Yd(r1) - Yd(r0):.1f}" fill="#d9c2a3" stroke="#000" stroke-width="2"/>')
        for d in frange(r0, r1, 0.1):
            f.o.append(f'<line x1="{ax - 10}" y1="{Yd(d):.1f}" x2="{ax}" y2="{Yd(d):.1f}" stroke="#000" stroke-width="2"/>'); f.text(ax - 16, Yd(d) + 8, f'{d:.1f}', MIN_TYPE, 400, MUT, 'end')
        f.o.append(f'<line x1="{ax}" y1="{Yd(r0):.1f}" x2="{ax}" y2="{Yd(r1):.1f}" stroke="#000" stroke-width="2"/>')
        g0, g1 = c['green']; d0, d1 = c['dash']
        f.o.append(f'<rect x="{col_x + cw_ + 6}" y="{Yd(g0):.1f}" width="26" height="{Yd(g1) - Yd(g0):.1f}" fill="#7fc400"/>')
        f.o.append(f'<rect x="{col_x + cw_ + 38}" y="{Yd(d0):.1f}" width="26" height="{Yd(d1) - Yd(d0):.1f}" fill="url(#hatch)" stroke="#555" stroke-width="1.5"/>')
        f.text(col_x + cw_ / 2 + 30, Yd(r1) + 38, 'Depth [m]', MIN_TYPE, 400, MUT)

def ci_eifel():
    g, S, by, A = _ci_common(); au3, au4, de3 = by[201], by[202], by[203]
    assert [x['label'] for x in (au3, au4, de3)] == ['Auel Maar AU3', 'Auel Maar AU4', 'Dehner Maar DE3']
    f = Fig('ci_eifel', 2400)
    def title(x, y, letter, text): badge(f, x, y, letter, 40); f.text(x + 56, y + 30, text, 28, 500, INK, 'start')
    # ---- A: West Eifel
    mxB, myB, mwB = 95, 90, 820; lonB, latB = (6.35, 7.20), (50.05, 50.42)
    title(20, 16, 'A', 'West Eifel Volcanic Field')
    X, Y, mh, ky = mapview(f, mxB, myB, mwB, *lonB, *latB, 'mapB', LAND); Gm = J('wevf_geology.json')
    for key, col, op in (('eff', EFF, 1), ('pyro', PYRO, 0.6)):
        for poly in Gm[key]: f.o.append(f'<path d="{" ".join(P(X, Y, r) + "Z" for r in poly)}" fill="{col}" fill-opacity="{op}" fill-rule="evenodd" stroke="none"/>')
    E_ = J('osm_eifel.json')
    for l in E_['rivers']: f.o.append(f'<path d="{P(X, Y, l)}" fill="none" stroke="{RIVER}" stroke-width="1.8" stroke-linejoin="round"/>')
    for w_ in E_['water']:
        for r_ in w_['r']:
            xs = [p[0] for p in r_]
            if re.search(r'Maar|See', w_['n']) or max(xs) - min(xs) > 0.012: f.o.append(f'<path d="{P(X, Y, r_)}Z" fill="{SEA}" stroke="#7fa7c4" stroke-width="1.6"/>')
    graticule(f, X, Y, mxB, myB, mwB, mh, *lonB, *latB, 0.5, 0.1)
    mxR = mxB + mwB
    for c in E_['places']:
        if lonB[0] < c['x'] < lonB[1] and latB[0] < c['y'] < latB[1]:
            f.o.append(f'<rect x="{X(c["x"]) - 5:.1f}" y="{Y(c["y"]) - 5:.1f}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>'); plabel(f, X(c['x']), Y(c['y']), c['n'], mxR)
    for v in E_['volcanoes']:
        if v['t'] != 'volcanic field' and lonB[0] < v['x'] < lonB[1] and latB[0] < v['y'] < latB[1]: tri(f, X(v['x']), Y(v['y']), 10)
    ax_, ay_ = X(au3['lon']), Y(au3['lat']); dx_, dy_ = X(de3['lon']), Y(de3['lat'])
    f.o.append(f'<circle cx="{ax_:.1f}" cy="{ay_:.1f}" r="18" fill="none" stroke="{RED}" stroke-width="4"/>')
    leader(f, ax_, ay_, ax_ - 50, ay_ - 72); mark(f, ax_ - 50, ay_ - 72, 'E1', '#166534'); leader(f, ax_, ay_, ax_ + 50, ay_ - 72); mark(f, ax_ + 50, ay_ - 72, 'E2', '#166534')
    leader(f, dx_, dy_, dx_ - 52, dy_ - 40); mark(f, dx_ - 52, dy_ - 40, 'E3', '#166534')
    endmap(f, mxB, myB, mwB, mh); ticks(f, X, Y, mxB, myB, mwB, mh, *lonB, *latB, 0.5, 0.1)
    credit(f, mxB + mwB - 6, myB + mh - 10, 'Map data: OpenStreetMap contributors; geology: GÜK250 © BGR, modified', 'end')
    # ---- B: cores
    xB = 985; title(xB - 20, 16, 'B', 'Cores E1–E3 (AU3, AU4, DE3)')
    cores_panel(f, xB, 90, 700, mh - 80)
    y_leg = myB + mh + 80
    legend(f, 30, y_leg, [('tri', 'volcano as mapped in OpenStreetMap'), ('pyro', 'pyroclastic deposits (Quaternary)'), ('eff', 'lava (Quaternary)')], 56)
    legend(f, 700, y_leg, [('lake', 'maar lake and water'), ('E', 'Eifel core (E1–E3)'), ('green', 'green clinopyroxenes present')], 56)
    legend(f, 1250, y_leg, [('dash', 'distorted grains present'), ('hl', 'Auel Maar, enlarged in C and D')], 56)
    f.o.append(f'<line x1="20" y1="{y_leg + 130}" x2="{G.W - 20}" y2="{y_leg + 130}" stroke="#d4d4d0" stroke-width="2"/>')
    # ---- C: Auel Maar close-up
    y2 = y_leg + 160
    title(20, y2, 'C', 'Auel Maar, two cores 45 m apart')
    mxC, myC, mwC = 20, y2 + 64, 560; lonC, latC = (6.580, 6.612), (50.2705, 50.2905)
    X, Y, mh2, ky = mapview(f, mxC, myC, mwC, *lonC, *latC, 'mapC', LAND)
    Au = J('osm_auel.json'); fillc = {'forest': FOREST, 'scrub': '#e8e6d0', 'residential': '#e4e2dc', 'cemetery': '#e4e2dc', 'farmyard': '#e4e2dc', 'water': SEA}
    for k in ['forest', 'scrub', 'residential', 'cemetery', 'farmyard', 'water']:
        for a_ in Au['area']:
            if a_['k'] == k: f.o.append(f'<path d="{P(X, Y, a_["r"])}Z" fill="{fillc[k]}" stroke="none"/>')
    for p_ in Au['paths']:
        if p_['k'] in ('tertiary', 'residential', 'unclassified', 'service'): f.o.append(f'<path d="{P(X, Y, p_["l"])}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/><path d="{P(X, Y, p_["l"])}" fill="none" stroke="{COAST}" stroke-width="1.6" stroke-linecap="round"/>')
        else: f.o.append(f'<path d="{P(X, Y, p_["l"])}" fill="none" stroke="#a9a69a" stroke-width="1.6" stroke-dasharray="6 4"/>')
    px3, py3, px4, py4 = X(au3['lon']), Y(au3['lat']), X(au4['lon']), Y(au4['lat'])
    f.o.append(f'<circle cx="{px3:.1f}" cy="{py3:.1f}" r="16" fill="none" stroke="{RED}" stroke-width="4"/>')
    leader(f, px3, py3, px3 + 90, py3 - 70); mark(f, px3 + 90, py3 - 70, 'E1', '#166534'); leader(f, px4, py4, px4 + 90, py4 + 70); mark(f, px4 + 90, py4 + 70, 'E2', '#166534')
    bar = 500 / (111320 * math.cos(math.radians(50.28))) * (mwC / (lonC[1] - lonC[0]))
    f.o.append(f'<line x1="{mxC + 24}" y1="{myC + mh2 - 40:.1f}" x2="{mxC + 24 + bar:.1f}" y2="{myC + mh2 - 40:.1f}" stroke="#000" stroke-width="5"/>'); halo(f, mxC + 24 + bar + 12, myC + mh2 - 31, '500 m', 'start', INK)
    endmap(f, mxC, myC, mwC, mh2); credit(f, mxC + mwC - 6, myC + mh2 - 10, 'Map data: OpenStreetMap contributors', 'end')
    # ---- D: AU3
    title(620, y2, 'D', 'Auel Maar AU3 (E1) in the graph')
    bot = site_graph(f, g, au3, 620, y2 + 90, 890, 1320, 360, [G.short(au3['iri']), 'Auel Maar AU3'])
    f.h = int(max(bot, myC + mh2) + 40); f.done(); print('ci_eifel h', f.h)

if __name__ == '__main__':
    want = sys.argv[1:] or ['mis_model']
    if 'mis_model' in want: mis_model()
    if 'ci_campania' in want: ci_campania()
    if 'ci_eifel' in want: ci_eifel()
