#!/usr/bin/env python3
"""Figure 1 (draft): one event, several statements, each with its source.

Solid arrows: relations as modelled for the Campanian Ignimbrite graph.
Dashed arrows: proposed statements about the findspots, not yet modelled.
Writes SVG, PDF and PNG to ./out, byte-identical between runs.
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

matplotlib.rcParams.update({"font.family": "DejaVu Sans", "svg.hashsalt": "aiucd2027",
                            "pdf.fonttype": 42})
OUT = pathlib.Path(__file__).resolve().parent / "out"
GREEN, GREY, PURPLE, AMBER = "#166534", "#e2e8f0", "#4c1d95", "#fbbf24"
W, H = 7.2, 5.5


def node(ax, x, y, w, h, text, kind):
    fc, tc = {"real": (GREEN, "white"), "info": (GREY, "black"), "term": (PURPLE, "white")}[kind]
    r = 0.08 if kind == "real" else h / 2.2
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                 boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec="black", lw=0.8))
    ax.text(x, y, text, ha="center", va="center", fontsize=7, color=tc, linespacing=1.25, zorder=3)


def edge(ax, a, b, label, dashed=False):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, lw=0.9, color="black",
                 ls="--" if dashed else "-", shrinkA=0, shrinkB=0, zorder=1))
    ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, label, ha="center", va="center", fontsize=7,
            zorder=4, bbox=dict(boxstyle="round,pad=0.25", fc=AMBER, ec="black", lw=0.5))


def main():
    OUT.mkdir(exist_ok=True)
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W), ax.set_ylim(0, H), ax.axis("off")
    node(ax, 3.15, 4.05, 1.55, 0.55, "Campanian Ignimbrite\nE5 Event", "real")
    node(ax, 0.65, 4.05, 1.15, 0.55, "Campi Flegrei\nE53 Place", "real")
    node(ax, 5.75, 4.05, 1.3, 0.55, "eruption time-span\nE52 Time-Span", "info")
    edge(ax, (2.37, 4.05), (1.23, 4.05), "P7 took place at")
    edge(ax, (3.93, 4.05), (5.10, 4.05), "P4 has time-span")
    node(ax, 4.0, 5.10, 1.55, 0.62, "39.85 ± 0.14 ka\n(Giaccio et al. 2017)\nE13 Attr. Assignment", "info")
    node(ax, 6.25, 5.10, 1.65, 0.62, "39,940 ± 150 b2k, Auel\n(Schenk et al. 2024)\nE13 Attr. Assignment", "info")
    edge(ax, (4.35, 4.79), (5.45, 4.33), "P140 assigned\nattribute to")
    edge(ax, (6.25, 4.79), (6.0, 4.33), "P140 assigned\nattribute to")
    for x, t in [(1.0, "Serino\nopen-air site"), (3.15, "Castelcivita\ncave sequence"),
                 (5.75, "Auel maar, Eifel\nCI cryptotephra")]:
        node(ax, x, 2.63, 1.35, 0.5, t, "real")
    for a, b in [((2.55, 3.77), (1.25, 2.88)), ((3.15, 3.77), (3.15, 2.88)), ((3.80, 3.77), (5.45, 2.88))]:
        edge(ax, a, b, "P12 occurred in the\npresence of")
    for x, t in [(1.0, "proxy statement\nregional proxy for\nE13 Attr. Assignment"),
                 (3.15, "interpretation\nFalcucci et al. 2024\nE13 Attr. Assignment"),
                 (5.75, "interpretation\nSchenk et al. 2024\nE13 Attr. Assignment")]:
        node(ax, x, 1.45, 1.45, 0.58, t, "info")
        edge(ax, (x, 1.74), (x, 2.38), "P140 assigned\nattribute to", True)
    for x, t, k in [(1.0, "Monticchio pollen record\nPANGAEA 872880", "info"),
                    (3.15, "techno-cultural shift\npredates the CI", "term"),
                    (5.75, "no direct effect on\nEifel vegetation", "term")]:
        node(ax, x, 0.33, 1.6, 0.46, t, k)
        edge(ax, (x, 1.16), (x, 0.56), "P141 assigned", True)
    fig.savefig(OUT / "fig1_ci_hub.svg", metadata={"Date": None})
    fig.savefig(OUT / "fig1_ci_hub.pdf", metadata={"CreationDate": None})
    fig.savefig(OUT / "fig1_ci_hub.png", dpi=400)
    plt.close(fig)


if __name__ == "__main__":
    main()
