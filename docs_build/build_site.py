"""Builds the start page of the GitHub Pages site (docs/index.html) and the overview pages for the figure sets that have no
gallery of their own (docs/mosaic2026, docs/caa2026_chublets). It also puts a small navigation bar ("Figures start page")
on top of every gallery page in docs/, so that each page leads back to the start page.

The galleries themselves are built by their own scripts (deRSE26/geographs, deRSE26/geolod, dh2027); those scripts call
this one at the end. Run on its own after any change:

  cd /d C:\\git\\figures-tmp-help\\docs_build && pip install pillow pyyaml && python build_site.py

Deterministic: no dates, sorted iteration, copies are only rewritten when the source is newer.
"""
import html, os, re, shutil, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
DOCS = os.path.join(ROOT, 'docs')
E = html.escape
REPO_URL = 'https://github.com/florianthiery/figures-tmp-help'

# ---------------------------------------------------------------------------------------------------------------- style
CSS = '''@font-face{font-family:"Fira Sans";src:url("fonts/FiraSans-400.ttf");font-weight:400}
@font-face{font-family:"Fira Sans";src:url("fonts/FiraSans-500.ttf");font-weight:500}
@font-face{font-family:"Fira Sans";src:url("fonts/FiraSans-700.ttf");font-weight:700}
:root{--ink:#1f1f1d;--mut:#55544f;--bg:#f6f4ee;--card:#fff;--line:#d4d4d0;--acc:#9a3412}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.5 "Fira Sans",system-ui,sans-serif}
a{color:var(--acc)}
.top{background:var(--card);border-bottom:1px solid var(--line);padding:10px 24px;font-size:15px;color:var(--mut)}
.top a{text-decoration:none;font-weight:500}.top a:hover{text-decoration:underline}.top .sep{margin:0 8px;color:var(--line)}
main{max-width:1100px;margin:0 auto;padding:40px 24px 64px}
h1{font-weight:500;font-size:32px;line-height:1.2;margin:0 0 8px}
p.lead{color:var(--mut);margin:0 0 8px;max-width:760px}
h2.part{font-weight:500;font-size:24px;margin:44px 0 4px;scroll-margin-top:16px}
p.sec{color:var(--mut);margin:0 0 16px;font-size:15px}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:24px}
@media(max-width:760px){.grid{grid-template-columns:1fr}}
a.card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;color:inherit;text-decoration:none}
a.card:hover{border-color:var(--acc)}
a.card .thumb{background:#fff;border-bottom:1px solid var(--line);aspect-ratio:16/9;display:flex;align-items:center;justify-content:center;overflow:hidden}
a.card .thumb img{width:100%;height:100%;object-fit:contain;display:block}
.body{padding:14px 20px 18px;display:flex;flex-direction:column;flex:1}
.body h3{font-weight:500;font-size:20px;line-height:1.3;margin:0 0 4px}
.tag{font-size:13px;font-weight:500;color:var(--acc);letter-spacing:.04em;text-transform:uppercase;margin:0 0 4px}
.meta{color:var(--mut);font-size:15px}
.go{color:var(--acc);font-weight:500;margin-top:auto;padding-top:10px}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 0;padding:0;list-style:none}
.facts li{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:2px 14px;font-size:15px;color:var(--mut)}
.facts b{color:var(--ink);font-weight:500}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 0}
.jump a{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:2px 12px;font-size:15px;text-decoration:none}
.jump a:hover{border-color:var(--acc)}
figure.fc{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
figure.fc a.zoom{display:block;background:#fff;border-bottom:1px solid var(--line)}
figure.fc img{width:100%;height:auto;display:block}
figure.fc figcaption{padding:12px 16px 14px;font-size:15px;color:var(--mut)}
figure.fc .n{color:var(--acc);font-weight:500;margin-right:6px}
figure.fc .t{color:var(--ink);font-weight:500;font-size:17px}
figure.fc .u{display:block;margin-top:2px}
figure.fc .dl{display:block;margin-top:6px;font-size:14px}
figure.fc .dl a{margin-right:10px}
.note{background:#fff7e0;border-left:4px solid #fbbf24;padding:10px 16px;margin:20px 0 0;font-size:15px;color:var(--mut);border-radius:0 8px 8px 0}
footer{margin-top:56px;padding-top:16px;border-top:1px solid var(--line);color:var(--mut);font-size:14px}
code{font-size:14px;background:#efede5;border-radius:4px;padding:0 4px}
#lb{position:fixed;inset:0;background:rgba(0,0,0,.88);display:none;align-items:center;justify-content:center;z-index:9;cursor:zoom-out;overflow:auto}
#lb img{max-width:96vw;max-height:96vh;background:#fff}
'''
LB_JS = ('<div id="lb"><img alt=""></div><script>const lb=document.getElementById("lb"),li=lb.querySelector("img");'
         'document.querySelectorAll("a.zoom").forEach(a=>a.addEventListener("click",e=>{e.preventDefault();li.src=a.href;lb.style.display="flex"}));'
         'lb.addEventListener("click",()=>lb.style.display="none");document.addEventListener("keydown",e=>{if(e.key==="Escape")lb.style.display="none"});</script>')

# ------------------------------------------------------------------------------------------------------------ catalogue
# group, folder in docs/, thumbnail (relative to that folder), title, venue tag, description; counts are added where known
CATALOGUE = [
    ('deRSE26 / ECEASST', 'The two deRSE26 papers (revision of November/December 2026): each figure next to the submitted version, with caption and notes.', [
        dict(slug='derse26_geographs', thumb='out/fig4_ci_findspots.png', alt='Campanian Ignimbrite findspots',
             title='From Relations to Graphs: (Geo-)Spatial data in the Cultural Heritage Domain', tag='Gallery, submitted and new', yaml=('deRSE26', 'geographs')),
        dict(slug='derse26_geolod', thumb='out/paper-workflow.png', alt='geo-lod in one picture',
             title='Two Sides of the FAIR4RS Coin: Reproducible Computation and Semantic Interoperability', tag='Gallery, submitted and new', yaml=('deRSE26', 'geolod')),
        dict(slug='derse26_chublets', thumb='out/chublets-software-architecture.png', alt='chublets.software architecture',
             title='chublets.software: Building a FAIR Software Marketplace for Cultural Heritage', tag='Gallery, v2 and current', yaml=('deRSE26', 'chublets')),
    ]),
    ('CAA 2026', 'Figures for the CAA 2026 proceedings papers and the chublets.software contribution.', [
        dict(slug='caa2026_crosswalks', thumb='img/fig-architecture.png', alt='The three Crossys',
             title='Crosswalking the Dragons', tag='Proceedings paper, 13 figures',
             text='The Crossys (OCMDP, MaCHeCO, JNL) with file names and working captions. Figs. 10 to 13 are not yet in the manuscript.'),
        dict(slug='caa2026_dragons', thumb='img/fig-fdox.png', alt='FDOx',
             title='Federating the Dragons', tag='Proceedings paper',
             text='The figures as used in the manuscript, each with its file name and caption.'),
        dict(slug='caa2026_chublets', thumb='thumbs/fig-four-forms.png', alt='Four forms of one item',
             title='chublets.software', tag='Overview, {n} figures',
             text='Chublets, the Little Minions and the Alligator example item: class tree, properties, Wikibase item, pipeline and timeline.'),
    ]),
    ('DH 2027', 'Poster abstract and short paper for DH 2027 (Galway, 28 June to 3 July 2027).', [
        dict(slug='dh2027', thumb='out/poster_fig1_chain.png', alt='From capture to the federated ecosystem',
             title='BREC, CIDOC CRM, HDT and FDOx; community sources and research outputs', tag='Gallery, 7 figures',
             text='Three figures of the poster abstract and four of the short paper, with captions and notes.'),
    ]),
    ('MOSAIC Winter School 2026', 'Slides for the two parts of the winter school (Kiel, 4 December 2026).', [
        dict(slug='mosaic2026', thumb='thumbs/g06_ciic81_graph.png', alt='CIIC 81 as a graph',
             title='Linked Open Data in practice: figures for Part I and Part II', tag='Overview, {n} figures',
             text='Drawn from the Wikidata items of the Ogham stone CIIC 81 and from geo-lod; 2400 x 900 px, transparent, for white content slides.'),
    ]),
]


def yaml_counts(sub):
    """(new or done, all) from deRSE26/<sub>/figures.yaml; (0, 0) if the file or pyyaml is missing."""
    p = os.path.join(ROOT, 'deRSE26', sub, 'figures.yaml')
    try:
        import yaml
        F = yaml.safe_load(open(p, encoding='utf8'))
    except Exception:
        return 0, 0
    items = F.get('figures', []) + F.get('additions', [])
    return sum(1 for g in items if g.get('new') or g.get('status') == 'done'), len(items)


# -------------------------------------------------------------------------------------------------- figure-set overviews
def humanise(name):
    s = re.sub(r'^g\d+_', '', name)
    s = re.sub(r'^a\d+-', '', s)
    s = s.replace('_', ' ').replace('-', ' ')
    return s[:1].upper() + s[1:]


def short_no(name):
    m = re.match(r'^([ga])(\d+)[_-]', name)
    return f'{m.group(1).upper()}{int(m.group(2))}' if m else ''


def copy_png(src, dst_dir, name, width=None, thumb=None):
    """copies the PNG (and the SVG, if there is one) and makes a thumbnail"""
    os.makedirs(os.path.join(dst_dir, 'img'), exist_ok=True)
    os.makedirs(os.path.join(dst_dir, 'thumbs'), exist_ok=True)
    png = os.path.join(src, name + '.png')
    svg = os.path.join(src, name + '.svg')
    shutil.copyfile(png, os.path.join(dst_dir, 'img', name + '.png'))
    has_svg = os.path.exists(svg)
    if has_svg:
        shutil.copyfile(svg, os.path.join(dst_dir, 'img', name + '.svg'))
    im = Image.open(png)
    w = 900
    if im.size[0] > w:
        im = im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
    im.save(os.path.join(dst_dir, 'thumbs', name + '.png'))
    return has_svg


def figure_card(fid, no, title, used, has_svg, wide=True):
    dl = f'<span class="dl"><a href="img/{fid}.png">PNG</a>' + (f'<a href="img/{fid}.svg">SVG</a>' if has_svg else '') + '</span>'
    return (f'<figure class="fc" id="{fid}"><a class="zoom" href="img/{fid}.png"><img loading="lazy" src="thumbs/{fid}.png" alt="{E(title)}"></a>'
            f'<figcaption><span class="n">{E(no)}</span><span class="t">{E(title)}</span>'
            + (f'<span class="u">{E(used)}</span>' if used else '') + dl + '</figcaption></figure>')


def page(title, body, depth=0, crumbs=None):
    up = '../' * depth
    nav = ''
    if depth:
        nav = f'<div class="top"><a href="{up}">Figures start page</a>' + ''.join(f'<span class="sep">/</span>{c}' for c in (crumbs or [])) + '</div>'
    css = CSS.replace('url("fonts/', f'url("{up}assets/fonts/')
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title><style>\n{css}</style></head><body>{nav}<main>{body}</main>{LB_JS}</body></html>')


def build_mosaic():
    src = os.path.join(ROOT, 'mosaic2026', 'figures')
    out = os.path.join(src, 'out')
    if not os.path.isdir(out):
        return 0
    dst = os.path.join(DOCS, 'mosaic2026')
    # captions from the README table: | `name` | content | used in |
    info = {}
    for line in open(os.path.join(src, 'README.md'), encoding='utf8'):
        m = re.match(r'^\| `(\w[\w-]*)` \| (.*?) \| (.*?) \|\s*$', line)
        if m:
            info[m.group(1)] = (m.group(2).strip(), m.group(3).strip())
    names = sorted(f[:-4] for f in os.listdir(out) if f.endswith('.png'))
    groups = {'Part I': [], 'Part II': [], 'Further figures': []}
    for n in names:
        used = info.get(n, ('', ''))[1]
        g = 'Part II' if used.startswith('Part II') else 'Part I' if used.startswith('Part I') else 'Further figures'
        groups[g].append(n)
    lead = {'Part I': 'Linked Data basics: from tables to graphs, CIDOC CRM, SPARQL and FAIR, with the Ogham stone CIIC 81 as the running example.',
            'Part II': 'Measurements, time and place: SOSA and geo-lod, competing ages, identifiers, coordinates, vocabularies and crosswalks.',
            'Further figures': 'Figures that are not (yet) assigned to a part in the plan.'}
    body = [f'<h1>MOSAIC Winter School 2026: figures</h1><p class="lead">Slides figures for Part I and Part II (Kiel, 4 December 2026). '
            f'Fira Sans, flat colours, no title or footer in the image; canvas 2400 x 900 px, transparent background, highlight in MOSAIC amethyst. '
            f'Click an image to enlarge, Esc or click to close.</p>',
            f'<ul class="facts"><li><b>{len(names)}</b> figures</li><li>PNG and SVG</li><li>Drawings CC BY 4.0, Florian Thiery</li><li>Wikidata statements CC0</li></ul>',
            '<div class="jump">' + ''.join(f'<a href="#{k.lower().replace(" ", "-")}">{k} ({len(v)})</a>' for k, v in groups.items() if v) + '</div>']
    for k, v in groups.items():
        if not v:
            continue
        cards = []
        for n in v:
            has_svg = copy_png(out, dst, n)
            cont, used = info.get(n, ('', ''))
            cards.append(figure_card(n, short_no(n), (cont[:1].upper() + cont[1:]) if cont else humanise(n), used if cont else '', has_svg))
        body.append(f'<h2 class="part" id="{k.lower().replace(" ", "-")}">{k}</h2><p class="sec">{E(lead[k])}</p><div class="grid">{"".join(cards)}</div>')
    body.append(f'<footer>Source: <a href="{REPO_URL}/tree/main/mosaic2026/figures">mosaic2026/figures</a> (<code>figs.py</code>, README with the figure plan).</footer>')
    os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, 'index.html'), 'w', encoding='utf8').write(page('Figures: MOSAIC Winter School 2026', ''.join(body), 1, ['MOSAIC 2026']))
    return len(names)


CHUBLETS = {  # file stem: (title, note)
    'fig-class-tree': ('Class tree', 'Software classes and their instances, with the Wikidata items they refer to.'),
    'fig-hso': ('HSO: classes and properties', 'Class tree, object properties and data properties of the ontology.'),
    'fig-four-forms': ('Four forms of one item', 'The Alligator item as a row in the open-archaeo list, in Wikidata, in the federation Wikibase and in wikibase-static.'),
    'fig-item': ('Item page', 'Item page of Alligator - Allen Transformer.'),
    'fig-statement': ('Anatomy of a statement', 'A statement with references and qualifiers.'),
    'fig-semantics': ('Semantics of the item', 'Properties of the item Alligator - Allen Transformer with their values and shared references.'),
    'fig-export': ('Export to metadata formats', 'Repository metadata exported as CoMET-RS, CodeMeta, QuickStatements and Turtle.'),
    'fig-pipe': ('Pipeline', 'From counts and dates to the chronology.'),
    'fig-how-to': ('How to: four steps', 'List it, find it in Wikidata, describe it, check it.'),
    'fig-journey-map': ('Journey map', ''),
    'fig-places': ('Places', 'The three places of a chublet: Wikidata, federation Wikibase and wikibase-static.'),
    'fig-query': ('Query page', 'Query editor with a result table.'),
    'fig-timeline': ('Timeline', 'Alligator and the Little Minions, 2018 to 2026.'),
}


def build_chublets():
    src = os.path.join(ROOT, 'caa2026_chublets-software', 'figures')
    if not os.path.isdir(src):
        return 0
    dst = os.path.join(DOCS, 'caa2026_chublets')
    names = sorted(f[:-4] for f in os.listdir(src) if f.endswith('.png'))
    cards = []
    for i, n in enumerate(names, 1):
        has_svg = copy_png(src, dst, n)
        title, note = CHUBLETS.get(n, (humanise(n.replace('fig-', '')), ''))
        cards.append(figure_card(n, f'Fig. {i}', title, note, has_svg))
    body = (f'<h1>chublets.software: figures</h1><p class="lead">Figures for the CAA 2026 contribution on chublets, the Little Minions and the Alligator example item. '
            f'Click an image to enlarge, Esc or click to close.</p><ul class="facts"><li><b>{len(names)}</b> figures</li><li>PNG and SVG where available</li></ul>'
            f'<div class="note">Titles are working titles taken from the file names; the captions of the manuscript are not part of this repository yet.</div>'
            f'<div class="grid" style="margin-top:24px">{"".join(cards)}</div>'
            f'<footer>Source: <a href="{REPO_URL}/tree/main/caa2026_chublets-software/figures">caa2026_chublets-software/figures</a>.</footer>')
    os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, 'index.html'), 'w', encoding='utf8').write(page('Figures: chublets.software', body, 1, ['chublets.software']))
    return len(names)


# -------------------------------------------------------------------------------------------------------- start page
def build_start(counts):
    body = ['<h1>Figures: help pages</h1>',
            '<p class="lead">Working pages for figures that are made and checked in the open: galleries with the submitted and the new versions, '
            'figure lists with captions and file names, and overviews of the slide figures. All figures use the same house style '
            '(Fira Sans, flat colours, amber property chips).</p>',
            '<div class="jump">' + ''.join(f'<a href="#{re.sub(r"[^a-z0-9]+", "-", g.lower()).strip("-")}">{E(g)}</a>' for g, _, _ in CATALOGUE) + '</div>']
    for group, lead, cards in CATALOGUE:
        html_cards = ''
        for c in cards:
            if not os.path.exists(os.path.join(DOCS, c['slug'], 'index.html')):
                continue
            tag = c['tag'].replace('{n}', str(counts.get(c['slug'], '')))
            text = c.get('text', '')
            if c.get('yaml'):
                n_new, n_all = yaml_counts(c['yaml'][1])
                text = f'{n_new} of {n_all} figures redrawn or new, each next to the submitted version, with caption and notes.' if n_all else text
            html_cards += (f'<a class="card" href="{c["slug"]}/"><div class="thumb"><img src="{c["slug"]}/{c["thumb"]}" alt="{E(c["alt"])}"></div>'
                           f'<div class="body"><div class="tag">{E(tag)}</div><h3>{E(c["title"])}</h3><div class="meta">{E(text)}</div>'
                           f'<span class="go">Open &rarr;</span></div></a>')
        if html_cards:
            gid = re.sub(r'[^a-z0-9]+', '-', group.lower()).strip('-')
            body.append(f'<h2 class="part" id="{gid}">{E(group)}</h2><p class="sec">{E(lead)}</p><div class="grid">{html_cards}</div>')
    body.append(f'<footer>Source, scripts and data: <a href="{REPO_URL}">florianthiery/figures-tmp-help</a>. '
                f'Every page is built by a script in the repository; see the README for the run commands.</footer>')
    open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf8').write(page('Figures: help pages', ''.join(body), 0))


NAV_MARK = 'data-sitenav'
NAV = ('<div ' + NAV_MARK + ' style="background:#fff;border-bottom:1px solid #d4d4d0;padding:10px 24px;font:500 15px/1.4 \'Fira Sans\',system-ui,sans-serif">'
       '<a href="../" style="color:#9a3412;text-decoration:none">&larr; Figures start page</a></div>')


def add_nav():
    """puts the link back to the start page on top of every gallery page (idempotent)"""
    for d in sorted(os.listdir(DOCS)):
        p = os.path.join(DOCS, d, 'index.html')
        if not os.path.isfile(p):
            continue
        s = open(p, encoding='utf8').read()
        if NAV_MARK in s or 'class="top"' in s:
            continue
        s2 = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + NAV, s, count=1)
        if s2 != s:
            open(p, 'w', encoding='utf8').write(s2)


def main():
    fonts = os.path.join(DOCS, 'assets', 'fonts')
    os.makedirs(fonts, exist_ok=True)
    for f in ('FiraSans-400.ttf', 'FiraSans-500.ttf', 'FiraSans-700.ttf'):
        s = os.path.join(DOCS, 'derse26_geographs', 'fonts', f)
        if os.path.exists(s) and not os.path.exists(os.path.join(fonts, f)):
            shutil.copyfile(s, os.path.join(fonts, f))
    counts = {'mosaic2026': build_mosaic(), 'caa2026_chublets': build_chublets()}
    build_start(counts)
    add_nav()
    open(os.path.join(DOCS, '.nojekyll'), 'a').close()
    print('wrote docs/index.html and', counts)


if __name__ == '__main__':
    main()
