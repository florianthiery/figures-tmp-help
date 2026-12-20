"""Map of the Dingle hub: barony of Corkaguiny, Ogham stones and the four proxy sites.
Data: geolod/dingle (OSM relation 5304974, ODbL; Wikidata coordinates of Ogham items; site coordinates of the proxies).
No basemap: the barony polygon is the only outline, so that no tile service is needed."""
import csv, json, math, subprocess, sys, pathlib
from shapely.geometry import shape
D = pathlib.Path('/home/claude/geolod/dingle/data')
OUT = pathlib.Path(__file__).parent / 'out'; OUT.mkdir(exist_ok=True)
INK, MUT, GREY, GREEN, TERM, CLS, AMB = '#111827', '#4b5563', '#e2e8f0', '#166534', '#4c1d95', '#9a3412', '#fbbf24'
W = 1760
LON0, LON1, LAT0, LAT1 = -11.02, -9.34, 51.90, 52.40
K = math.cos(math.radians(52.1))
sx = (W - 40) / ((LON1 - LON0) * K)
H = int((LAT1 - LAT0) * sx) + 40
def P(lat, lon): return 20 + (lon - LON0) * K * sx, 20 + (LAT1 - lat) * sx
def esc(t): return t.replace('&', '&amp;')
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Fira Sans, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="#fff"/>']
# baronies (OSM, ODbL): neighbours light, Corkaguiny highlighted
GJ = json.load(open(pathlib.Path(__file__).parent / 'data' / 'baronies.geojson', encoding='utf8'))
o.append(f'<clipPath id="v"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath><g clip-path="url(#v)">')
labels = []
for ft in GJ['features']:
    nm = ft['properties']['name']; hub = nm == 'Corkaguiny'
    g = ft['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    d = ''
    for poly in polys:
        for ring in poly:
            d += 'M' + 'L'.join(f'{P(la, lo)[0]:.1f},{P(la, lo)[1]:.1f}' for lo, la in ring) + 'Z'
    o.append(f'<path d="{d}" fill="{GREY if hub else "#f8fafc"}" fill-rule="evenodd" stroke="{"#000" if hub else "#6b7280"}" stroke-width="{2.5 if hub else 1.5}" stroke-linejoin="round"/>')
    if not hub:
        sh = shape(g); pt = max(sh.geoms, key=lambda q: q.area).representative_point() if g['type'] == 'MultiPolygon' else sh.representative_point()
        labels.append((nm, pt.y, pt.x))
o.append('</g>')
for nm, la, lo in labels:
    x, y = P(la, lo)
    if 80 < x < W - 80 and 60 < y < H - 90:
        o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="24" font-style="italic" text-anchor="middle" fill="{MUT}" stroke="#fff" stroke-width="5" paint-order="stroke">{esc(nm)}</text>')
# stones
rows = list(csv.DictReader(open(D / 'ogham_in_corkaguiny.csv', encoding='utf8')))
n_in = 0
for r in rows:
    lat, lon = float(r['lat']), float(r['lon'])
    if not (LAT0 < lat < LAT1 and LON0 < lon < LON1): continue
    x, y = P(lat, lon)
    if r['in_corkaguiny'] == '1':
        n_in += 1; o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{GREEN}" stroke="#fff" stroke-width="1.5"/>')
    else:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" stroke="{MUT}" stroke-width="1.5"/>')
# Dingle town
tx, ty = P(52.143, -10.2768)
o.append(f'<rect x="{tx-9:.1f}" y="{ty-9:.1f}" width="18" height="18" fill="#000"/>')
o.append(f'<text x="{tx-14:.1f}" y="{ty+64:.1f}" font-size="24" text-anchor="end" fill="{INK}" stroke="#fff" stroke-width="6" paint-order="stroke">Dingle town</text>')
# proxies: (name, lat, lon, km, label dx, dy, anchor)
prox = [('Kilmore, KLM 1 (pollen)', 52.2048, -10.1658, '10.2 km', -30, -58, 'end'),
        ('BALLIN, Ballinloghig (pollen)', 52.2000, -10.308333, '7.1 km', -40, 40, 'end'),
        ('Crag Cave, CC3 (stalagmite)', 52.247, -9.445, '57.4 km', -30, -34, 'end'),
        ('Ballygisheen Bog (tephra)', 51.9667, -9.9, '32.4 km', 30, 8, 'start')]
for name, lat, lon, km, dx, dy, an in prox:
    x, y = P(lat, lon)
    o.append(f'<path d="M{x:.1f},{y:.1f} L{x+dx*0.6:.1f},{y+dy*0.6:.1f}" stroke="#000" stroke-width="2"/>')
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{TERM}" stroke="#fff" stroke-width="3"/><circle cx="{x:.1f}" cy="{y:.1f}" r="14.5" fill="none" stroke="#000" stroke-width="1.5"/>')
    t = f'{name} · {km}'
    w = len(t) * 12.6 + 28
    bx = x + dx if an == 'start' else x + dx - w
    by = y + dy - 21
    o.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{w:.1f}" height="42" rx="21" fill="#fff" stroke="#000" stroke-width="1.5"/>')
    o.append(f'<text x="{bx+14:.1f}" y="{by+29:.1f}" font-size="24" fill="{INK}">{esc(t)}</text>')
# barony label chip
bx, by = P(52.13, -10.52)
bx, by = P(52.345, -10.62)
o.append(f'<text x="{bx:.1f}" y="{by:.1f}" font-size="26" font-weight="500" fill="{INK}">Corkaguiny</text>')
# scale bar 10 km
km10 = 10 / 111.32 * sx
sxp, syp = 60, H - 112
o.append(f'<path d="M{sxp:.1f},{syp:.1f}h{km10:.1f}M{sxp:.1f},{syp-9:.1f}v18M{sxp+km10:.1f},{syp-9:.1f}v18" stroke="#000" stroke-width="3"/>')
o.append(f'<text x="{sxp+km10/2:.1f}" y="{syp-16:.1f}" font-size="24" text-anchor="middle" fill="{INK}">10 km</text>')
o.append(f'<text x="{W-60:.1f}" y="52" font-size="24" text-anchor="end" fill="{INK}">N ↑</text>')
# legend
lx, ly = 40, H - 40
o.append(f'<rect x="20" y="{H-70}" width="{W-40}" height="60" fill="#fff"/>')
items = [('circle', GREEN, 'Ogham stone inside the hub (E22)'), ('ring', '#fff', 'Ogham stone outside'), ('rect', GREY, 'Corkaguiny barony (E53)'), ('rect2', '#f8fafc', 'other baronies'), ('proxy', TERM, 'proxy site')]
for kind, fill, lab in items:
    if kind == 'circle': o.append(f'<circle cx="{lx+8}" cy="{ly-8}" r="7" fill="{fill}"/>')
    elif kind == 'ring': o.append(f'<circle cx="{lx+8}" cy="{ly-8}" r="6.5" fill="#fff" stroke="{MUT}" stroke-width="1.5"/>')
    elif kind in ('rect', 'rect2'): o.append(f'<rect x="{lx}" y="{ly-20}" width="32" height="24" rx="4" fill="{fill}" stroke="#000" stroke-width="1.5"/>')
    else: o.append(f'<circle cx="{lx+10}" cy="{ly-8}" r="11" fill="{fill}" stroke="#000" stroke-width="1.5"/>')
    o.append(f'<text x="{lx+42}" y="{ly}" font-size="24" fill="{INK}">{esc(lab)}</text>')
    lx += 42 + len(lab) * 12.2 + 34
o.append('</svg>')
(OUT / 'fig_dingle_map.svg').write_text('\n'.join(o), encoding='utf8')
subprocess.run(['rsvg-convert', '-w', str(W), '-o', str(OUT / 'fig_dingle_map.png'), str(OUT / 'fig_dingle_map.svg')], check=True)
print('wrote fig_dingle_map', W, H, 'stones in hub drawn:', n_in)
