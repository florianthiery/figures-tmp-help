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

DCT = Namespace('http://purl.org/dc/terms/')
def textw(t, size=MIN_TYPE, w=400): return tw(t, size, w)
def callout(f, px, py, bx, by, text, bold=False, fill='#fff'):
    """Label box centred on (bx, by) with a leader line to the point (px, py)."""
    w_ = textw(text, MIN_TYPE, 500 if bold else 400) + 26; h_ = 40
    ex = min(max(px, bx - w_ / 2 + 12), bx + w_ / 2 - 12); ey = by + h_ / 2 if py > by else by - h_ / 2
    f.o.append(f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="#000" stroke-width="2"/><circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#000"/>')
    f.o.append(f'<rect x="{bx - w_ / 2:.1f}" y="{by - h_ / 2:.1f}" width="{w_:.1f}" height="{h_}" rx="8" fill="{fill}" stroke="#000" stroke-width="2"/>')
    f.text(bx, by + 8.5, text, MIN_TYPE, 500 if bold else 400, INK)
def elbow(f, pts):
    f.o.append(f'<path d="{"M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts[:-1])}" fill="none" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>')
    f.arrow(pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1])
def ne_rings(lon0, lon1, lat0, lat1):
    from shapely.geometry import shape, box
    d = json.load(open(os.path.join(HERE, '..', 'geographs', 'data', 'ne_50m_land.geojson'), encoding='utf8')); fr = box(lon0, lat0, lon1, lat1); out = []
    for ft in d['features']:
        g = shape(ft['geometry']).intersection(fr)
        for p in (g.geoms if hasattr(g, 'geoms') else [g]):
            if p.geom_type == 'Polygon' and not p.is_empty: out.append([[x, y] for x, y in p.exterior.coords])
    return out

def site_graph(f, g, site, x_node, top, bus, bx0, bw, name_lines):
    """RDF detail of one findspot: classes, geometry, certainty, spatial type, literature, links, licence and creators. Everything is read from the graph."""
    iri = site['iri']; gi = g.value(iri, G.GEO.hasGeometry)
    types = sorted(sh(t) for t in g.objects(iri, RDF.type) if str(t).startswith('http://w3id.org/geo-lod/CI'))
    lits = sorted(str(x) for x in g.objects(iri, G.GL.hasLiteratureReference)); links = sorted(extshort(x) for x in g.objects(iri, SKOS.closeMatch))
    level = G.short(g.value(iri, G.GL.hasCertaintyLevel)); desc = str(g.value(iri, G.GL.hasCertaintyDescription)); spatial = G.short(g.value(iri, G.GL.hasSpatialType))
    lic = str(g.value(iri, DCT.license)); creators = sorted(str(x).rsplit('/', 1)[1] for x in g.objects(iri, DCT.creator))
    gt = [sh(t) for t in g.objects(gi, RDF.type)]; assert 'crmgeo:SP6_Declarative_Place' in gt and lits and links and creators and lic.endswith('/by/4.0/'), (gt, lic)
    L = lambda n: n * 30.7 + 26
    rows = [('rdf:type', 'box', types, CLS, '#fff'), ('geo:hasGeometry', 'geom', None, None, None), ('geolod:hasCertaintyLevel', 'box', [level], TERM, '#fff'),
            ('geolod:hasCertaintyDescription', 'box', G.wrap(desc, bw - 40), '#fff', INK), ('geolod:hasSpatialType', 'box', [spatial], TERM, '#fff'),
            ('geolod:hasLiteratureReference', 'box', ['; '.join(lits)], '#fff', INK), ('skos:closeMatch', 'ext', [' · '.join(links)], '#fff', INK),
            ('dct:license', 'ext', ['CC BY 4.0'], '#fff', INK), ('dct:creator', 'ext', ['orcid:' + c for c in creators], '#fff', INK)]
    hs = [184 if r[1] == 'geom' else max(64, L(len(r[2]))) for r in rows]
    gap = 16; ys = []; y = top
    for h_ in hs: ys.append(y); y += h_ + gap
    cs = [a + (32 if r[1] == 'geom' else h_ / 2) for a, h_, r in zip(ys, hs, rows)]; mid = (cs[0] + cs[-1]) / 2
    nw = bus - 40 - x_node; nb = (x_node, mid - 55, nw, 110)
    f.box(*nb, INST, name_lines)
    f.o.append(f'<line x1="{x_node + nw}" y1="{mid:.1f}" x2="{bus}" y2="{mid:.1f}" stroke="#000" stroke-width="2.5"/><line x1="{bus}" y1="{cs[0]:.1f}" x2="{bus}" y2="{cs[-1]:.1f}" stroke="#000" stroke-width="2.5"/>')
    for (lab, kind, val, fill, tc), a, h_, c in zip(rows, ys, hs, cs):
        f.arrow(bus, c, bx0, c); f.chip((bus + bx0) / 2, c, lab)
        if kind in ('box', 'ext'): f.box(bx0, a, bw, h_, fill, val, tc=tc, dash=(kind == 'ext'))
        else:
            f.box(bx0, a, bw, 64, INST, [sh(gi), 'a crmgeo:SP6_Declarative_Place']); f.arrow(bx0 + bw / 2, a + 64, bx0 + bw / 2, a + 120); f.chip(bx0 + bw / 2, a + 92, 'geo:asWKT')
            f.box(bx0, a + 120, bw, 64, '#1f1f1d', [re.search(r'POINT\s*\([^)]*\)', site['wkt']).group(0)], tc='#fff')
    return ys[-1] + hs[-1], nb

def _ci_common():
    g, S = G.load_ci(); by = {s['id']: s for s in S}
    for s_ in S: s_['arch'] = (s_['iri'], RDF.type, U(G.GL, 'CIArchaeologicalSite')) in g
    A = sorted((s_ for s_ in S if s_['arch']), key=lambda s_: km((14.14, 40.83), (s_['lon'], s_['lat'])))
    assert A[0]['label'].startswith('Castelcivita') and len(A) == 12
    return g, S, by, A

def ci_campania():
    g, S, by, A = _ci_common(); SRC = (14.14, 40.83); cc = A[0]
    f = Fig('ci_campania', 2000)
    def title(x, y, letter, text): badge(f, x, y, letter, 40); f.text(x + 56, y + 30, text, 28, 500, INK, 'start')
    mxA, myA, mwA = 150, 90, 1400; lonA, latA = (13.60, 15.40), (40.33, 41.15)
    title(20, 16, 'A', 'Source region and nearest archaeological site')
    X, Y, mh, ky = mapview(f, mxA, myA, mwA, *lonA, *latA, 'mapA', SEA); D = J('osm_campania.json')
    for ring in D['land']: f.o.append(f'<path d="{P(X, Y, ring)}Z" fill="{LAND}" stroke="{COAST}" stroke-width="1.6"/>')
    for l in D['rivers']: f.o.append(f'<path d="{P(X, Y, l)}" fill="none" stroke="{RIVER}" stroke-width="1.8" stroke-linejoin="round"/>')
    graticule(f, X, Y, mxA, myA, mwA, mh, *lonA, *latA, 0.5, 0.5)
    sx, sy = X(SRC[0]), Y(SRC[1]); pk = ky / 110.57
    for r_km in (25, 50, 75, 100):
        f.o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r_km * pk:.1f}" fill="none" stroke="#8a877d" stroke-width="2" stroke-dasharray="9 7"/>')
        for ang in (200, 165, 130, 235, 100):                      # first angle at which the label lies inside the map
            lx, ly = sx + r_km * pk * math.sin(math.radians(ang)), sy - r_km * pk * math.cos(math.radians(ang))
            if mxA + 50 < lx < mxA + mwA - 50 and myA + 30 < ly < myA + mh - 30: halo(f, lx, ly + 8, f'{r_km} km', 'middle', '#3f3e3a', w=700, bg='#fff'); break
        else: raise SystemExit(f'ring label {r_km} has no place')
    vol = [v for v in D['volcanoes'] if v['n'] not in ('Campi Flegrei',) and lonA[0] < v['x'] < lonA[1] and latA[0] < v['y'] < latA[1]]
    for v in vol: tri(f, X(v['x']), Y(v['y']), 10)
    for c in D['places']:
        if c['t'] == 'city' and lonA[0] < c['x'] < lonA[1] and latA[0] < c['y'] < latA[1]:
            f.o.append(f'<rect x="{X(c["x"]) - 5:.1f}" y="{Y(c["y"]) - 5:.1f}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>'); plabel(f, X(c['x']), Y(c['y']), c['n'], mxA + mwA)
    cam = [s_ for s_ in S if lonA[0] < s_['lon'] < lonA[1] and latA[0] < s_['lat'] < latA[1] and not s_['arch']]
    for s_ in cam: dot(f, X(s_['lon']), Y(s_['lat']), 7)
    star(f, sx, sy, 26)
    cx_, cy_ = X(cc['lon']), Y(cc['lat']); dot(f, cx_, cy_, 11, CLS)
    d_km = km(SRC, (cc['lon'], cc['lat'])); assert 90 < d_km < 105
    callout(f, sx, sy, mxA + 230, sy - 150, 'Phlegraean Fields, source', True)
    bx_, by_ = mxA + 330, myA + mh - 110; far = min(cam, key=lambda s_: math.hypot(X(s_['lon']) - bx_, Y(s_['lat']) - by_))     # findspot nearest to the callout
    callout(f, X(far['lon']), Y(far['lat']), bx_, by_, f'{len(cam)} tephra findspots (white)', False)
    callout(f, cx_, cy_, cx_ - 330, cy_ - 120, f'Castelcivita Cave, {d_km:.0f} km', True)
    v = [v for v in D['volcanoes'] if v['n'] == 'Vesuvio'][0]; halo(f, X(v['x']) + 16, Y(v['y']) + 8, 'Vesuvio', 'start', INK)
    endmap(f, mxA, myA, mwA, mh); ticks(f, X, Y, mxA, myA, mwA, mh, *lonA, *latA, 0.5, 0.5)
    credit(f, mxA + mwA - 6, myA + mh - 10, 'Map data: OpenStreetMap contributors', 'end')
    y2 = myA + mh + 80
    title(20, y2, 'B', 'Castelcivita Cave in the graph')
    bot, nb = site_graph(f, g, cc, 20, y2 + 100, 285, 700, 560, [G.short(cc['iri']), 'Castelcivita Cave'])
    elbow(f, [(cx_, cy_ + 12), (cx_, y2 + 66), (nb[0] + nb[2] / 2, y2 + 66), (nb[0] + nb[2] / 2, nb[1])])
    # ---- C: the class chain behind the type
    yc = bot + 56; title(20, yc, 'C', 'Class chain of the type: the site reaches the CIDOC CRM family twice')
    ch = Graph(); ch.parse(os.path.join(HERE, 'data/ci_class_chain.ttl'), format='turtle')
    GLn = lambda n: U(G.GL, n); CRMA = URIRef('http://www.cidoc-crm.org/extensions/crmarchaeo/A2_Stratigraphic_Volume_Unit'); E27 = URIRef('http://www.cidoc-crm.org/cidoc-crm/E27_Site')
    assert (GLn('CIArchaeologicalSite'), RDFS.subClassOf, GLn('CIFindspot')) in ch and (GLn('CIArchaeologicalSite'), RDFS.subClassOf, CRMA) in ch and (GLn('CIFindspot'), RDFS.subClassOf, E27) in ch
    yb = yc + 90; bw_, bh_ = 380, 64; xs = [20, 640, 1300]
    f.box(xs[0], yb, bw_, bh_, CLS, ['geolod:CIArchaeologicalSite'], tc='#fff'); f.box(xs[1], yb, bw_, bh_, CLS, ['geolod:CIFindspot'], tc='#fff'); f.box(xs[2], yb, bw_, bh_, CLS, ['crm:E27_Site'], tc='#fff')
    f.arrow(xs[0] + bw_, yb + 32, xs[1], yb + 32); f.chip((xs[0] + bw_ + xs[1]) / 2, yb + 32, 'rdfs:subClassOf'); f.arrow(xs[1] + bw_, yb + 32, xs[2], yb + 32); f.chip((xs[1] + bw_ + xs[2]) / 2, yb + 32, 'rdfs:subClassOf')
    ya = yb + 130; f.box(xs[1], ya, 620, bh_, CLS, ['crmarchaeo:A2_Stratigraphic_Volume_Unit'], tc='#fff')
    elbow(f, [(xs[0] + bw_ / 2, yb + bh_), (xs[0] + bw_ / 2, ya + 32), (xs[1], ya + 32)]); f.chip(xs[0] + bw_ / 2 + 200, ya + 32, 'rdfs:subClassOf')
    f.h = int(ya + bh_ + 40); f.done(); print('ci_campania: findspots', len(cam), 'dist', round(d_km, 1), 'h', f.h)

CORES = {'AU3': dict(r=(68.0, 70.0), green=(68.60, 69.60), dash=(69.50, 69.60)),      # CI interval from Schenk et al. (2024); dashed interval read from their Fig. 3
         'AU4': dict(r=(68.0, 70.0), green=(69.05, 69.70), dash=(69.55, 69.70)),
         'DE3': dict(r=(49.5, 50.5), green=(50.00, 50.40), dash=(50.10, 50.40))}
def cores_panel(f, x0, ytop, ybot, w):
    f.o.append('<defs><pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="10" height="10" fill="#fff"/><line x1="0" y1="0" x2="0" y2="10" stroke="#555" stroke-width="3"/></pattern></defs>')
    colw = w / 3
    for i, (k, c) in enumerate(CORES.items()):
        cx = x0 + i * colw; ax = cx + 70; col_x = ax + 10; cw_ = 70
        r0, r1 = c['r']; Yd = lambda d: ytop + 56 + (d - r0) / (r1 - r0) * (ybot - ytop - 56)
        f.text(col_x + cw_ / 2 + 30, ytop + 34, f'E{i + 1} · {k}', 28, 700, INK)
        f.o.append(f'<rect x="{col_x}" y="{Yd(r0):.1f}" width="{cw_}" height="{Yd(r1) - Yd(r0):.1f}" fill="#d9c2a3" stroke="#000" stroke-width="2"/>')
        for d in frange(r0, r1, 0.1):
            f.o.append(f'<line x1="{ax - 10}" y1="{Yd(d):.1f}" x2="{ax}" y2="{Yd(d):.1f}" stroke="#000" stroke-width="2"/>'); f.text(ax - 16, Yd(d) + 8, f'{d:.1f}', MIN_TYPE, 400, MUT, 'end')
        f.o.append(f'<line x1="{ax}" y1="{Yd(r0):.1f}" x2="{ax}" y2="{Yd(r1):.1f}" stroke="#000" stroke-width="2"/>')
        g0, g1 = c['green']; d0, d1 = c['dash']
        f.o.append(f'<rect x="{col_x + cw_ + 6}" y="{Yd(g0):.1f}" width="26" height="{Yd(g1) - Yd(g0):.1f}" fill="#7fc400"/>')
        f.o.append(f'<rect x="{col_x + cw_ + 38}" y="{Yd(d0):.1f}" width="26" height="{Yd(d1) - Yd(d0):.1f}" fill="url(#hatch)" stroke="#555" stroke-width="1.5"/>')
        f.text(col_x + cw_ / 2 + 30, ybot + 34, 'Depth [m]', MIN_TYPE, 400, MUT)               # same row as the longitude labels of the map beside it

GEO_COL = dict(sed=('#E8DFA0', 'Unconsolidated sediment'), bed=('#B08D57', 'Sedimentary bedrock'), preq=('#A0522D', 'Pre-Quaternary volcanics'), eff=('#D9BFE8', 'Quaternary lava'), pyro=('#8B2FC9', 'Quaternary pyroclastics'))
def maar_dry(f, x, y, r=13): f.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#f3f0e7" fill-opacity="0.9" stroke="#7a4a1c" stroke-width="3" stroke-dasharray="5 4"/>')
def maar_wet(f, x, y, r=13): f.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{SEA}" stroke="#4f7fa3" stroke-width="3"/>')
def spread(items, lo, hi, gapw):
    """x positions of callout boxes: as close to the point as possible, left to right without overlap, inside [lo, hi]."""
    items = sorted(items, key=lambda t: t[0])
    out = []; prev = lo
    for px, w_ in items:
        x = max(px, prev + w_ / 2); out.append(x); prev = x + w_ / 2 + gapw
    over = prev - gapw - hi
    if over > 0:
        nxt = hi
        for i in range(len(items) - 1, -1, -1):
            w_ = items[i][1]; out[i] = min(out[i], nxt - w_ / 2); nxt = out[i] - w_ / 2 - gapw
    return out

def ci_eifel():
    g, S, by, A = _ci_common(); au3, au4, de3 = by[201], by[202], by[203]
    assert [x['label'] for x in (au3, au4, de3)] == ['Auel Maar AU3', 'Auel Maar AU4', 'Dehner Maar DE3']
    f = Fig('ci_eifel', 3000)
    def title(x, y, letter, text): badge(f, x, y, letter, 40); f.text(x + 56, y + 30, text, 28, 500, INK, 'start')
    # ---- A: the whole Eifel on the classified GÜK250
    mxA, myA, mwA = 95, 90, 660; lonA, latA = (6.10, 7.62), (49.80, 50.62)
    title(20, 16, 'A', 'Eifel: geology (BGR GÜK250)')
    X, Y, mhA, kyA = mapview(f, mxA, myA, mwA, *lonA, *latA, 'mapA', '#f3f0e7'); Gall = J('eifel_geology.json')
    for key in ('sed', 'bed', 'preq', 'eff', 'pyro'):
        for poly in Gall[key]: f.o.append(f'<path d="{" ".join(P(X, Y, r) + "Z" for r in poly)}" fill="{GEO_COL[key][0]}" fill-rule="evenodd" stroke="none"/>')
    graticule(f, X, Y, mxA, myA, mwA, mhA, *lonA, *latA, 0.5, 0.5)
    for n_, lo, la in (('Trier', 6.6371, 49.7499), ('Koblenz', 7.5890, 50.3569)):
        f.o.append(f'<rect x="{X(lo) - 5:.1f}" y="{Y(la) - 5:.1f}" width="10" height="10" fill="#000" stroke="#fff" stroke-width="1.5"/>'); plabel(f, X(lo), Y(la), n_, mxA + mwA)
    lonB, latB = (6.35, 7.20), (50.05, 50.42)
    f.o.append(f'<rect x="{X(lonB[0]):.1f}" y="{Y(latB[1]):.1f}" width="{X(lonB[1]) - X(lonB[0]):.1f}" height="{Y(latB[0]) - Y(latB[1]):.1f}" fill="none" stroke="#000" stroke-width="4"/>')
    endmap(f, mxA, myA, mwA, mhA); ticks(f, X, Y, mxA, myA, mwA, mhA, *lonA, *latA, 0.5, 0.5)
    badge(f, X(lonB[1]) - 38, Y(latB[1]) - 54, 'B', 34)
    # ---- B: West Eifel Volcanic Field with the cores
    myB = myA + mhA + 130; title(20, myB - 74, 'B', 'West Eifel Volcanic Field: maars, volcanoes and the cores')
    mxB, mwB = 95, 900
    X, Y, mhB, kyB = mapview(f, mxB, myB, mwB, *lonB, *latB, 'mapB', '#f3f0e7'); Gm = J('wevf_geology.json')
    for key, col in (('eff', GEO_COL['eff'][0]), ('pyro', GEO_COL['pyro'][0])):
        for poly in Gm[key]: f.o.append(f'<path d="{" ".join(P(X, Y, r) + "Z" for r in poly)}" fill="{col}" fill-opacity="{1 if key == "eff" else 0.75}" fill-rule="evenodd" stroke="none"/>')
    E_ = J('osm_eifel.json')
    for l in E_['rivers']: f.o.append(f'<path d="{P(X, Y, l)}" fill="none" stroke="{RIVER}" stroke-width="1.8" stroke-linejoin="round"/>')
    wet = []
    for w_ in E_['water']:
        if re.search(r'Maar$|Windsborn', w_['n']):
            for r_ in w_['r']: f.o.append(f'<path d="{P(X, Y, r_)}Z" fill="{SEA}" stroke="#4f7fa3" stroke-width="2"/>')
            xs_ = [p[0] for r_ in w_['r'] for p in r_]; ys_ = [p[1] for r_ in w_['r'] for p in r_]
            wet.append((w_['n'], sum(xs_) / len(xs_), sum(ys_) / len(ys_)))
    dry = [d for d in E_['dry'] if lonB[0] < d['x'] < lonB[1] and latB[0] < d['y'] < latB[1]]
    for d in dry:
        for r_ in d['r']: f.o.append(f'<path d="{P(X, Y, r_)}Z" fill="#f3f0e7" fill-opacity="0.8" stroke="#7a4a1c" stroke-width="3" stroke-dasharray="5 4"/>')
        if not d['r']: maar_dry(f, X(d['x']), Y(d['y']), 11)
    graticule(f, X, Y, mxB, myB, mwB, mhB, *lonB, *latB, 0.5, 0.1)
    for c in E_['places']:
        if lonB[0] < c['x'] < lonB[1] and latB[0] < c['y'] < latB[1] and c['n'] in ('Daun', 'Gerolstein', 'Ulmen'):
            f.o.append(f'<rect x="{X(c["x"]) - 5:.1f}" y="{Y(c["y"]) - 5:.1f}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>'); plabel(f, X(c['x']), Y(c['y']), c['n'], mxB + mwB)
    for v in E_['volcanoes']:
        if v['t'] != 'volcanic field' and 'Maar' not in v['n'] and lonB[0] < v['x'] < lonB[1] and latB[0] < v['y'] < latB[1]: tri(f, X(v['x']), Y(v['y']), 9)
    # callouts: lakes at the bottom, dry maars at the top
    lab = lambda n: n.replace('Windsborn-Krater-See', 'Windsborn Crater Lake')
    bottom = [(lab(n), X(x_), Y(y_)) for n, x_, y_ in wet if 'Schalkenmehrener' in n or 'Weinfelder' in n or 'Meerfelder' in n or 'Ulmener' in n or 'Gemündener' in n or 'Immerather' in n]
    def rows(items, y_of):
        its = sorted(items, key=lambda t: t[1])
        for r_ in (0, 1):
            sub = its[r_::2]; xs_ = spread([(px, textw(n) + 26) for n, px, py in sub], mxB + 6, mxB + mwB - 6, 10)
            for (n, px, py), bx in zip(sub, xs_): callout(f, px, py, bx, y_of(r_), n)
    rows(bottom, lambda r_: myB + mhB - 36 - 56 * r_)
    topl = [(d['n'], X(d['x']), Y(d['y'])) for d in dry if d['n'] in ('Dürres Maar', 'Hitsche Maar', 'Wollmerather Maar', 'Ellscheider Maar', 'Booser Maar', 'Duppacher Maar')]
    ax_, ay_ = X(au3['lon']), Y(au3['lat']); dx_, dy_ = X(de3['lon']), Y(de3['lat'])
    topl += [('Auel Maar', ax_, ay_), ('Dehner Maar', dx_, dy_)]
    rows(topl, lambda r_: myB + 34 + 56 * r_)
    for px, py, lbl, dxo, dyo in ((ax_, ay_, 'E1', -46, 70), (ax_, ay_, 'E2', 46, 70), (dx_, dy_, 'E3', 0, 70)):
        f.o.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + dxo:.1f}" y2="{py + dyo:.1f}" stroke="#000" stroke-width="2"/>'); mark(f, px + dxo, py + dyo, lbl, '#166534')
    f.o.append(f'<circle cx="{ax_:.1f}" cy="{ay_:.1f}" r="4.5" fill="#000"/><circle cx="{dx_:.1f}" cy="{dy_:.1f}" r="4.5" fill="#000"/>')
    endmap(f, mxB, myB, mwB, mhB); ticks(f, X, Y, mxB, myB, mwB, mhB, *lonB, *latB, 0.5, 0.1)
    credit(f, mxB + mwB - 6, myB + mhB - 6, 'Map data: OpenStreetMap contributors; geology: GÜK250 © BGR, modified', 'end')
    # ---- C: cores, bottom aligned with map B; legend above
    xr = 860; xc = 1030; title(xc - 20, myB - 74, 'C', 'Cores E1–E3: CI tephra')
    cores_panel(f, xc, myB, myB + mhB, 660)
    ly = myA + 10; f.text(xr, ly + 24, 'Geology (BGR GÜK250)', MIN_TYPE, 700, INK, 'start')
    for i, k in enumerate(('pyro', 'eff', 'preq', 'bed', 'sed')):
        yy = ly + 70 + i * 50; f.o.append(f'<rect x="{xr}" y="{yy - 16}" width="44" height="32" fill="{GEO_COL[k][0]}" stroke="#000" stroke-width="1.2"/>'); f.text(xr + 62, yy + 8, GEO_COL[k][1], MIN_TYPE, 400, INK, 'start')
    x2 = xr + 430; f.text(x2, ly + 24, 'Symbols (map B)', MIN_TYPE, 700, INK, 'start')
    items = [('lake', 'maar lake (filled with water)'), ('dry', 'dry maar'), ('tri', 'volcano as mapped in OSM'), ('E', 'Eifel core')]
    for i, (k, t) in enumerate(items):
        yy = ly + 70 + i * 50
        if k == 'lake': maar_wet(f, x2 + 22, yy, 13)
        elif k == 'dry': maar_dry(f, x2 + 22, yy, 13)
        elif k == 'tri': tri(f, x2 + 22, yy, 11)
        else: mark(f, x2 + 22, yy, 'E', '#166534', 19)
        f.text(x2 + 62, yy + 8, t, MIN_TYPE, 400, INK, 'start')
    yy = ly + 70 + 4 * 50; f.o.append(f'<rect x="{x2 + 8}" y="{yy - 16}" width="26" height="32" fill="#7fc400"/>'); f.text(x2 + 62, yy + 8, 'green clinopyroxenes (C)', MIN_TYPE, 400, INK, 'start')
    yy += 50; f.o.append(f'<rect x="{x2 + 8}" y="{yy - 16}" width="26" height="32" fill="url(#hatch)" stroke="#555" stroke-width="1.5"/>'); f.text(x2 + 62, yy + 8, 'distorted grains (C)', MIN_TYPE, 400, INK, 'start')
    # ---- D close-up and E graph
    y3 = myB + mhB + 110; f.o.append(f'<line x1="20" y1="{y3 - 40}" x2="{G.W - 20}" y2="{y3 - 40}" stroke="#d4d4d0" stroke-width="2"/>')
    title(20, y3, 'D', 'Auel Maar, E1 and E2 only 45 m apart')
    mxC, myC, mwC = 20, y3 + 64, 560; lonC, latC = (6.565, 6.625), (50.2545, 50.3105)
    X, Y, mhC, ky = mapview(f, mxC, myC, mwC, *lonC, *latC, 'mapC', '#f3f0e7')
    Au = J('osm_auel.json'); fillc = {'forest': FOREST, 'wood': FOREST, 'scrub': '#e8e6d0', 'residential': '#e4e2dc', 'cemetery': '#e4e2dc', 'farmyard': '#e4e2dc', 'water': SEA, 'reservoir': SEA}
    for k in ['forest', 'wood', 'scrub', 'residential', 'cemetery', 'farmyard', 'water', 'reservoir']:
        for a_ in Au['area']:
            if a_['k'] == k: f.o.append(f'<path d="{P(X, Y, a_["r"])}Z" fill="{fillc[k]}" stroke="none"/>')
    for p_ in Au['paths']:
        if p_['k'] in ('tertiary', 'secondary', 'residential', 'unclassified', 'service'): f.o.append(f'<path d="{P(X, Y, p_["l"])}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/><path d="{P(X, Y, p_["l"])}" fill="none" stroke="{COAST}" stroke-width="1.6" stroke-linecap="round"/>')
        elif p_['k'] in ('track', 'path', 'footway'): f.o.append(f'<path d="{P(X, Y, p_["l"])}" fill="none" stroke="#a9a69a" stroke-width="1.4" stroke-dasharray="6 4"/>')
    px3, py3, px4, py4 = X(au3['lon']), Y(au3['lat']), X(au4['lon']), Y(au4['lat'])
    maar_dry(f, (px3 + px4) / 2 - 2, (py3 + py4) / 2, 22)
    idx_cb = len(f.o); pl = []
    for p_ in Au['places']:
        if lonC[0] < p_['x'] < lonC[1] and latC[0] < p_['y'] < latC[1] and (p_['t'] in ('village', 'hamlet') or (p_['t'] == 'volcano' and 'Aueler' not in p_['n'])):
            pl.append((p_['n'].replace('Vulkan ', ''), X(p_['x']), Y(p_['y']), p_['t'] == 'volcano'))
    for n_, x_, y_, isv in pl:
        if isv: tri(f, x_, y_, 9)
    cxm, cym = mxC + mwC / 2, myC + mhC / 2
    for n_, x_, y_, isv in sorted(pl, key=lambda t: t[2]):
        w_ = textw(n_) + 26; dx_, dy_ = x_ - cxm, y_ - cym; nrm = math.hypot(dx_, dy_) or 1
        bx_ = min(max(x_ + dx_ / nrm * 95, mxC + w_ / 2 + 8), mxC + mwC - w_ / 2 - 8); by_ = min(max(y_ + dy_ / nrm * 70, myC + 28), myC + mhC - 70)
        if not isv: f.o.append(f'<rect x="{x_ - 5:.1f}" y="{y_ - 5:.1f}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>')
        callout(f, x_, y_, bx_, by_, n_)
    for px, py, lbl, dxo, dyo in ((px3, py3, 'E1', 70, -70), (px4, py4, 'E2', 70, 70)):
        f.o.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + dxo:.1f}" y2="{py + dyo:.1f}" stroke="#000" stroke-width="2"/>'); mark(f, px + dxo, py + dyo, lbl, '#166534')
    f.o.append(f'<circle cx="{px3:.1f}" cy="{py3:.1f}" r="4.5" fill="#000"/><circle cx="{px4:.1f}" cy="{py4:.1f}" r="4.5" fill="#000"/>')
    bar = 500 / (111320 * math.cos(math.radians(50.28))) * (mwC / (lonC[1] - lonC[0]))
    f.o.append(f'<line x1="{mxC + 24}" y1="{myC + mhC - 40:.1f}" x2="{mxC + 24 + bar:.1f}" y2="{myC + mhC - 40:.1f}" stroke="#000" stroke-width="5"/>'); halo(f, mxC + 24 + bar + 12, myC + mhC - 31, '500 m', 'start', INK, bg='#f3f0e7')
    endmap(f, mxC, myC, mwC, mhC); credit(f, mxC + mwC - 6, myC + mhC - 10, 'Map data: OpenStreetMap contributors', 'end')
    title(620, y3, 'E', 'Auel Maar AU3 (E1) in the graph')
    bot, nb = site_graph(f, g, au3, 620, y3 + 100, 850, 1260, 420, [G.short(au3['iri']), 'Auel Maar AU3'])
    for oy in (-12, 12): f.o.insert(idx_cb, f'<line x1="{px3 + 6:.1f}" y1="{py3:.1f}" x2="{nb[0]:.1f}" y2="{nb[1] + nb[3] / 2 + oy:.1f}" stroke="#000" stroke-width="2.5" stroke-dasharray="10 8"/>')   # dashed lines from the point on the map to the node, below the callouts
    f.h = int(max(bot, myC + mhC) + 40); f.done(); print('ci_eifel h', f.h, 'wet', [w[0] for w in wet], 'dry', [d['n'] for d in dry])

if __name__ == '__main__':
    want = sys.argv[1:] or ['mis_model']
    if 'mis_model' in want: mis_model()
    if 'ci_campania' in want: ci_campania()
    if 'ci_eifel' in want: ci_eifel()
