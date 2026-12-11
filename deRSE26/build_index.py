"""Builds docs/index.html (start page of the GitHub Pages site) with one card per deRSE26 gallery: geographs and geolod.
Called by geographs/build_gallery.py and geolod/build_gallery.py, or on its own:
  cd /d C:\\git\\figures-tmp-help\\deRSE26 && pip install pyyaml && python build_index.py"""
import html, os, yaml
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.abspath(os.path.join(HERE, '..', 'docs'))
E = html.escape
CARDS = [
    ('geographs', 'derse26_geographs', 'out/fig4_ci_findspots.png', 'Fig. 4, Campanian Ignimbrite findspots',
     'From Relations to Graphs: (Geo-)Spatial data in the Cultural Heritage Domain'),
    ('geolod', 'derse26_geolod', 'out/paper-workflow.png', 'geo-lod in one picture',
     'Two Sides of the FAIR4RS Coin: Reproducible Computation and Semantic Interoperability'),
]
def count(sub):
    p = os.path.join(HERE, sub, 'figures.yaml')
    if not os.path.exists(p): return 0, 0
    F = yaml.safe_load(open(p, encoding='utf8'))
    items = F.get('figures', []) + F.get('additions', [])
    return sum(1 for g in items if g.get('new') or g.get('status') == 'done'), len(items)
def main():
    cards = ''
    for sub, site, img, alt, title in CARDS:
        if not os.path.exists(os.path.join(DOCS, site, 'index.html')): continue
        n_new, n_all = count(sub)
        cards += (f'<a class="card" href="{site}/"><img src="{site}/{img}" alt="{E(alt)}"><div class="body"><h2>{E(title)}</h2>'
                  f'<div class="meta">deRSE26 / ECEASST, revision of November/December 2026. {n_new} of {n_all} figures redrawn or new, each next to the submitted version, with caption and notes.</div>'
                  f'<span class="go">Open the gallery &rarr;</span></div></a>\n')
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Figures: help pages</title>
<style>
@font-face{{font-family:"Fira Sans";src:url("derse26_geographs/fonts/FiraSans-400.ttf");font-weight:400}}@font-face{{font-family:"Fira Sans";src:url("derse26_geographs/fonts/FiraSans-500.ttf");font-weight:500}}
:root{{--ink:#1f1f1d;--mut:#55544f;--bg:#f6f4ee;--card:#fff;--line:#d4d4d0;--acc:#9a3412}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.5 "Fira Sans",system-ui,sans-serif}}
main{{max-width:900px;margin:0 auto;padding:48px 24px 60px}}h1{{font-weight:500;font-size:30px;margin:0 0 6px}}p.lead{{color:var(--mut);margin:0 0 28px}}
a.card{{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;color:inherit;text-decoration:none;margin:0 0 24px}}a.card:hover{{border-color:var(--acc)}}
a.card img{{width:100%;display:block;border-bottom:1px solid var(--line)}}.body{{padding:16px 20px 18px}}h2{{font-weight:500;font-size:22px;margin:0 0 4px}}.meta{{color:var(--mut);font-size:15px}}.go{{color:var(--acc);font-weight:500;margin-top:8px;display:inline-block}}
</style></head><body><main>
<h1>Figures: help pages</h1><p class="lead">Working pages for figures that are made and checked in the open.</p>
{cards}</main></body></html>'''
    open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf8').write(page)
if __name__ == '__main__': main()
