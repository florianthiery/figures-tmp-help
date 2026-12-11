"""Cuts the Quaternary volcanic units (classes Pyroclastic and Effusive) of the West Eifel Volcanic Field out of the classified GÜK250 layer of
fionaschenk/petrography-classification (output/guek250_petrography_classified.gpkg) into data/wevf_geology.json (WGS84, simplified).
Data source: GÜK250, © BGR, Hannover, 2026, modified (GeoNutzV). Run (Windows cmd, one line):
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install geopandas && python prep_geology.py C:\\git\\petrography-classification\\output\\guek250_petrography_classified.gpkg"""
import json, os, sys
import geopandas as gpd
from shapely.geometry import box
HERE = os.path.dirname(os.path.abspath(__file__))
g = gpd.read_file(sys.argv[1]).to_crs(4326)
frame = box(6.30, 50.00, 7.25, 50.45); out = {}
for cls, key in (('Pyroclastic', 'pyro'), ('Effusive', 'eff')):
    geom = g[g.map_class == cls].geometry.union_all().intersection(frame).simplify(0.0004)
    polys = []
    for p in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
        if p.geom_type == 'Polygon' and not p.is_empty: polys.append([[[round(x, 4), round(y, 4)] for x, y in r.coords] for r in [p.exterior, *p.interiors]])
    out[key] = polys
json.dump(out, open(os.path.join(HERE, 'data/wevf_geology.json'), 'w'), separators=(',', ':'))
print({k: len(v) for k, v in out.items()}, os.path.getsize(os.path.join(HERE, 'data/wevf_geology.json')) // 1024, 'KB')
# whole Eifel, all classes, strongly simplified (overview map)
frame = box(6.10, 49.70, 7.62, 50.70); allc = {}
for cls, key in (('Unconsolidated sediment', 'sed'), ('Sedimentary bedrock', 'bed'), ('Pre-Quaternary volcanics', 'preq'), ('Effusive', 'eff'), ('Pyroclastic', 'pyro')):
    geom = g[g.map_class == cls].geometry.union_all().intersection(frame).simplify(0.004); polys = []
    for p in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
        if p.geom_type == 'Polygon' and not p.is_empty and p.area > 2e-5: polys.append([[[round(x, 3), round(y, 3)] for x, y in r.coords] for r in [p.exterior, *p.interiors]])
    allc[key] = polys
json.dump(allc, open(os.path.join(HERE, 'data/eifel_geology.json'), 'w'), separators=(',', ':'))
print({k: len(v) for k, v in allc.items()}, os.path.getsize(os.path.join(HERE, 'data/eifel_geology.json')) // 1024, 'KB')
