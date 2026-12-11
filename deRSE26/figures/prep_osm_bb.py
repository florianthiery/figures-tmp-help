"""Prepares data/osm_bb.json for fig5 (map of the BB-5KBC findspots) from an Overpass Turbo GeoJSON export
(coastline, admin_level=2 borders, rivers, cities/towns; bbox 49.5,10,55,22). Usage: python3 prep_osm_bb.py export.geojson"""
import json, sys, os
from shapely.geometry import shape, box, LineString, Point, MultiLineString
from shapely.ops import linemerge, unary_union, polygonize
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(sys.argv[1], encoding='utf8'))
W, S, E, N = 10, 49.5, 22, 55
big = box(W, S, E, N)                              # the export only holds ways that touch the bbox, so the coast is clipped exactly on the frame
show = big
coast, rivers, b2, places = [], [], [], []
for f in d['features']:
    p, g = f['properties'], f['geometry']
    if p.get('natural') == 'coastline': coast.append(shape(g).boundary if g['type'] == 'Polygon' else shape(g))
    elif p.get('waterway') == 'river': rivers.append(shape(g))
    elif p.get('place') in ('city', 'town') and p.get('name'): places.append((p['name'], g['coordinates'][0], g['coordinates'][1]))
    elif p.get('admin_level') == '2' and g['type'] != 'Point': b2.append(shape(g).boundary if g['type'] == 'Polygon' else shape(g))
cl = unary_union([c.intersection(big) for c in coast])
faces = list(polygonize(unary_union([cl, big.boundary])))
land_pts = [Point(13.40, 52.52), Point(11.0, 52.0), Point(16.9, 52.4)]
land = []
for fc in faces:
    touches = fc.boundary.intersects(big.boundary.buffer(1e-9))
    if (not touches) or any(fc.contains(p) for p in land_pts): land.append(fc)    # closed coast rings = islands; touching the frame: only the continent
land = unary_union(land).simplify(0.004)
def lines(geoms, clip):
    out = []
    for g in geoms:
        g = g.intersection(clip)
        for l in (g.geoms if hasattr(g, 'geoms') else [g]):
            if l.geom_type == 'LineString' and len(l.coords) > 1: out.append([[round(x, 4), round(y, 4)] for x, y in l.simplify(0.004).coords])
    return out
def polys(g):
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.geom_type == 'Polygon': yield [[round(x, 4), round(y, 4)] for x, y in p.exterior.coords]
out = dict(land=list(polys(land.intersection(show))), rivers=lines(rivers, show), borders=lines(b2, show.intersection(land.buffer(0.002))),
           places=[dict(n=n, x=x, y=y) for n, x, y in places if W <= x <= E and S <= y <= N])
json.dump(out, open(os.path.join(HERE, 'data/osm_bb.json'), 'w', encoding='utf8'), separators=(',', ':'))
print({k: len(v) for k, v in out.items()}, os.path.getsize(os.path.join(HERE, 'data/osm_bb.json')) // 1024, 'KB')
