"""Asks OpenStreetMap (Overpass) for Ogham/standing stones around the Dingle hub and for the Crag Cave entrance with its elevation.
Run (Windows cmd, one line):  cd /d C:\\git\\ToTh2027_KnowledgeGraph\\figures && pip install requests && python osm_findspots.py
Output: data/osm_ogham.json (stones with tags, coordinates) and data/osm_crag_cave.json (cave entrance, tag ele if mapped)."""
import json, requests
Q = '''[out:json][timeout:90];
(node["historic"~"standing_stone|archaeological_site"]["inscription"~"[Oo]gham"](51.80,-11.10,52.50,-9.20);
 node["historic"="standing_stone"]["name"~"[Oo]gham"](51.80,-11.10,52.50,-9.20);
 way["historic"~"standing_stone|archaeological_site"]["name"~"[Oo]gham"](51.80,-11.10,52.50,-9.20););
out tags center;'''
Q2 = '''[out:json][timeout:60];(nwr["natural"="cave_entrance"](52.20,-9.52,52.30,-9.38);nwr["name"~"Crag Cave"](52.20,-9.52,52.30,-9.38););out tags center;'''
for q, fn in ((Q, 'data/osm_ogham.json'), (Q2, 'data/osm_crag_cave.json')):
    r = requests.post('https://overpass-api.de/api/interpreter', data={'data': q}, headers={'User-Agent': 'ToTh2027-figures/1.0 (florianthiery)', 'Accept': '*/*'}, timeout=120)
    if not r.ok: raise SystemExit(f'{r.status_code}: {r.text[:500]}')
    els = r.json()['elements']; json.dump(els, open(fn, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(fn, len(els), 'elements')
