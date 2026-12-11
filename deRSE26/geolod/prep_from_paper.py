"""Fills the gallery of "Two Sides of the FAIR4RS Coin" from the two paper repositories (no network):
  gallery/old/*.jpg   downsized copies (1600 px wide) of the submitted figures, from the v1 repository (img/)
  out/*.png           the new figures, copied from the v2 repository (img/paper-*.png, as used in the paper)
  captions_old.yaml   captions of the submitted version, read from sections/*.tex of v1 (key = image file name without extension)
  captions.yaml       captions of the revised version, read from sections/*.tex of v2
Run (Windows cmd, one line), then build the page:
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install pillow pyyaml && python prep_from_paper.py --v1 C:\\git\\derse26-eceasst-twosidescoin_v1 --v2 C:\\git\\derse26-eceasst-twosidescoin_v2 && python build_gallery.py"""
import argparse, glob, os, re, shutil, yaml
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
REF = {  # numbers of sections, figures and listings in the two PDFs
    'v1': {'sec:pipeline': 'Section 3', 'sec:lod': 'Section 4', 'sec:bridging': 'Section 5',
           'lst:sparql-lineage': 'Listing 1', 'lst:sparql-sisal': 'Listing 2', 'lst:sparql-bridging': 'Listing 3'},
    'v2': {'sec:pipeline': 'Section 4', 'sec:lod': 'Section 5', 'sec:bridging': 'Section 6', 'fig:pipeline': 'Figure 5',
           'lst:sparql-lineage': 'Listing 1', 'lst:sparql-sisal': 'Listing 2', 'lst:sparql-bridging': 'Listing 3'}}
SUB = {'0': '\u2080', '1': '\u2081', '2': '\u2082', '3': '\u2083', '4': '\u2084'}
SUP = {'1': '\u00b9', '8': '\u2078'}
def plain(t, ver):
    t = re.sub(r'~?\\cite\{[^}]*\}', '', t)
    t = t.replace('al. .', 'al.').replace('al..', 'al.')
    t = re.sub(r'(?:Section|Listing|Figure)~\\ref\{([^}]*)\}', lambda m: REF[ver][m.group(1)], t)
    t = re.sub(r'\\textsubscript\{([^}]*)\}', lambda m: ''.join(SUB.get(c, c) for c in m.group(1)), t)
    t = re.sub(r'\\textsuperscript\{([^}]*)\}', lambda m: ''.join(SUP.get(c, c) for c in m.group(1)), t)
    t = re.sub(r'CH\$_4\$', 'CH\u2084', t); t = t.replace('$\\delta^{18}$O$_\\mathrm{atm}$', '\u03b4\u00b9\u2078Oatm')
    t = t.replace('$\\delta^{18}$O', '\u03b4\u00b9\u2078O').replace('$\\rightarrow$', '\u2192')
    t = t.replace('\\ensuremath{\\delta}', '\u03b4').replace('\\ensuremath{\\pm}', '\u00b1')
    t = re.sub(r'\\(?:emph|textbf)\{([^}]*)\}', r'\1', t)
    t = t.replace('\\_', '_').replace('\\,', '\u2009').replace('\\ ', ' ').replace('--', '\u2013').replace('~', ' ').replace('\u2013 Florian', '\u2013 Florian')
    t = t.replace('vs.\\', 'vs.')
    return ' '.join(t.split())
def captions(root, ver):
    out = {}
    for f in sorted(glob.glob(os.path.join(root, 'sections', '*.tex'))):
        s = open(f, encoding='utf8').read()
        for m in re.finditer(r'\\begin\{figure\*?\}', s):
            blk = s[m.start():s.find('\\end{figure', m.end())]
            g = re.search(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', blk); i = blk.find('\\caption{')
            if not g or i < 0: continue
            j, d = i + 9, 1
            while d: d += (blk[j] == '{') - (blk[j] == '}'); j += 1
            out[os.path.splitext(os.path.basename(g.group(1)))[0]] = plain(blk[i + 9:j - 1], ver)
    return out
ap = argparse.ArgumentParser(); ap.add_argument('--v1', required=True); ap.add_argument('--v2', required=True); a = ap.parse_args()
os.makedirs(os.path.join(HERE, 'gallery', 'old'), exist_ok=True); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
old = captions(a.v1, 'v1'); new = captions(a.v2, 'v2')
for k in old:
    im = Image.open(glob.glob(os.path.join(a.v1, 'img', k + '.*'))[0]).convert('RGB')
    if im.width > 1600: im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im.save(os.path.join(HERE, 'gallery', 'old', k + '.jpg'), quality=85)
for k in new: shutil.copy2(os.path.join(a.v2, 'img', k + '.png'), os.path.join(HERE, 'out', k + '.png'))
for name, d in (('captions_old.yaml', old), ('captions.yaml', new)):
    yaml.safe_dump({k: {'caption': v} for k, v in d.items()}, open(os.path.join(HERE, name), 'w', encoding='utf8'), allow_unicode=True, width=1000, sort_keys=False)
print(len(old), 'old,', len(new), 'new figures')
