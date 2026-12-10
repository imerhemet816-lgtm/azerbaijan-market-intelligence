"""
Project visual identity for all Python charts.

Palette (semantic):
    Banking     Royal Blue  #2563EB
    Fintech     Teal        #14B8A6
    E-commerce  Violet      #8B5CF6
    Positive    Emerald     #10B981
    Negative    Soft Red    #EF4444
    Risk        Amber       #F59E0B
    Neutral     Slate Gray  #64748B
Typography: Inter (fallback: Segoe UI, DejaVu Sans).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

NAVY = "#0F172A"
BLUE = "#2563EB"
TEAL = "#14B8A6"
EMERALD = "#10B981"
SKY = "#38BDF8"
VIOLET = "#8B5CF6"
AMBER = "#F59E0B"
RED = "#EF4444"
BG = "#F8FAFC"
WHITE = "#FFFFFF"
SLATE = "#64748B"
GRID = "#E2E8F0"
INK = "#1E293B"

SEMANTIC = {"banking": BLUE, "fintech": TEAL, "ecommerce": VIOLET, "positive": EMERALD,
            "negative": RED, "risk": AMBER, "neutral": SLATE}

ROOT = Path(__file__).resolve().parents[1]
VIS = ROOT / "visuals"


def apply_style() -> None:
    mpl.rcParams.update({
        "font.family": ["Inter", "DejaVu Sans"],
        "font.size": 10.5,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlecolor": NAVY,
        "axes.titlelocation": "left",
        "axes.titlepad": 26,
        "axes.labelsize": 10,
        "axes.labelcolor": SLATE,
        "axes.edgecolor": GRID,
        "axes.linewidth": 0.8,
        "axes.facecolor": WHITE,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linewidth": 0.7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "ytick.left": False,
        "legend.frameon": False,
        "legend.fontsize": 9.5,
        "figure.facecolor": WHITE,
        "figure.dpi": 110,
        "savefig.dpi": 220,
        "savefig.bbox": "tight",
        "savefig.facecolor": WHITE,
        "svg.fonttype": "none",
    })


def subtitle(ax, text: str) -> None:
    """Grey subtitle placed under the bold insight title."""
    ax.text(0, 1.035, text, transform=ax.transAxes, fontsize=10, color=SLATE, va="bottom", ha="left")


def source(fig, text: str, y: float = -0.035) -> None:
    fig.text(0.01, y, text, fontsize=8, color=SLATE, ha="left", va="top")


def accent_bar(fig, color: str = BLUE, y: float = 1.0) -> None:
    """Thin brand bar along the top edge of the figure."""
    fig.add_artist(plt.Rectangle((0, y), 1, 0.012, transform=fig.transFigure, color=color, clip_on=False))


def fmt_thousands(dec: int = 0):
    return FuncFormatter(lambda x, _: f"{x:,.{dec}f}")


def fmt_pct(dec: int = 0):
    return FuncFormatter(lambda x, _: f"{x:.{dec}f}%")


def save(fig, folder: str, name: str) -> list[Path]:
    out = VIS / folder
    out.mkdir(parents=True, exist_ok=True)
    paths = [out / f"{name}.png", out / f"{name}.svg"]
    for p in paths:
        fig.savefig(p)
    plt.close(fig)
    return paths


def label_last(ax, x, y, text, color, dx=6, dy=0):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", color=color,
                fontsize=9.5, fontweight="bold", va="center")
