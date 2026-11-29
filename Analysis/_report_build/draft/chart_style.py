"""Shared chart style for the report (2026-11-29, user: no value labels on bar charts; distinct colours and textures per asset class)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999999",
                     "hatch.linewidth": 0.6})

# one hue and one texture per asset class / energy bucket, used in every chart
CLASS = {
    "Energy":            dict(color="#1b4f8a", hatch="",     ls="-"),
    "Base Metals":       dict(color="#a0522d", hatch="////", ls="--"),
    "Precious Metals":   dict(color="#c9a227", hatch="....", ls="-."),
    "Agriculture":       dict(color="#4f8a3a", hatch="xxxx", ls=":"),
    "Petroleum":         dict(color="#1b4f8a", hatch="",     ls="-"),
    "Gas and Emissions": dict(color="#2e8b7a", hatch="////", ls="--"),
    "NGL":               dict(color="#d9822b", hatch="....", ls="-."),
}
# sub-periods: tints of the class colour, darkest for the latest period; full sample: the class colour with a dark edge
PERIODS = [("Full 2012-", "Full sample", 1.00), ("P1 2012-16", "2012-2016", 0.35), ("P2 2017-21", "2017-2021", 0.60), ("P3 2022-", "2022-2026", 0.85)]


def tint(color, f):
    r, g, b = to_rgb(color)
    return (1 - f + f * r, 1 - f + f * g, 1 - f + f * b)


def style_axes(ax):
    ax.axhline(0, color="#777777", lw=0.8)
    ax.yaxis.grid(True, color="#e8e8e8", lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", colors="#444444")
