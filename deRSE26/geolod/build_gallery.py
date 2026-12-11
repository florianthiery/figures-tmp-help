"""Builds docs/derse26_geolod/index.html (repository root): all figures of the paper, old next to new, with captions and notes.
The page is self-contained (fonts, old and new images are copied next to it), so it opens with a double click and runs on GitHub Pages (folder /docs).
Reads figures.yaml and captions.yaml; images come from gallery/old/ (downsized copies of the submitted figures) and out/ (new figures).
  cd /d C:\\git\\wikibase-static-help\\deRSE26\\geolod && pip install pyyaml && python build_gallery.py"""
import html, os, shutil, sys, yaml
HERE = os.path.dirname(os.path.abspath(__file__))
F = yaml.safe_load(open(os.path.join(HERE, 'figures.yaml'), encoding='utf8'))
C = yaml.safe_load(open(os.path.join(HERE, 'captions.yaml'), encoding='utf8'))
CP = yaml.safe_load(open(os.path.join(HERE, 'captions_proposed.yaml'), encoding='utf8'))   # hand-written captions of the proposals built in this folder
CO = yaml.safe_load(open(os.path.join(HERE, 'captions_old.yaml'), encoding='utf8'))
FONTS = os.path.join(HERE, '..', 'geographs', 'fonts')   # shared with the geographs gallery
E = html.escape
STATUS = {'done': ('revised figure', '#166534'), 'removed': ('dropped, see notes', '#55544f'), 'todo': ('to do', '#9a3412'), 'keep': ('keep as submitted', '#55544f'), 'waiting': ('waiting for data', '#b45309')}
def img(path, alt, cls=''):
    if not os.path.exists(os.path.join(HERE, path)): return f'<div class="empty">{E(alt)}<br><small>{E(path)} missing</small></div>'
    return f'<a href="{path}" class="zoom {cls}"><img loading="lazy" src="{path}" alt="{E(alt)}"></a>'
def chip(s): t, c = STATUS[s]; return f'<span class="chip" style="background:{c}">{t}</span>'
def notes(ns): return '<ul>' + ''.join(f'<li>{E(n)}</li>' for n in ns) + '</ul>' if ns else ''
cards = []
for fg in F['figures']:
    new = fg.get('new'); nc = C.get(new, {}).get('caption', '') if new else ''
    left = f'<figure><figcaption>Submitted</figcaption>{img("gallery/old/" + fg["old"] + ".jpg", fg["title"])}<p class="cap">{E(" ".join(CO[fg["old"]]["caption"].split()))}</p></figure>'
    right = (f'<figure class="new"><figcaption>New</figcaption>{img("out/" + new + ".png", fg["title"])}<p class="cap">{E(" ".join(nc.split()))}</p></figure>' if new else
             '<figure class="new none"><figcaption>New</figcaption><div class="empty">not in the revised paper</div></figure>')
    cards.append(f'<section id="fig{fg["n"]}"><h2><span class="num">Fig. {fg["n"]}</span> {E(fg["title"])} {chip(fg["status"])}</h2><p class="sec">{E(fg["section"])}</p><div class="pair">{left}{right}</div>{notes(fg.get("notes"))}</section>')
for ad in F['additions']:
    nc = C.get(ad['new'], {}).get('caption', '')
    cards.append(f'<section id="{ad["id"]}"><h2><span class="num">New (v2 Fig. {ad["id"].split("-")[1]})</span> {E(ad["title"])} <span class="chip" style="background:#9a3412">new in the revision</span></h2><p class="sec">{E(ad["section"])}</p><div class="pair single"><figure class="new">{img("out/" + ad["new"] + ".png", ad["title"])}<p class="cap">{E(" ".join(nc.split()))}</p></figure></div>{notes(ad.get("notes"))}</section>')
for pr in F.get('proposals', []):
    pcap = CP[pr['new']]['caption']
    cards.append(f'<section id="{pr["id"]}"><h2><span class="num">Proposal</span> {E(pr["title"])} <span class="chip" style="background:#b45309">additional figure, built here</span></h2><p class="sec">{E(pr["section"])}</p><div class="pair single"><figure class="new">{img("out/" + pr["new"] + ".png", pr["title"])}<p class="cap">{E(" ".join(pcap.split()))}</p></figure></div>{notes(pr.get("notes"))}</section>')
for rs in F.get('reserve', []):
    ccap = C.get(rs['old'], {}).get('caption', ''); pcap = CP[rs['new']]['caption']
    cards.append(f'<section id="{rs["id"]}"><h2><span class="num">Appendix</span> {E(rs["title"])} <span class="chip" style="background:#55544f">reserve</span></h2><p class="sec">{E(rs["section"])}</p><div class="pair"><figure><figcaption>Depth table (v2 Fig. 4)</figcaption>{img("out/" + rs["old"] + ".png", rs["title"])}<p class="cap">{E(" ".join(ccap.split()))}</p></figure><figure class="new"><figcaption>Modelling alternative</figcaption>{img("out/" + rs["new"] + ".png", rs["title"])}<p class="cap">{E(" ".join(pcap.split()))}</p></figure></div>{notes(rs.get("notes"))}</section>')
for u in F.get('unused', []):  # none at present
    cards.append(f'<section id="unused"><h2><span class="num">Not used</span> {E(u["title"])}</h2><div class="pair single"><figure>{img("gallery/old/" + os.path.splitext(u["old"])[0] + ".jpg", u["title"])}</figure></div>{notes(u.get("notes"))}</section>')
rows = ''.join(f'<tr><td><a href="#fig{g["n"]}">Fig. {g["n"]}</a></td><td>{E(g["title"])}</td><td>{E(g["section"])}</td><td>{chip(g["status"])}</td></tr>' for g in F['figures'])
rows += ''.join(f'<tr><td><a href="#{p["id"]}">Proposal</a></td><td>{E(p["title"])}</td><td>{E(p["section"])}</td><td><span class="chip" style="background:#b45309">proposal</span></td></tr>' for p in F.get('proposals', []))
rows += ''.join(f'<tr><td><a href="#{r["id"]}">Appendix</a></td><td>{E(r["title"])}</td><td>{E(r["section"])}</td><td><span class="chip" style="background:#55544f">reserve</span></td></tr>' for r in F.get('reserve', []))
rows += ''.join(f'<tr><td><a href="#{a["id"]}">v2 Fig. {a["id"].split("-")[1]}</a></td><td>{E(a["title"])}</td><td>{E(a["section"])}</td><td><span class="chip" style="background:#9a3412">new</span></td></tr>' for a in F['additions'])
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Figures: Two Sides of the FAIR4RS Coin</title>
<style>
@font-face{{font-family:"Fira Sans";src:url("fonts/FiraSans-400.ttf");font-weight:400}}@font-face{{font-family:"Fira Sans";src:url("fonts/FiraSans-500.ttf");font-weight:500}}
:root{{--ink:#1f1f1d;--mut:#55544f;--bg:#f6f4ee;--card:#fff;--line:#d4d4d0;--acc:#9a3412}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.5 "Fira Sans",system-ui,sans-serif}}
header{{padding:28px 32px 8px;max-width:1500px;margin:0 auto}}h1{{font-weight:500;margin:0 0 4px;font-size:28px}}.meta{{color:var(--mut);font-size:15px}}
main{{max-width:1500px;margin:0 auto;padding:0 32px 60px}}table{{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;margin:16px 0 28px}}
td{{padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:middle}}tr:last-child td{{border-bottom:0}}a{{color:var(--acc)}}
section{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin:0 0 26px}}h2{{font-weight:500;font-size:22px;margin:0}}.num{{background:#000;color:#fff;border-radius:6px;padding:2px 10px;font-size:18px;margin-right:6px}}
.sec{{color:var(--mut);margin:2px 0 14px}}.pair{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}.pair.single{{grid-template-columns:1fr}}figure{{margin:0;background:#fbfaf6;border:1px solid var(--line);border-radius:10px;padding:10px}}
figure.new{{border-color:#c2410c;background:#fff}}figcaption{{font-weight:500;color:var(--mut);margin-bottom:6px}}figure img{{width:100%;height:auto;display:block;border-radius:4px}}
.cap{{font-size:14px;color:var(--mut);margin:8px 0 0}}.empty{{border:2px dashed var(--line);border-radius:8px;padding:60px 20px;text-align:center;color:var(--mut)}}
.chip{{color:#fff;border-radius:12px;padding:1px 10px;font-size:14px;margin-left:8px;vertical-align:middle}}ul{{margin:12px 0 0;color:var(--mut)}}
#lb{{position:fixed;inset:0;background:rgba(0,0,0,.88);display:none;align-items:center;justify-content:center;z-index:9;cursor:zoom-out;overflow:auto}}#lb img{{max-width:96vw;max-height:96vh;background:#fff}}
@media(max-width:900px){{.pair{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>Two Sides of the FAIR4RS Coin: figures, submitted and new</h1><div class="meta">deRSE26 / ECEASST, revision of November and December 2026; <i>Fig. n</i> is the number in the submitted PDF, the revised number is given in the notes. Click an image to enlarge, Esc or click to close.</div></header>
<main><table><tr><td><b>No.</b></td><td><b>Figure</b></td><td><b>Section</b></td><td><b>Status</b></td></tr>{rows}</table>
{''.join(cards)}</main>
<div id="lb"><img alt=""></div>
<script>const lb=document.getElementById('lb'),li=lb.querySelector('img');document.querySelectorAll('a.zoom').forEach(a=>a.addEventListener('click',e=>{{e.preventDefault();li.src=a.href;lb.style.display='flex'}}));lb.addEventListener('click',()=>lb.style.display='none');document.addEventListener('keydown',e=>{{if(e.key==='Escape')lb.style.display='none'}});</script>
</body></html>'''
SITE = os.path.abspath(os.path.join(HERE, '..', '..', 'docs', 'derse26_geolod'))
os.makedirs(SITE, exist_ok=True)
shutil.copytree(FONTS, os.path.join(SITE, 'fonts'), dirs_exist_ok=True)
shutil.copytree(os.path.join(HERE, 'gallery', 'old'), os.path.join(SITE, 'gallery', 'old'), dirs_exist_ok=True)
os.makedirs(os.path.join(SITE, 'out'), exist_ok=True)
for fn in os.listdir(os.path.join(HERE, 'out')):
    if fn.endswith('.png'): shutil.copy2(os.path.join(HERE, 'out', fn), os.path.join(SITE, 'out', fn))
open(os.path.join(SITE, 'index.html'), 'w', encoding='utf8').write(page)
open(os.path.join(SITE, '..', '.nojekyll'), 'w').close()
sys.path.insert(0, os.path.join(HERE, '..')); import build_index; build_index.main()   # start page docs/index.html (both galleries)
print('wrote', os.path.join(SITE, 'index.html'), len(page) // 1024, 'KB')
