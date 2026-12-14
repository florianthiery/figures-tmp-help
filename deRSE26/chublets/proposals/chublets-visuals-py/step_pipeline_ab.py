"""Combines the interplay (A) and curation (B) figures into one page figure, house style panel badges.
Run after step_interplay_v4.py and step_curation_v4.py: python step_pipeline_ab.py IMG_DIR OUT.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
MED = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Medium.ttf"
img, out = sys.argv[1], sys.argv[2]
def ld(p):
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); return bg.convert("RGB")
A, B = ld(f"{img}/chublets-interplay-v4.png"), ld(f"{img}/chublets-curation-v4.png")
T = [("A", "The interplay of sources, tables, outputs and Wikidata"), ("B", "How curation works: import, merge, and a person decides")]
W = max(A.width, B.width) + 160; k = W / 2000
f = ImageFont.truetype(MED, int(28 * k)); TH, GAP, X0, S = int(70 * k), int(70 * k), int(40 * k), int(40 * k)
C = Image.new("RGB", (W, int(20 * k) + 2 * TH + A.height + B.height + GAP + int(20 * k)), "white"); d = ImageDraw.Draw(C); y = int(20 * k)
for i, (P, (l, t)) in enumerate(zip((A, B), T)):
    d.rounded_rectangle([X0, y, X0 + S, y + S], radius=int(6 * k), fill="#000"); d.text((X0 + S // 2, y + S // 2), l, font=f, fill="#fff", anchor="mm")
    d.text((X0 + S + int(16 * k), y + S // 2), t, font=f, fill="#1f1f1f", anchor="lm"); y += TH
    C.paste(P, ((W - P.width) // 2, y)); y += P.height
    if i == 0:
        d.line([(X0, y + GAP // 2), (W - X0, y + GAP // 2)], fill="#d4d4d0", width=max(2, int(2 * k))); y += GAP
C.crop((0, 0, W, y + int(20 * k))).save(out)
