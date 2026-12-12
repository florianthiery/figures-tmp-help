"""One full-page figure from the three Linked Pipes figures of the CAA 2026 paper.
Run: CAA=/path/to/caa_2026_chublets-software python3 step_linkedpipes_page.py
Panels (a) pipe, (b) a step meets the chublet, (c) one run in CIDOC CRM and CRMdig.
White background; panel letters only, no header or footer text."""
import os
from PIL import Image, ImageDraw, ImageFont
caa = os.environ["CAA"]
W, PAD, GAP = 1800, 70, 90
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Bold.ttf"
panels = []
for name in ("fig-pipe", "fig-pipe-chublet", "fig-pipe-crm"):
    im = Image.open(os.path.join(caa, "img", name + ".png")).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im)
    im = bg.convert("RGB")
    k = (W - 2 * PAD) / im.width if name == "fig-pipe" else 1.0
    if name == "fig-pipe": im = im.resize((W - 2 * PAD, round(im.height * k)), Image.LANCZOS)
    panels.append(im)
H = PAD + sum(p.height for p in panels) + GAP * 2 + PAD
canvas = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(canvas)
f = ImageFont.truetype(FONT, 54); y = PAD
for i, (p, letter) in enumerate(zip(panels, "abc")):
    x = (W - p.width) // 2 if p.width < W else 0
    canvas.paste(p, (x, y))
    d.text((14, y - 6), letter, font=f, fill="#3b1a4a")
    y += p.height
    if i < 2:
        d.line([(PAD, y + GAP // 2), (W - PAD, y + GAP // 2)], fill="#d9d4cf", width=3)
        y += GAP
os.makedirs("../out", exist_ok=True)
canvas.save("../out/linkedpipes-page.png"); print(canvas.size, round(canvas.height / canvas.width, 2))
