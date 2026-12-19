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
def credit_chip(f, x, y, t, anchor='start'):
    w_ = textw(t, 19, 400) + 20; x0 = x if anchor == 'start' else x - w_
    f.o.append(f'<rect x="{x0:.1f}" y="{y - 22:.1f}" width="{w_:.1f}" height="30" rx="6" fill="#fff" fill-opacity="0.88"/>')
    f.o.append(f'<text x="{x0 + 10:.1f}" y="{y:.1f}" font-family="Fira Sans" font-size="19" font-style="italic" fill="#4a4a46">{G.esc(t)}</text>')
def plabel(f, x, y, n, right, bg=LAND):
    if x + 14 + tw(n, MIN_TYPE) > right - 8: halo(f, x - 12, y + 8, n, 'end', INK, bg=bg)
    else: halo(f, x + 12, y + 8, n, 'start', INK, bg=bg)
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
    """RDF detail of one findspot: classes, geometry, certainty, spatial type, literature, links, licence and creators. Everything is read from the graph. Values of one box are joined by a middle dot."""
    iri = site['iri']; gi = g.value(iri, G.GEO.hasGeometry); J_ = ' · '
    types = sorted(sh(t) for t in g.objects(iri, RDF.type) if str(t).startswith('http://w3id.org/geo-lod/CI'))
    lits = sorted(str(x) for x in g.objects(iri, G.GL.hasLiteratureReference)); links = sorted(extshort(x) for x in g.objects(iri, SKOS.closeMatch))
    level = G.short(g.value(iri, G.GL.hasCertaintyLevel)); desc = str(g.value(iri, G.GL.hasCertaintyDescription)); spatial = G.short(g.value(iri, G.GL.hasSpatialType))
    lic = str(g.value(iri, DCT.license)); creators = sorted(str(x).rsplit('/', 1)[1] for x in g.objects(iri, DCT.creator))
    gt = [sh(t) for t in g.objects(gi, RDF.type)]; assert 'crmgeo:SP6_Declarative_Place' in gt and lits and links and creators and lic.endswith('/by/4.0/'), (gt, lic)
    rows = [('rdf:type', 'box', [J_.join(types)] if textw(J_.join(types)) < bw - 24 else types, CLS, '#fff'), ('geo:hasGeometry', 'geom', None, None, None), ('geolod:hasCertaintyLevel', 'box', [level], TERM, '#fff'),
            ('geolod:hasCertaintyDescription', 'box', G.wrap(desc, bw - 40) if textw(desc) > bw - 24 else [desc], '#fff', INK), ('geolod:hasSpatialType', 'box', [spatial], TERM, '#fff'),
            ('geolod:hasLiteratureReference', 'box', [J_.join(lits)], '#fff', INK), ('skos:closeMatch', 'ext', [J_.join(links)], '#fff', INK),
            ('dct:license', 'ext', ['CC BY 4.0'], '#fff', INK), ('dct:creator', 'ext', ['orcid:' + c for c in creators] if bw < 640 else [J_.join('orcid:' + c for c in creators)], '#fff', INK)]
    for r in rows:
        if r[2]: assert all(textw(t) < bw - 24 for t in r[2]), (r[2], bw)
    gl = [sh(gi) + J_ + 'a crmgeo:SP6_Declarative_Place']
    if textw(gl[0]) > bw - 24: gl = [sh(gi), 'a crmgeo:SP6_Declarative_Place']
    gh = max(64, len(gl) * 30.7 + 26)
    hs = [gh + 56 + 64 if r[1] == 'geom' else max(64, len(r[2]) * 30.7 + 26) for r in rows]
    gap = 16; ys = []; y = top
    for h_ in hs: ys.append(y); y += h_ + gap
    cs = [a + (gh / 2 if r[1] == 'geom' else h_ / 2) for a, h_, r in zip(ys, hs, rows)]; mid = (cs[0] + cs[-1]) / 2
    nw = bus - 40 - x_node; nb = (x_node, mid - 55, nw, 110)
    f.box(*nb, INST, name_lines)
    f.o.append(f'<line x1="{x_node + nw}" y1="{mid:.1f}" x2="{bus}" y2="{mid:.1f}" stroke="#000" stroke-width="2.5"/><line x1="{bus}" y1="{cs[0]:.1f}" x2="{bus}" y2="{cs[-1]:.1f}" stroke="#000" stroke-width="2.5"/>')
    for (lab, kind, val, fill, tc), a, h_, c in zip(rows, ys, hs, cs):
        f.arrow(bus, c, bx0, c); f.chip((bus + bx0) / 2, c, lab)
        if kind in ('box', 'ext'): f.box(bx0, a, bw, h_, fill, val, tc=tc, dash=(kind == 'ext'))
        else:
            f.box(bx0, a, bw, gh, INST, gl); f.arrow(bx0 + bw / 2, a + gh, bx0 + bw / 2, a + gh + 56); f.chip(bx0 + bw / 2, a + gh + 28, 'geo:asWKT')
            f.box(bx0, a + gh + 56, bw, 64, '#1f1f1d', [re.search(r'POINT\s*\([^)]*\)', site['wkt']).group(0)], tc='#fff')
    return ys[-1] + hs[-1], nb, (bx0, ys[0], bw, hs[0])

def icon(f, k, x, y):
    if k == 'erupt': f.o.append(f'<polygon points="{x:.1f},{y - 15:.1f} {x + 15:.1f},{y + 12:.1f} {x - 15:.1f},{y + 12:.1f}" fill="{TERM}" stroke="#000" stroke-width="2"/>')
    elif k == 'fs': dot(f, x, y, 8)
    elif k == 'arch': dot(f, x, y, 11, CLS)
    elif k == 'vol': tri(f, x, y, 11)
    elif k == 'ring': f.o.append(f'<circle cx="{x:.1f}" cy="{y}" r="16" fill="none" stroke="#8a877d" stroke-width="2" stroke-dasharray="7 5"/>')
    elif k == 'town': f.o.append(f'<rect x="{x - 5:.1f}" y="{y - 5}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>')
    elif k == 'lake': maar_wet(f, x, y, 12)
    elif k == 'dry': maar_dry(f, x, y, 12)
    elif k == 'E': mark(f, x, y, 'E', '#166534', 18)
    elif k == 'green': f.o.append(f'<rect x="{x - 13:.1f}" y="{y - 16}" width="26" height="32" fill="#7fc400"/>')
    elif k == 'smp': f.o.append(f'<polygon points="{x - 12:.1f},{y} {x + 12:.1f},{y - 12} {x + 12:.1f},{y + 12}" fill="#000"/>')
    elif k == 'dash': f.o.append(f'<rect x="{x - 13:.1f}" y="{y - 16}" width="26" height="32" fill="url(#hatch)" stroke="#555" stroke-width="1.5"/>')
    elif k.startswith('lc:'): f.o.append(f'<rect x="{x - 20:.1f}" y="{y - 16}" width="40" height="32" fill="{LC[k[3:]][0]}" stroke="#000" stroke-width="1.2"/>')
    elif k == 'road': f.o.append(f'<line x1="{x - 20:.1f}" y1="{y}" x2="{x + 20:.1f}" y2="{y}" stroke="{COAST}" stroke-width="9" stroke-linecap="round"/><line x1="{x - 20:.1f}" y1="{y}" x2="{x + 20:.1f}" y2="{y}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>')
    elif k == 'relief':
        f.o.append('<defs><linearGradient id="reliefg" x1="0" x2="1"><stop offset="0" stop-color="#f3f0e7"/><stop offset="1" stop-color="#b6a47e"/></linearGradient></defs>')
        f.o.append(f'<rect x="{x - 20:.1f}" y="{y - 16}" width="40" height="32" fill="url(#reliefg)" stroke="#000" stroke-width="1.2"/>')
    elif k == 'stream': f.o.append(f'<line x1="{x - 20:.1f}" y1="{y}" x2="{x + 20:.1f}" y2="{y}" stroke="{RIVER}" stroke-width="3" stroke-linecap="round"/>')
    elif k == 'contour': f.o.append(f'<line x1="{x - 20:.1f}" y1="{y}" x2="{x + 20:.1f}" y2="{y}" stroke="#a0763e" stroke-width="2"/>')
    elif k == 'peak': f.o.append(f'<polygon points="{x:.1f},{y - 12:.1f} {x + 12:.1f},{y + 9:.1f} {x - 12:.1f},{y + 9:.1f}" fill="#7a5230" stroke="#fff" stroke-width="1.5"/>')
    elif k == 'track': f.o.append(f'<line x1="{x - 20:.1f}" y1="{y}" x2="{x + 20:.1f}" y2="{y}" stroke="#8c897d" stroke-width="2" stroke-dasharray="6 4"/>')
    elif k.startswith('g:'): f.o.append(f'<rect x="{x - 20:.1f}" y="{y - 16}" width="40" height="32" fill="{GEO_COL[k[2:]][0]}" stroke="#000" stroke-width="1.2"/>')
def legend_row(f, x0, y0, head, items, maxx, step=50):
    """Flowing legend: bold heading, then icon + text; wraps at maxx. Returns the y below the last row."""
    x = x0; y = y0
    if head: f.text(x, y + 8, head, MIN_TYPE, 700, INK, 'start'); x += textw(head, MIN_TYPE, 700) + 36
    for k, t in items:
        need = 34 + textw(t) + 26
        if x + need > maxx: x = x0 + (0 if not head else 0); y += step
        icon(f, k, x + 20, y); f.text(x + 46, y + 8, t, MIN_TYPE, 400, INK, 'start'); x += need
    return y + step

def legend_box(f, x0, y0, w, rows, step=50):
    """Framed legend (rounded box); rows = [(heading or None, items)]. Returns the y below the box."""
    idx = len(f.o); f.text(x0 + 26, y0 + 40, 'Legend', 28, 700, INK, 'start'); y = y0 + 96
    for head, items in rows: y = legend_row(f, x0 + 26, y, head, items, x0 + w - 24, step)
    bot = y - step + 40
    f.o.insert(idx, f'<rect x="{x0}" y="{y0}" width="{w}" height="{bot - y0:.1f}" rx="18" fill="#fff" stroke="#cfcfca" stroke-width="2"/>')
    return bot

def area_label(f, x, y, t, fill, anchor='middle', halo_c=None, ls=6):
    st = f' stroke="{halo_c}" stroke-width="8" stroke-linejoin="round" paint-order="stroke"' if halo_c else ''
    f.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Fira Sans" font-size="30" font-style="italic" letter-spacing="{ls}" fill="{fill}" text-anchor="{anchor}"{st}>{G.esc(t)}</text>')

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
    title(20, 16, 'A', 'Source region and nearest archaeological site')
    mxA, myA, mwA = 150, 90, 1400; lonA, latA = (13.60, 15.40), (40.33, 41.15)
    X, Y, mh, ky = mapview(f, mxA, myA, mwA, *lonA, *latA, 'mapA', SEA); D = J('osm_campania.json')
    for ring in D['land']: f.o.append(f'<path d="{P(X, Y, ring)}Z" fill="{LAND}" stroke="none"/>')
    DM = J('dem_campania.json'); bb = DM['b']
    f.o.append(f'<image x="{X(bb[0]):.1f}" y="{Y(bb[3]):.1f}" width="{X(bb[2]) - X(bb[0]):.1f}" height="{Y(bb[1]) - Y(bb[3]):.1f}" preserveAspectRatio="none" href="data:image/png;base64,{DM["png"]}"/>')
    for ring in D['land']: f.o.append(f'<path d="{P(X, Y, ring)}Z" fill="none" stroke="{COAST}" stroke-width="1.6"/>')
    for l in D['rivers']: f.o.append(f'<path d="{P(X, Y, l)}" fill="none" stroke="{RIVER}" stroke-width="1.8" stroke-linejoin="round"/>')
    graticule(f, X, Y, mxA, myA, mwA, mh, *lonA, *latA, 0.5, 0.5)
    area_label(f, X(14.17), Y(40.46), 'Tyrrhenian Sea', '#6b8fa8'); area_label(f, X(15.08), Y(41.02), 'Italy', '#5f5a4c', halo_c='#fff')
    sx, sy = X(SRC[0]), Y(SRC[1]); pk = ky / 110.57
    for r_km in (25, 50, 75, 100):
        f.o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r_km * pk:.1f}" fill="none" stroke="#8a877d" stroke-width="2" stroke-dasharray="9 7"/>')
        for ang in (200, 165, 130, 235, 100):
            lx, ly = sx + r_km * pk * math.sin(math.radians(ang)), sy - r_km * pk * math.cos(math.radians(ang))
            if mxA + 50 < lx < mxA + mwA - 50 and myA + 30 < ly < myA + mh - 30: halo(f, lx, ly + 8, f'{r_km} km', 'middle', '#3f3e3a', w=700, bg='#fff'); break
        else: raise SystemExit(f'ring label {r_km} has no place')
    vol = [v for v in D['volcanoes'] if v['n'] not in ('Campi Flegrei',) and lonA[0] < v['x'] < lonA[1] and latA[0] < v['y'] < latA[1]]
    for v in vol: tri(f, X(v['x']), Y(v['y']), 10)
    for c in D['places']:
        if c['t'] == 'city' and lonA[0] < c['x'] < lonA[1] and latA[0] < c['y'] < latA[1]:
            icon(f, 'town', X(c['x']), Y(c['y'])); plabel(f, X(c['x']), Y(c['y']), c['n'], mxA + mwA, bg='#fff')
    cam = [s_ for s_ in S if lonA[0] < s_['lon'] < lonA[1] and latA[0] < s_['lat'] < latA[1] and not s_['arch']]
    for s_ in cam:
        f.o.append(f'<circle cx="{X(s_["lon"]):.1f}" cy="{Y(s_["lat"]):.1f}" r="12" fill="#fff" fill-opacity="0.85"/>'); f.o.append(f'<circle cx="{X(s_["lon"]):.1f}" cy="{Y(s_["lat"]):.1f}" r="7.5" fill="#fff" stroke="#000" stroke-width="2.2"/>')
    icon(f, 'erupt', sx, sy)
    cx_, cy_ = X(cc['lon']), Y(cc['lat']); dot(f, cx_, cy_, 11, CLS)
    d_km = km(SRC, (cc['lon'], cc['lat'])); assert 90 < d_km < 105
    callout(f, cx_, cy_, X(14.75), Y(40.45), f'Castelcivita Cave, {d_km:.0f} km', True)
    v = [v for v in D['volcanoes'] if v['n'] == 'Vesuvio'][0]; halo(f, X(v['x']) + 16, Y(v['y']) + 8, 'Vesuvio', 'start', INK, bg='#fff')
    endmap(f, mxA, myA, mwA, mh); ticks(f, X, Y, mxA, myA, mwA, mh, *lonA, *latA, 0.5, 0.5)
    credit_chip(f, mxA + 10, myA + mh - 14, 'Map data: OpenStreetMap contributors; relief: Copernicus DEM GLO-90 © DLR, Airbus, ESA, modified', 'start')
    yl = legend_box(f, 290, myA + mh + 70, 1000, [(None, [('erupt', 'eruption point (Phlegraean Fields)'), ('fs', 'tephra findspot'), ('arch', 'archaeological site'), ('vol', 'volcano (OSM)'), ('ring', 'distance from the eruption point'), ('relief', 'relief (higher = darker beige)')])])
    y2 = yl + 36
    title(20, y2, 'B', 'Castelcivita Cave in the graph')
    bot, nb, tb = site_graph(f, g, cc, 20, y2 + 100, 285, 700, 880, [G.short(cc['iri']), 'Castelcivita Cave'])
    elbow(f, [(cx_, cy_ + 12), (cx_, y2 + 66), (nb[0] + nb[2] / 2, y2 + 66), (nb[0] + nb[2] / 2, nb[1])])
    # ---- C: the class chain behind the type
    yc = bot + 56; title(20, yc, 'C', 'Class chain of the type: the site reaches the CIDOC CRM family twice')
    ch = Graph(); ch.parse(os.path.join(HERE, 'data/ci_class_chain.ttl'), format='turtle')
    GLn = lambda n: U(G.GL, n); CRMA = URIRef('http://www.cidoc-crm.org/extensions/crmarchaeo/A2_Stratigraphic_Volume_Unit'); E27 = URIRef('http://www.cidoc-crm.org/cidoc-crm/E27_Site')
    assert (GLn('CIArchaeologicalSite'), RDFS.subClassOf, GLn('CIFindspot')) in ch and (GLn('CIArchaeologicalSite'), RDFS.subClassOf, CRMA) in ch and (GLn('CIFindspot'), RDFS.subClassOf, E27) in ch
    yb = yc + 100; bw_, bh_ = 380, 64; xs = [20, 640, 1300]
    f.box(xs[0], yb, bw_, bh_, CLS, ['geolod:CIArchaeologicalSite'], tc='#fff'); f.box(xs[1], yb, bw_, bh_, CLS, ['geolod:CIFindspot'], tc='#fff'); f.box(xs[2], yb, bw_, bh_, CLS, ['crm:E27_Site'], tc='#fff')
    f.arrow(xs[0] + bw_, yb + 32, xs[1], yb + 32); f.chip((xs[0] + bw_ + xs[1]) / 2, yb + 32, 'rdfs:subClassOf'); f.arrow(xs[1] + bw_, yb + 32, xs[2], yb + 32); f.chip((xs[1] + bw_ + xs[2]) / 2, yb + 32, 'rdfs:subClassOf')
    ya = yb + 130; f.box(xs[1], ya, 620, bh_, CLS, ['crmarchaeo:A2_Stratigraphic_Volume_Unit'], tc='#fff')
    elbow(f, [(xs[0] + bw_ / 2, yb + bh_), (xs[0] + bw_ / 2, ya + 32), (xs[1], ya + 32)]); f.chip(xs[0] + bw_ / 2 + 200, ya + 32, 'rdfs:subClassOf')
    # the type box of the node leads to the class chain: the circle is closed
    rx = tb[0] + tb[2]; elbow(f, [(rx, tb[1] + tb[3] / 2), (rx + 90, tb[1] + tb[3] / 2), (rx + 90, yb - 28), (xs[0] + bw_ / 2, yb - 28), (xs[0] + bw_ / 2, yb)])
    f.h = int(ya + bh_ + 40); f.done(); print('ci_campania: findspots', len(cam), 'dist', round(d_km, 1), 'h', f.h)

# ---------------------------------------------------------------- CI findspots: the whole region (style of panel A of ci_campania, no archaeology)
def geodesic(lon, lat, d_km, n=240):
    """points of the circle of radius d_km around (lon, lat) on a sphere (true distance rings, not circles on the flat map)"""
    la, lo, dr = math.radians(lat), math.radians(lon), d_km / 6371.0; out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        la2 = math.asin(math.sin(la) * math.cos(dr) + math.cos(la) * math.sin(dr) * math.cos(b))
        lo2 = lo + math.atan2(math.sin(b) * math.sin(dr) * math.cos(la), math.cos(dr) - math.sin(la) * math.sin(la2))
        out.append((math.degrees(lo2), math.degrees(la2)))
    return out

def ci_region():
    g, S = G.load_ci(); SRC = (14.14, 40.83)
    f = Fig('ci_region', 2000, 2000)
    mx, my, mw = 150, 30, 1700; lon, lat = (3.0, 48.0), (30.5, 56.5)
    X, Y, mh, ky = mapview(f, mx, my, mw, *lon, *lat, 'mapR', SEA)
    for ring in G.land():
        for r_ in ring[:1]: f.o.append(f'<path d="{P(X, Y, r_)}Z" fill="{LAND}" stroke="none"/>')
    dem = os.path.join(HERE, 'data', 'dem_region.json')
    if os.path.exists(dem):
        DM = J('dem_region.json'); bb = DM['b']
        f.o.append(f'<image x="{X(bb[0]):.1f}" y="{Y(bb[3]):.1f}" width="{X(bb[2]) - X(bb[0]):.1f}" height="{Y(bb[1]) - Y(bb[3]):.1f}" preserveAspectRatio="none" href="data:image/png;base64,{DM["png"]}"/>')
    else: print('ci_region: data/dem_region.json is missing, map is drawn WITHOUT relief (run prep_dem_region.py)')
    for ring in G.land():
        for r_ in ring[:1]: f.o.append(f'<path d="{P(X, Y, r_)}Z" fill="none" stroke="{COAST}" stroke-width="1.6"/>')
    graticule(f, X, Y, mx, my, mw, mh, *lon, *lat, 5, 5)
    sx, sy = X(SRC[0]), Y(SRC[1]); pts = [(X(s_['lon']), Y(s_['lat'])) for s_ in S]; used = []
    for r_km in (500, 1000, 1500, 2000, 2500):
        f.o.append(f'<path d="{P(X, Y, geodesic(*SRC, r_km))}" fill="none" stroke="#8a877d" stroke-width="2" stroke-dasharray="9 7"/>')
        order = sorted(range(180, 361, 5), key=lambda a: abs(a - 215)) + sorted(range(0, 180, 5), key=lambda a: abs(a - 215))     # south-west first, where the sea is quiet
        for ang in order:
            la_, lo_ = geodesic(*SRC, r_km, 360)[ang]
            lx, ly = X(la_), Y(lo_)
            if mx + 60 < lx < mx + mw - 60 and my + 30 < ly < my + mh - 30 and all(math.hypot(lx - px, ly - py) > 45 for px, py in pts + used):
                halo(f, lx, ly + 8, f'{r_km:,} km', 'middle', '#3f3e3a', w=700, bg='#fff'); used.append((lx, ly)); break
        else: raise SystemExit(f'ring label {r_km} has no place')
    area_label(f, X(17.5), Y(35.0), 'Mediterranean Sea', '#6b8fa8'); area_label(f, X(34.2), Y(43.2), 'Black Sea', '#6b8fa8')
    EIF = [s_ for s_ in S if s_['id'] in (201, 202, 203)]; URL_ = [s_ for s_ in S if s_['label'].startswith('Urluia')][0]      # the three Eifel cores are shown as one star, Urluia is marked on its own
    assert len(EIF) == 3
    for s_ in S:
        if s_ in EIF or s_ is URL_: continue
        x_, y_ = X(s_['lon']), Y(s_['lat'])
        f.o.append(f'<circle cx="{x_:.1f}" cy="{y_:.1f}" r="9.5" fill="#fff" fill-opacity="0.85"/>'); f.o.append(f'<circle cx="{x_:.1f}" cy="{y_:.1f}" r="6" fill="#fff" stroke="#000" stroke-width="1.6"/>')
    f.o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="9.5" fill="#fff" fill-opacity="0.85"/>'); f.o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="6" fill="#ee8a1b" stroke="#000" stroke-width="1.6"/>'); halo(f, sx - 22, sy + 40, 'Campi Flegrei', 'end', INK, bg='#fff')
    ex, ey = X(sum(s_['lon'] for s_ in EIF) / 3), Y(sum(s_['lat'] for s_ in EIF) / 3)
    pts_ = ' '.join(f'{ex + (22 if i % 2 == 0 else 10) * math.sin(math.pi * i / 5):.1f},{ey - (22 if i % 2 == 0 else 10) * math.cos(math.pi * i / 5):.1f}' for i in range(10))
    f.o.append(f'<polygon points="{pts_}" fill="{RED}" stroke="#000" stroke-width="1.5"/>'); halo(f, ex + 30, ey + 8, 'Eifel', 'start', INK, bg='#fff')
    ux, uy = X(URL_['lon']), Y(URL_['lat']); f.o.append(f'<circle cx="{ux:.1f}" cy="{uy:.1f}" r="9.5" fill="#fff" fill-opacity="0.85"/>'); f.o.append(f'<circle cx="{ux:.1f}" cy="{uy:.1f}" r="6" fill="{INK}" stroke="#000" stroke-width="1.6"/>'); f.o.append(f'<line x1="{ux + 10:.1f}" y1="{uy:.1f}" x2="{ux + 56:.1f}" y2="{uy:.1f}" stroke="#000" stroke-width="2"/>'); halo(f, ux + 64, uy + 8, 'Urluia', 'start', INK, bg='#fff')      # label in the Black Sea
    endmap(f, mx, my, mw, mh); ticks(f, X, Y, mx, my, mw, mh, *lon, *lat, 5, 5)
    credit_chip(f, mx + 10, my + mh - 14, 'Base map: Natural Earth; relief: Terrain Tiles (AWS Open Data, SRTM, GMTED2010, ETOPO1), modified', 'start')
    f.h = int(my + mh + 56); f.done(); print('ci_region: findspots', len(S), 'h', f.h)

CORES = {'AU3': dict(r=(68.0, 70.0), green=(68.60, 69.60), smp=69.60),      # CI interval from Schenk et al. (2024), Sect. 3.3
         'AU4': dict(r=(68.0, 70.0), green=(69.05, 69.70)),
         'DE3': dict(r=(49.5, 50.5), green=(50.00, 50.40))}
def cores_panel(f, x0, ytop, ybot, w):
    colw = w / 3
    for i, (k, c) in enumerate(CORES.items()):
        cx = x0 + i * colw; ax = cx + 70; col_x = ax + 10; cw_ = 70
        r0, r1 = c['r']; Yd = lambda d: ytop + 56 + (d - r0) / (r1 - r0) * (ybot - ytop - 56)
        f.text(col_x + cw_ / 2 + 30, ytop + 34, f'E{i + 1} · {k}', 28, 700, INK)
        f.o.append(f'<rect x="{col_x}" y="{Yd(r0):.1f}" width="{cw_}" height="{Yd(r1) - Yd(r0):.1f}" fill="#d9c2a3" stroke="#000" stroke-width="2"/>')
        for d in frange(r0, r1, 0.1):
            f.o.append(f'<line x1="{ax - 10}" y1="{Yd(d):.1f}" x2="{ax}" y2="{Yd(d):.1f}" stroke="#000" stroke-width="2"/>'); f.text(ax - 16, Yd(d) + 8, f'{d:.1f}', MIN_TYPE, 400, MUT, 'end')
        f.o.append(f'<line x1="{ax}" y1="{Yd(r0):.1f}" x2="{ax}" y2="{Yd(r1):.1f}" stroke="#000" stroke-width="2"/>')
        g0, g1 = c['green']
        f.o.append(f'<rect x="{col_x + cw_ + 6}" y="{Yd(g0):.1f}" width="26" height="{Yd(g1) - Yd(g0):.1f}" fill="#7fc400"/>')
        if 'smp' in c:
            tx = col_x + cw_ + 36; ty = Yd(c['smp']); f.o.append(f'<polygon points="{tx:.1f},{ty:.1f} {tx + 18:.1f},{ty - 11:.1f} {tx + 18:.1f},{ty + 11:.1f}" fill="#000"/>')
        f.text(col_x + cw_ / 2 + 30, ybot + 34, 'Depth [m]', MIN_TYPE, 400, MUT)               # same row as the longitude labels of the map beside it

LC = dict(forest=('#bfd8a8', 'Forest'), meadow=('#e4edc8', 'Meadow, grass'), farmland=('#f0e8c4', 'Farmland'), scrub=('#d4e2b4', 'Scrub'), settle=('#dedbd3', 'Settlement'), water=(SEA, 'Water'))
LC_OF = dict(forest='forest', wood='forest', meadow='meadow', grass='meadow', greenfield='meadow', grassland='meadow', wetland='meadow', farmland='farmland', orchard='farmland', scrub='scrub', heath='scrub', residential='settle', farmyard='settle', cemetery='settle', religious='settle', industrial='settle', commercial='settle', water='water', reservoir='water', basin='water')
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

def closeup(f, g, site_pts, mx, my, mw, lon, lat, data, cid, label, extra=(), dem=None):
    """OSM close-up (land use, roads, water) with callouts for the cores and a few villages; returns (X, Y, height)."""
    X, Y, mh, ky = mapview(f, mx, my, mw, *lon, *lat, cid, '#f3f0e7')
    for lc in ('meadow', 'farmland', 'scrub', 'forest', 'settle', 'water'):
        for a_ in data['area']:
            if LC_OF.get(a_['k']) == lc: f.o.append(f'<path d="{P(X, Y, a_["r"])}Z" fill="{LC[lc][0]}" stroke="none"/>')
    if dem:
        bb = dem['b']; f.o.append(f'<image x="{X(bb[0]):.1f}" y="{Y(bb[3]):.1f}" width="{X(bb[2]) - X(bb[0]):.1f}" height="{Y(bb[1]) - Y(bb[3]):.1f}" preserveAspectRatio="none" href="data:image/png;base64,{dem["png"]}"/>')
    for p_ in data['paths']:
        if p_['k'].startswith('w:'): f.o.append(f'<path d="{P(X, Y, p_["l"])}" fill="none" stroke="{RIVER}" stroke-width="{ {"w:river": 4.5, "w:stream": 2.6}.get(p_["k"], 1.5)}" stroke-linecap="round" stroke-linejoin="round"/>')
    if dem:
        for lev, ls in dem['contours'].items():
            idx = int(lev) % 50 == 0
            for l in ls: f.o.append(f'<path d="{P(X, Y, l)}" fill="none" stroke="#a0763e" stroke-width="{2.2 if idx else 1.1}" stroke-opacity="{0.85 if idx else 0.6}" stroke-linejoin="round"/>')
    RW = {'primary': 11, 'primary_link': 9, 'secondary': 10, 'tertiary': 8, 'unclassified': 7, 'residential': 7, 'living_street': 6, 'service': 5}
    for p_ in data['paths']:
        if p_['k'] in RW:
            w_ = RW[p_['k']]; f.o.append(f'<path d="{P(X, Y, p_["l"])}" fill="none" stroke="{COAST}" stroke-width="{w_ + 3}" stroke-linecap="round" stroke-linejoin="round"/><path d="{P(X, Y, p_["l"])}" fill="none" stroke="#fff" stroke-width="{w_}" stroke-linecap="round" stroke-linejoin="round"/>')
    for p_ in data['paths']:
        if p_['k'] in ('track', 'path', 'footway', 'steps'): f.o.append(f'<path d="{P(X, Y, p_["l"])}" fill="none" stroke="#8c897d" stroke-width="1.8" stroke-dasharray="6 4"/>')
    for p_ in data['places']:
        if p_['t'] in ('village', 'hamlet') and lon[0] < p_['x'] < lon[1] and lat[0] < p_['y'] < lat[1]:
            icon(f, 'town', X(p_['x']), Y(p_['y'])); plabel(f, X(p_['x']), Y(p_['y']), p_['n'], mx + mw)
        elif p_['t'] == 'volcano' and lon[0] < p_['x'] < lon[1] and lat[0] < p_['y'] < lat[1]:
            if 'Maar' not in p_['n']: tri(f, X(p_['x']), Y(p_['y']), 9)
        elif p_['t'] == 'peak' and lon[0] < p_['x'] < lon[1] and lat[0] < p_['y'] < lat[1] and p_.get('ele'):
            icon(f, 'peak', X(p_['x']), Y(p_['y'])); halo(f, X(p_['x']) + 18, Y(p_['y']) + 8, f"{p_['n']} {p_['ele']} m", 'start', '#5b3b1d', bg='#fff')
    bar = 500 / (111320 * math.cos(math.radians(sum(lat) / 2))) * (mw / (lon[1] - lon[0]))
    f.o.append(f'<line x1="{mx + 24}" y1="{my + mh - 40:.1f}" x2="{mx + 24 + bar:.1f}" y2="{my + mh - 40:.1f}" stroke="#000" stroke-width="5"/>'); halo(f, mx + 24 + bar + 12, my + mh - 31, '500 m', 'start', INK, bg='#f3f0e7')
    if label: halo(f, mx + 14, my + 34, label, 'start', INK, w=500, bg='#f3f0e7')
    return X, Y, mh

def ci_eifel():
    g, S, by, A = _ci_common(); au3, au4, de3 = by[201], by[202], by[203]
    assert [x['label'] for x in (au3, au4, de3)] == ['Auel Maar AU3', 'Auel Maar AU4', 'Dehner Maar DE3']
    f = Fig('ci_eifel', 3000)
    def title(x, y, letter, text): badge(f, x, y, letter, 40); f.text(x + 56, y + 30, text, 28, 500, INK, 'start')
    title(20, 16, 'A', 'West Eifel Volcanic Field: geology, maars, volcanoes and the cores'); title(1010, 16, 'B', 'Cores E1–E3: CI tephra')
    mxB, myB, mwB = 95, 96, 900; lonB, latB = (6.20, 7.35), (50.00, 50.50)
    X, Y, mhB, kyB = mapview(f, mxB, myB, mwB, *lonB, *latB, 'mapB', '#f3f0e7'); Gall = J('eifel_geology.json'); Gm = J('wevf_geology.json')
    for key in ('sed', 'bed', 'preq', 'eff', 'pyro'):
        for poly in Gall[key]: f.o.append(f'<path d="{" ".join(P(X, Y, r) + "Z" for r in poly)}" fill="{GEO_COL[key][0]}" fill-rule="evenodd" stroke="none"/>')
    for key in ('eff', 'pyro'):
        for poly in Gm[key]: f.o.append(f'<path d="{" ".join(P(X, Y, r) + "Z" for r in poly)}" fill="{GEO_COL[key][0]}" fill-rule="evenodd" stroke="none"/>')
    DE = J('dem_eifel.json'); bb = DE['b']
    f.o.append(f'<image x="{X(bb[0]):.1f}" y="{Y(bb[3]):.1f}" width="{X(bb[2]) - X(bb[0]):.1f}" height="{Y(bb[1]) - Y(bb[3]):.1f}" preserveAspectRatio="none" opacity="0.6" href="data:image/png;base64,{DE["png"]}"/>')
    E_ = J('osm_eifel.json')
    for l in E_['rivers']: f.o.append(f'<path d="{P(X, Y, l)}" fill="none" stroke="{RIVER}" stroke-width="1.8" stroke-linejoin="round"/>')
    graticule(f, X, Y, mxB, myB, mwB, mhB, *lonB, *latB, 0.5, 0.1)
    for w_ in E_['water']:
        if re.search(r'Maar$|Windsborn', w_['n']):
            xs_ = [p[0] for r_ in w_['r'] for p in r_]; ys_ = [p[1] for r_ in w_['r'] for p in r_]; maar_wet(f, X(sum(xs_) / len(xs_)), Y(sum(ys_) / len(ys_)), 10)
    for d in E_['dry']:
        if lonB[0] < d['x'] < lonB[1] and latB[0] < d['y'] < latB[1]: maar_dry(f, X(d['x']), Y(d['y']), 10)
    for v in E_['volcanoes']:
        if v['t'] != 'volcanic field' and 'Maar' not in v['n'] and lonB[0] < v['x'] < lonB[1] and latB[0] < v['y'] < latB[1]: tri(f, X(v['x']), Y(v['y']), 8)
    ax_, ay_ = X(au3['lon']), Y(au3['lat']); dx_, dy_ = X(de3['lon']), Y(de3['lat'])
    for px, py, lbl, dxo, dyo in ((ax_, ay_, 'E1', 0, -105), (ax_, ay_, 'E2', 62, -70), (dx_, dy_, 'E3', -45, -75)):
        f.o.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + dxo:.1f}" y2="{py + dyo:.1f}" stroke="#000" stroke-width="2"/>'); mark(f, px + dxo, py + dyo, lbl, '#166534')
    f.o.append(f'<circle cx="{ax_:.1f}" cy="{ay_:.1f}" r="4.5" fill="#000"/><circle cx="{dx_:.1f}" cy="{dy_:.1f}" r="4.5" fill="#000"/>')
    for t_, (lo_, la_), fc_, an_ in (('Eifel', (6.98, 50.335), '#3b2a0e', 'middle'), ('Germany', (6.62, 50.465), '#3b2a0e', 'middle'), ('Belgium', (6.215, 50.465), '#3b2a0e', 'start')): area_label(f, X(lo_), Y(la_), t_, fc_, an_, halo_c='#fff')
    area_label(f, X(7.10), Y(50.07), 'Mosel', '#174a6b', 'middle', halo_c='#fff', ls=2)
    TOWNS = {'Hillesheim': (6.93, 50.41), 'Gerolstein': (6.50, 50.105), 'Daun': (6.88, 50.105), 'Prüm': (6.33, 50.12), 'Mayen': (7.13, 50.23)}
    for c in E_['places']:
        if c['n'] in TOWNS: callout(f, X(c['x']), Y(c['y']), X(TOWNS[c['n']][0]), Y(TOWNS[c['n']][1]), c['n'])
    endmap(f, mxB, myB, mwB, mhB); ticks(f, X, Y, mxB, myB, mwB, mhB, *lonB, *latB, 0.5, 0.1)
    credit_chip(f, mxB + 10, myB + mhB - 14, 'Map data: OpenStreetMap contributors; geology: GÜK250 © BGR, Hannover, 2026, modified', 'start')
    credit_chip(f, mxB + 10, myB + mhB - 52, 'Relief shading: Copernicus DEM GLO-90 © DLR, Airbus, ESA, modified', 'start')
    cores_panel(f, 1030, myB, myB + mhB, 660)
    yl = legend_box(f, 20, myB + mhB + 74, 1660, [('Geology', [('g:pyro', 'Quaternary pyroclastics'), ('g:eff', 'Quaternary lava'), ('g:preq', 'Pre-Quaternary volcanics'), ('g:bed', 'Bedrock'), ('g:sed', 'Sediment')]), ('Symbols', [('lake', 'water-filled maar'), ('dry', 'dry maar'), ('vol', 'volcano (OSM)'), ('E', 'Eifel core'), ('relief', 'relief shading (panel A)'), ('green', 'green clinopyroxenes'), ('smp', 'analysed sample (E1)')]), ('Panel C (OSM)', [('lc:forest', 'forest'), ('lc:meadow', 'meadow, grass'), ('lc:farmland', 'farmland'), ('lc:scrub', 'scrub'), ('lc:settle', 'settlement'), ('lc:water', 'water'), ('road', 'road'), ('track', 'track or path'), ('stream', 'stream'), ('contour', 'contour (10 m)'), ('peak', 'peak (height)')])])
    # ---- C: one close-up with both maars, D: AU3 in the graph
    y3 = yl + 40
    title(20, y3, 'C', 'Auel Maar (E1, E2) and Dehner Maar (E3)')
    mxC, mwC, myC = 20, 1660, y3 + 64
    M = J('osm_closeup.json'); M['places'] = [p_ for p_ in M['places'] if p_['n'] != 'Auel']
    X1, Y1, h1 = closeup(f, g, None, mxC, myC, mwC, (6.47, 6.63), (50.272, 50.318), M, 'mapC', '', dem=J('dem_c.json'))
    px3, py3, px4, py4, qx, qy = X1(au3['lon']), Y1(au3['lat']), X1(au4['lon']), Y1(au4['lat']), X1(de3['lon']), Y1(de3['lat'])
    maar_dry(f, (px3 + px4) / 2, (py3 + py4) / 2, 16); maar_dry(f, qx, qy, 16)
    for px, py, lbl, dxo, dyo in ((px3, py3, 'E1', -80, 90), (px4, py4, 'E2', 80, 90), (qx, qy, 'E3', -80, -90)):
        f.o.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + dxo:.1f}" y2="{py + dyo:.1f}" stroke="#000" stroke-width="2"/>'); mark(f, px + dxo, py + dyo, lbl, '#166534')
    f.o.append(f'<circle cx="{px3:.1f}" cy="{py3:.1f}" r="4" fill="#000"/><circle cx="{px4:.1f}" cy="{py4:.1f}" r="4" fill="#000"/><circle cx="{qx:.1f}" cy="{qy:.1f}" r="4" fill="#000"/>')
    halo(f, X1(6.5876) - 14, Y1(50.2828) + 8, 'Auel', 'end', INK); icon(f, 'town', X1(6.5876), Y1(50.2828))
    callout(f, qx, qy, qx - 150, qy + 90, 'Dehner Maar', True); callout(f, (px3 + px4) / 2, (py3 + py4) / 2, (px3 + px4) / 2 + 40, (py3 + py4) / 2 - 130, 'Auel Maar', True)
    endmap(f, mxC, myC, mwC, h1); credit_chip(f, mxC + 200, myC + h1 - 14, 'Map data: OpenStreetMap contributors; elevation: Copernicus DEM GLO-30 © DLR, Airbus, ESA, modified', 'start')
    y4 = myC + h1 + 44
    title(20, y4, 'D', 'Auel Maar AU3 (E1) in the graph')
    bot, nb, tb = site_graph(f, g, au3, 20, y4 + 100, 285, 700, 980, [G.short(au3['iri']), 'Auel Maar AU3'])
    ex_, ey_ = px3 - 80, py3 + 90
    elbow(f, [(ex_, ey_ + 26), (ex_, y4 + 66), (nb[0] + nb[2] / 2, y4 + 66), (nb[0] + nb[2] / 2, nb[1])])
    f.h = int(bot + 40); f.done(); print('ci_eifel h', f.h)

def wd1_core():
    """Drill core WD1 (Walsdorfer Maar, 87 m) from Tables 1 and 7 of Schenk et al. (2026): A lithology and tephra layers, B the sequence of units 85.5 to 87 m as a Harris matrix, C the same units in the CRMarchaeo reading. Edge labels are CIDOC CRM, CRMsci and CRMarchaeo properties."""
    import csv
    f = Fig('wd1_core', 1500, 2680)
    def title(x, y, letter, text): badge(f, x, y, letter, 40); f.text(x + 56, y + 30, text, 28, 500, INK, 'start')
    rows = []
    for r in list(csv.reader(open(os.path.join(HERE, 'data/wd1/Table1.csv'), encoding='utf8')))[1:]:
        a, b = map(float, r[0].split('–')); rows.append((a, b, r[1]))
    cls = {}
    for r in list(csv.reader(open(os.path.join(HERE, 'data/wd1/Table7.csv'), encoding='utf8')))[1:]:
        cls[float(re.findall(r'([0-9.]+)\)', r[0])[0])] = r[1]
    FILL = {'gyttja': '#e7d3b0', 'sapropel': '#b8bcc0', 'silt': '#f6efc4', 'rubble': '#dfc7c0', 'calcite': '#ffffff', 'landslide': '#e6b8a8', 'none': '#eeeeec', 'other': '#d9d2c5'}
    def facies(t):
        t = t.lower()
        if 'tephra' in t: return 'tephra'
        for k, w in (('calcite', 'calcite'), ('landslide', 'landslide'), ('sapropel', 'sapropel'), ('gyttja', 'gyttja'), ('silt', 'silt'), ('rubble', 'rubble')):
            if w in t: return k
        return 'none' if t.startswith('---') else 'other'
    def tcol(a, b, t):
        if re.search('WDT|HBT|GLT|JWT', t): return CLS
        ps = [v for d, v in cls.items() if a < d <= b]
        return '#1f1f1d' if 'P' in ps else ('#8a8a84' if ps else '#5c6f82')
    def column(x, w, y0, sc, d0, d1, tmin):
        Y = lambda d: y0 + (d - d0) * sc
        for a, b, t in rows:
            if b <= d0 or a >= d1 or facies(t) == 'tephra': continue
            a2, b2 = max(a, d0), min(b, d1); f.o.append(f'<rect x="{x}" y="{Y(a2):.1f}" width="{w}" height="{Y(b2) - Y(a2):.1f}" fill="{FILL[facies(t)]}"/>')
        for a, b, t in rows:
            if b <= d0 or a >= d1 or facies(t) != 'tephra': continue
            a2, b2 = max(a, d0), min(b, d1); f.o.append(f'<rect x="{x}" y="{Y(a2):.1f}" width="{w}" height="{max(Y(b2) - Y(a2), tmin):.1f}" fill="{tcol(a, b, t)}"/>')
        f.o.append(f'<rect x="{x}" y="{Y(d0):.1f}" width="{w}" height="{Y(d1) - Y(d0):.1f}" fill="none" stroke="#000" stroke-width="2"/>')
        return Y
    title(20, 16, 'A', 'Core WD1, 87 m')
    PH = 1134; cx0, cw, cy0, csc = 130, 150, 110, PH / 87
    Y = column(cx0, cw, cy0, csc, 0, 87, 4)
    for d in range(0, 88, 10):
        f.o.append(f'<line x1="{cx0 - 10}" y1="{Y(d):.1f}" x2="{cx0}" y2="{Y(d):.1f}" stroke="#000" stroke-width="2"/>'); f.text(cx0 - 16, Y(d) + 8, f'{d} m', MIN_TYPE, 400, INK, 'end')
    f.o.append(f'<line x1="{cx0 - 10}" y1="{Y(87):.1f}" x2="{cx0}" y2="{Y(87):.1f}" stroke="#000" stroke-width="2"/>')
    for name, d in (('JWT', 12.95), ('GLT', 20.20)):
        f.o.append(f'<line x1="{cx0 + cw}" y1="{Y(d):.1f}" x2="{cx0 + cw + 30}" y2="{Y(d):.1f}" stroke="{CLS}" stroke-width="3"/>'); f.text(cx0 + cw + 40, Y(d) + 8, name, MIN_TYPE, 700, CLS, 'start')
    zx, zw, zs = 450, 150, 380; zy = 110 + PH - 1.5 * zs
    f.o.append(f'<path d="M{cx0 + cw},{Y(85.5):.1f} L{zx},{zy} M{cx0 + cw},{Y(87):.1f} L{zx},{zy + 1.5 * zs}" fill="none" stroke="#000" stroke-width="2" stroke-dasharray="8 6"/>')
    Z = column(zx, zw, zy, zs, 85.5, 87, 4)
    for d in (85.5, 86, 86.5, 87):
        f.o.append(f'<line x1="{zx - 10}" y1="{Z(d):.1f}" x2="{zx}" y2="{Z(d):.1f}" stroke="#000" stroke-width="2"/>'); f.text(zx - 16, Z(d) + (-10 if d == 87 else 8), f'{d:g}', MIN_TYPE, 400, INK, 'end')
    f.text(zx + zw + 20, (Z(86.13) + Z(86.43)) / 2 + 8, 'HBT', MIN_TYPE, 700, CLS, 'start'); f.text(zx + zw + 20, Z(86.75) + 8, 'WDT', MIN_TYPE, 700, CLS, 'start')
    # B: Harris matrix of the units 85.5 to 87 m (later above earlier; edge label as in the trench-section figure of the geo-lod docu)
    bx, bw_, bh = 760, 440, 60; bg = (PH - 8 * bh) / 7
    title(700, 16, 'B', 'Harris Matrix, 85.5 to 87 m')
    f.text(700 + 56, 90, 'later at the top, earlier below', MIN_TYPE, 400, MUT, 'start')
    units = [(a, b, t) for a, b, t in rows if b > 85.5 and a < 87]
    by0 = 110; ctr = bx + bw_ / 2
    for k, (a, b, t) in enumerate(units):
        y = by0 + k * (bh + bg); fc = facies(t)
        if fc == 'tephra':
            nm = re.search(r'\((\w+)\)', t).group(1); fill, tc, lab = CLS, '#fff', f'[{nm}] {a:.2f}–{b:.2f} m'
        else:
            fill, tc = FILL[fc], INK; lab = f'{a:.2f}–{b:.2f} m, ' + ('not described' if fc == 'none' else fc)
        if k: f.arrow(ctr, y - bg, ctr, y - 4)
        f.o.append(f'<rect x="{bx}" y="{y}" width="{bw_}" height="{bh}" rx="8" fill="{fill}" stroke="#000" stroke-width="2"/>'); f.text(ctr, y + bh / 2 + 8, lab, MIN_TYPE, 700 if fc == 'tephra' else 500, tc)
        if k: f.chip(ctr, y - bg / 2, 'above')
    yend = by0 + len(units) * bh + (len(units) - 1) * bg
    title(1240, 16, 'C', 'Units and events in the graph')
    nh, gp = 90, 84; lx0, lw, rx0, rw = 1260, 480, 2120, 440
    rc = [110 + nh / 2 + k * (nh + gp) for k in range(7)]
    def nd(x, w, c, fill, lines, tc=INK, h=None): h = h or nh; f.box(x, c - h / 2, w, h, fill, lines, tc=tc)
    cxl = lx0 + lw / 2
    nd(lx0, lw, rc[0], INST, ['wd1:unit_gyttja', 'a strat:LithologicalUnit, 86.00–86.13 m'])
    nd(lx0, lw, rc[1], INST, ['wd1:boundary_86.13', 'a strat:Boundary, at 86.13 m'])
    hT = rc[4] + nh / 2 - (rc[2] - nh / 2); cT = (rc[2] + rc[4]) / 2
    nd(lx0, lw, cT, INST, ['wd1:unit_HBT', 'a strat:TephraLayer, 86.13–86.43 m'], h=hT)
    hW = rc[6] + nh / 2 - (rc[5] - nh / 2); cW = (rc[5] + rc[6]) / 2
    nd(lx0, lw, cW, INST, ['wd1:unit_WDT', 'a strat:TephraLayer, 86.72–86.78 m'], h=hW)
    f.arrow(cxl, rc[1] - nh / 2, cxl, rc[0] + nh / 2); f.chip(cxl, (rc[0] + rc[1]) / 2, 'crmarchaeo:AP12_confines')
    f.arrow(cxl, rc[1] + nh / 2, cxl, rc[2] - nh / 2); f.chip(cxl, (rc[1] + rc[2]) / 2, 'crmarchaeo:AP12_confines')
    gx = (lx0 + lw + rx0) / 2
    tg = [(0, 'crm:P46i_forms_part_of', ['wd1:WD1', 'a strat:Core, 87 m'], '#166534', '#fff', False), (2, 'crm:P2_has_type', ['HBT', 'Hüttenberg Tephra, marker concept'], TERM, '#fff', False),
          (3, 'crmsci:O3_sampled_from', ['samples 36 to 38', 'an:Specimen, leucite detected'], INST, INK, True), (4, 'crmarchaeo:AP7_produced', ['wd1:eruption_HBT', 'a strat:Eruption'], CLS, '#fff', True),
          (5, 'crmarchaeo:AP7_produced', ['wd1:eruption_WDT', 'a strat:Eruption'], CLS, '#fff', True), (6, 'crm:P2_has_type', ['WDT', 'marker concept'], TERM, '#fff', False)]
    for k, lab, lines, fill, tc, rev in tg:
        nd(rx0, rw, rc[k], fill, lines, tc)
        if rev: f.arrow(rx0, rc[k], lx0 + lw, rc[k])
        else: f.arrow(lx0 + lw, rc[k], rx0, rc[k])
        f.chip(gx, rc[k], lab)
    cxr = rx0 + rw / 2
    f.arrow(cxr, rc[4] + nh / 2, cxr, rc[5] - nh / 2); f.chip(cxr, (rc[4] + rc[5]) / 2, 'crmarchaeo:AP13_has_stratigraphic_relation_to')
    yb = rc[6] + nh / 2
    # framed legend
    ly0 = max(yb, Y(87), yend) + 50
    rowsL = [('Core', [(FILL['gyttja'], 'Gyttja'), (FILL['sapropel'], 'Sapropel'), (FILL['silt'], 'Silt–clay lamination'), (FILL['rubble'], 'Rubble'), (FILL['landslide'], 'Landslide'), (FILL['calcite'], 'Calcite'), (FILL['other'], 'Other'), (FILL['none'], 'Not described'),
                      (CLS, 'Marker tephra'), ('#1f1f1d', 'Primary tephra'), ('#8a8a84', 'Reworked tephra'), ('#5c6f82', 'Tephra, not classified')]),
             ('Graph', [('#166534', 'Physical object'), (INST, 'Instance'), (CLS, 'Class'), (TERM, 'Concept'), ('AMB', 'Property or relation')])]
    idx = len(f.o); f.text(52, ly0 + 40, 'Legend', 28, 700, INK, 'start'); y = ly0 + 100
    for head, items in rowsL:
        f.text(52, y + 8, head, MIN_TYPE, 700, INK, 'start'); x = 52 + tw(head, MIN_TYPE, 700) + 30
        for c, t in items:
            need = 52 + tw(t, MIN_TYPE) + 20
            if x + need > 2630: x = 52; y += 50
            if c == 'AMB': f.o.append(f'<rect x="{x}" y="{y - 17}" width="40" height="34" rx="17" fill="#fbbf24" stroke="#000" stroke-width="1.5"/>')
            else: f.o.append(f'<rect x="{x}" y="{y - 17}" width="40" height="34" rx="5" fill="{c}" stroke="#000" stroke-width="1.5"/>')
            f.text(x + 52, y + 8, t, MIN_TYPE, 400, INK, 'start'); x += need
        y += 56
    bot = y - 56 + 40
    f.o.insert(idx, f'<rect x="20" y="{ly0}" width="2640" height="{bot - ly0:.1f}" rx="18" fill="#fff" stroke="#cfcfca" stroke-width="2"/>')
    f.h = int(bot + 20); f.done(); print('wd1_core h', f.h)

if __name__ == '__main__':
    want = sys.argv[1:] or ['mis_model']
    if 'mis_model' in want: mis_model()
    if 'ci_campania' in want: ci_campania()
    if 'ci_eifel' in want: ci_eifel()
    if 'ci_region' in want: ci_region()
    if 'wd1_core' in want: wd1_core()
