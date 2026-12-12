"""One full-page figure from the three Linked Pipes figures of the CAA 2026 paper.
Run: CAA=/path/to/caa_2026_chublets-software python3 step_linkedpipes_page.py
Panel titles follow geographs/STYLE.md: black rounded square 40 x 40 px (radius 6) with a white letter,
28 px medium title next to it, panels separated by a thin grey line (#d4d4d0). White background, no header or footer."""
import os
from PIL import Image, ImageDraw, ImageFont
caa = os.environ["CAA"]
W, X0, TITLE_H, GAP = 2000, 40, 70, 70
MED = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Medium.ttf"
TITLES = [("A", "The Alligator pipe: tools, data and the tools described in Wikidata"),
          ("B", "A step of the pipe meets the chublet of its tool"),
          ("C", "One run of a step in CIDOC CRM and CRMdig, with DCAT and PROV-O")]
panels = []
for name in ("fig-pipe", "fig-pipe-chublet", "fig-pipe-crm"):
    im = Image.open(os.path.join(caa, "img", name + ".png")).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); panels.append(bg.convert("RGB"))
H = 20 + sum(TITLE_H + p.height for p in panels) + GAP * 2 + 20
canvas = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(canvas)
f = ImageFont.truetype(MED, 28); y = 20
for i, (p, (letter, title)) in enumerate(zip(panels, TITLES)):
    d.rounded_rectangle([X0, y, X0 + 40, y + 40], radius=6, fill="#000")
    d.text((X0 + 20, y + 20), letter, font=f, fill="#fff", anchor="mm")
    d.text((X0 + 56, y + 20), title, font=f, fill="#1f1f1f", anchor="lm")
    y += TITLE_H
    canvas.paste(p, ((W - p.width) // 2, y)); y += p.height
    if i < 2:
        d.line([(X0, y + GAP // 2), (W - X0, y + GAP // 2)], fill="#d4d4d0", width=2); y += GAP
os.makedirs("../out", exist_ok=True)
canvas.crop((0, 0, W, y + 20)).save("../out/linkedpipes-page.png"); print(W, y + 20, round((y + 20) / W, 2))
