"""Slims the four Overpass Turbo GeoJSON exports for the CI figure (ci_zoom) to data/osm_campania.json, osm_eifel.json and osm_auel.json.
The raw exports (about 20 MB) are not committed; the queries are in data/overpass_queries.md. Map data: OpenStreetMap contributors (ODbL).
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install shapely && python prep_osm.py --campania export.geojson --eifel export1.geojson --volcanoes eifel_volcanoes.geojson --dry maare.geojson --auel auel_wide.geojson"""
import argparse, json, os
from shapely.geometry import shape, box, Point
from shapely.ops import unary_union, polygonize
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
for k in ('campania', 'eifel', 'volcanoes', 'dry', 'auel'): ap.add_argument('--' + k, required=True)
ap.add_argument('--dehner')
a = ap.parse_args()
def load(p): return json.load(open(p, encoding='utf8'))['features']
def rings(g, tol, nd):
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.geom_type == 'Polygon' and not p.is_empty and p.area > 0: yield [[round(x, nd), round(y, nd)] for x, y in p.simplify(tol).exterior.coords]
def lines(g, tol, nd):
    for l in (g.geoms if hasattr(g, 'geoms') else [g]):
        if l.geom_type == 'LineString' and len(l.coords) > 1: yield [[round(x, nd), round(y, nd)] for x, y in l.simplify(tol).coords]
def out(name, d):
    json.dump(d, open(os.path.join(HERE, 'data', name), 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
    print(name, {k: len(v) for k, v in d.items()}, os.path.getsize(os.path.join(HERE, 'data', name)) // 1024, 'KB')
# ---------------------------------------------------------------- Campania: land from the coastline, rivers, towns, volcanoes
W, S, E, N = 13.55, 40.15, 15.55, 41.30
frame = box(W, S, E, N); fs = load(a.campania)
coast = unary_union([shape(f['geometry']).intersection(frame) for f in fs if f['properties'].get('natural') == 'coastline'])
faces = list(polygonize(unary_union([coast, frame.boundary])))
land = unary_union([fc for fc in faces if (not fc.boundary.intersects(frame.boundary.buffer(1e-9))) or fc.contains(Point(14.33, 41.07))])   # islands + the mainland (Caserta)
land = land.intersection(frame)
out('osm_campania.json', dict(land=list(rings(land, 0.0006, 4)),
    rivers=[l for f in fs if f['properties'].get('waterway') == 'river' and f['geometry']['type'] == 'LineString' for l in lines(shape(f['geometry']).intersection(frame), 0.0006, 4)],
    places=[dict(n=f['properties']['name'], x=f['geometry']['coordinates'][0], y=f['geometry']['coordinates'][1], t=f['properties']['place']) for f in fs if f['geometry']['type'] == 'Point' and f['properties'].get('place') in ('city', 'town') and f['properties'].get('name')],
    volcanoes=[dict(n=f['properties'].get('name', ''), x=f['geometry']['coordinates'][0], y=f['geometry']['coordinates'][1]) for f in fs if f['geometry']['type'] == 'Point' and f['properties'].get('natural') == 'volcano']))
# ---------------------------------------------------------------- Eifel: lakes (maars), rivers, towns, volcanoes
W, S, E, N = 6.30, 50.00, 7.25, 50.45
frame = box(W, S, E, N); seen = set(); water, rivers, places, volc = [], [], [], []
for f in load(a.eifel) + load(a.volcanoes):
    p, g = f['properties'], f['geometry']; k = f.get('id')
    if k in seen: continue
    seen.add(k)
    if p.get('natural') == 'water' and g['type'] in ('Polygon', 'MultiPolygon'): water.append(dict(n=p.get('name', ''), r=list(rings(shape(g).intersection(frame), 0.0002, 4))))
    elif p.get('waterway') == 'river' and g['type'] == 'LineString' and p.get('name'): rivers += list(lines(shape(g).intersection(frame), 0.0004, 4))
    elif g['type'] == 'Point' and p.get('place') in ('town', 'city') and p.get('name'): places.append(dict(n=p['name'], x=g['coordinates'][0], y=g['coordinates'][1]))
    elif g['type'] == 'Point' and (p.get('natural') == 'volcano' or 'volcano:type' in p):
        volc.append(dict(n=p.get('name', ''), x=g['coordinates'][0], y=g['coordinates'][1], t=p.get('volcano:type', '')))
import re
wet = {w['n'] for w in water if w['n']}
dry = []; seen2 = set()
for f in load(a.dry):                                     # dry maars: named polygons (peat or meadow in the crater) that are not a lake, and the two OSM points tagged Trockenmaar
    p, g = f['properties'], f['geometry']; n = p.get('name', '')
    if g['type'] in ('Polygon', 'MultiPolygon') and re.match(r'^[A-ZÄÖÜ]\S+ Maar$', n) and p.get('natural') != 'water' and n not in wet and n not in seen2:
        seen2.add(n); sh_ = shape(g); c = sh_.representative_point(); dry.append(dict(n=n, x=round(c.x, 5), y=round(c.y, 5), r=list(rings(sh_, 0.0002, 4))))
    elif g['type'] == 'Point' and p.get('volcano:type') == 'Trockenmaar': dry.append(dict(n=n.replace('Vulkan ', ''), x=g['coordinates'][0], y=g['coordinates'][1], r=[]))
out('osm_eifel.json', dict(water=[w for w in water if w['r']], rivers=rivers, places=places, volcanoes=volc, dry=dry))
# ---------------------------------------------------------------- close-ups of the maars (land use, roads, water, places)
def closeup(path, name):
    paths, area, places_a = [], [], []
    for f in load(path):
        p, g = f['properties'], f['geometry']
        if g['type'] == 'Point' and p.get('name') and (p.get('place') or p.get('natural') in ('volcano', 'peak')): places_a.append(dict(n=p['name'], x=g['coordinates'][0], y=g['coordinates'][1], t=p.get('place') or p.get('natural')))
        elif g['type'] == 'LineString': paths.append(dict(k=p.get('highway', ''), l=[[round(x, 5), round(y, 5)] for x, y in shape(g).coords]))
        elif g['type'] == 'Polygon' and not p.get('building'):
            kind = 'water' if p.get('natural') == 'water' else p.get('natural') or p.get('landuse') or 'other'
            area.append(dict(k=kind, r=[[round(x, 5), round(y, 5)] for x, y in shape(g).exterior.coords]))
    out(name, dict(paths=paths, area=area, places=places_a))
closeup(a.auel, 'osm_auel.json')
if a.dehner: closeup(a.dehner, 'osm_dehner.json')
