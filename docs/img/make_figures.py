import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))

# Palette shared by all repos. OURS = our result; STOCK = baseline.
OURS, OURS_LIGHT, OURS_PALE = "#f47230", "#f9a77e", "#fcd3be"
STOCK, STOCK_DARK = "#8c8c8c", "#555555"
BLUE, SKY, GREEN, PURPLE = "#0072b2", "#56b4e9", "#009e73", "#cc79a7"
INK, MUTED = "#222222", "#666666"

plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11,
    "axes.edgecolor": "#cccccc", "axes.labelcolor": MUTED, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": INK, "figure.dpi": 150, "savefig.dpi": 150,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "font.family": "DejaVu Sans",
})


def clean(ax, grid="x"):
    ax.grid(axis=grid, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def finish(fig, name, source, y=-0.06):
    fig.text(0.01, y, source, fontsize=8.5, color=MUTED, ha="left", va="top")
    fig.savefig(HERE / name, bbox_inches="tight", pad_inches=0.2, facecolor="white")
    plt.close(fig)

from matplotlib.patches import Rectangle


def content(ax, y_from, y_to, shift, color):
    """The report page of main.cpp, rows y_from..y_to, moved up by shift."""
    texts = [
        (6, 8, "ILI9341_DRIVER", 10, "left"), (6, 44, "rotation=0  240x320", 7.5, "left"),
        (6, 60, "FR7", 17, "left"), (232, 130, "RIGHT-EDGE OK", 9, "right"),
        (120, 286, "LAST-ROW OK", 9, "center"), (4, 300, "BL", 8, "left"), (222, 300, "BR", 8, "left"),
    ]
    for x, y, s, size, ha in texts:
        if y_from <= y < y_to:
            ax.text(x, y - shift, s, fontsize=size, ha=ha, va="top", color=color)
    if y_from <= 96 < y_to:
        for x in range(0, 240, 20):
            ax.plot([x, x], [96 - shift, (108 if x % 40 == 0 else 102) - shift], color=color, lw=0.8)


def layout():
    d = D["layout"]
    cw, ch, gw, gh = d["canvas_w"], d["canvas_h"], d["glass_w"], d["glass_h"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 5.0), gridspec_kw={"width_ratios": [cw, gw]})
    for ax, w, h in ((a, cw, ch), (b, gw, gh)):
        ax.set_xlim(-8, w + 8)
        ax.set_ylim(ch + 8, -8)
        ax.set_aspect("equal")
        ax.set_anchor("N")
        ax.axis("off")

    a.set_title(f"The sketch draws {cw} x {ch}", loc="left")
    a.add_patch(Rectangle((0, 0), cw, gh, fill=False, ec=STOCK_DARK, lw=1.5))
    a.add_patch(Rectangle((0, gh), cw, ch - gh, color=OURS_PALE, lw=0))
    a.add_patch(Rectangle((0, gh), cw, ch - gh, fill=False, ec=OURS, lw=1.5))
    content(a, 0, ch, 0, INK)
    a.text(cw / 2, (gh + ch) / 2 - 16, f"rows {gh}-{ch - 1}", ha="center", color=OURS, fontsize=10)

    b.set_title(f"The stock driver puts it on a {gw} x {gh} window", loc="left")
    b.add_patch(Rectangle((cw, 0), gw - cw, gh, color="#d9d9d9", lw=0, hatch="//", ec=STOCK))
    b.add_patch(Rectangle((0, 0), cw, ch - gh, color=OURS_PALE, lw=0))
    b.add_patch(Rectangle((0, 0), gw, gh, fill=False, ec=STOCK_DARK, lw=1.5))
    content(b, 0, gh, 0, INK)
    content(b, gh, ch, gh, OURS)
    b.text(cw + (gw - cw) / 2, gh / 2, f"last {gw - cw} columns\nnever written:\nold screen stays",
           ha="center", va="center", rotation=90, fontsize=10,
           bbox=dict(fc="white", ec="none", alpha=0.85))
    b.text(0, gh + 14, f"Rows {gh}-{ch - 1} wrap round and print over the header (orange).\n"
           f"{gw - cw} of {gw} columns = 25% of the glass.", va="top", fontsize=10, color=OURS)
    finish(fig, "stock-driver-layout.png",
           "Source: src/main.cpp (rotation 0) and the photo wrong-rot0-residual.jpg. Glass shown turned sideways, as photographed.", y=0.06)


layout()
