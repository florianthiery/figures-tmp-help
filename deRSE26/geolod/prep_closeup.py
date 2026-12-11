"""Slims one Overpass Turbo GeoJSON export (query 6 in data/overpass_queries.md) for panel C of ci_eifel to data/osm_closeup.json.
Map data: OpenStreetMap contributors (ODbL).
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && python prep_closeup.py --osm closeup.geojson"""
import argparse, json, os
from shapely.geometry import shape
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--osm', required=True); a = ap.parse_args()
paths, area, places = [], [], []
for f in json.load(open(a.osm, encoding='utf8'))['features']:
    p, g = f['properties'], f['geometry']
    if p.get('building'): continue
    if g['type'] == 'Point':
        if p.get('name') and (p.get('place') or p.get('natural') in ('volcano', 'peak')): places.append(dict(n=p['name'], x=g['coordinates'][0], y=g['coordinates'][1], t=p.get('place') or p.get('natural'), ele=p.get('ele')))
    elif g['type'] == 'LineString' and (p.get('highway') or p.get('waterway')):
        k = p.get('highway') or 'w:' + p['waterway']
        paths.append(dict(k=k, l=[[round(x, 5), round(y, 5)] for x, y in shape(g).simplify(0.00004).coords]))
    elif g['type'] in ('Polygon', 'MultiPolygon') and (p.get('landuse') or p.get('natural')):
        kind = p.get('natural') or p.get('landuse')
        for poly in (shape(g).geoms if g['type'] == 'MultiPolygon' else [shape(g)]):
            if poly.area > 3e-9: area.append(dict(k=kind, r=[[round(x, 5), round(y, 5)] for x, y in poly.simplify(0.00004).exterior.coords]))
json.dump(dict(paths=paths, area=area, places=places), open(os.path.join(HERE, 'data', 'osm_closeup.json'), 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
print(len(paths), 'lines', len(area), 'areas', len(places), 'places')
