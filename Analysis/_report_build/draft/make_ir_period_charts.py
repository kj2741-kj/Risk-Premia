"""IR by period charts, redesign (2026-11-29, user: periods were hard to tell apart as tints of one colour).
Periods are now the labelled groups on the x axis; inside each group every asset class / bucket keeps its report-wide colour and
texture (chart_style.CLASS). The full sample is set apart by a light background band. No value labels.
-> fig_4_2_ir_periods_v4.png (four classical asset classes), fig_6_1_ir_periods_v5.png (three energy buckets).
Run from the repo root:  python -I Analysis/_report_build/draft/make_ir_period_charts.py"""
import sys
import numpy as np, pandas as pd
sys.path[:0] = ["Analysis/_report_build/draft"]
from chart_style import plt, CLASS, PERIODS, style_axes

D = "Analysis/_report_build/draft"
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
b = met[(met.level == "bucket") & (met.series == "EW PORT")]
PLAB = {"Full 2012-": "Full sample\n2012–2026", "P1 2012-16": "2012–2016", "P2 2017-21": "2017–2021", "P3 2022-": "2022–2026"}


def chart(names, out, ylim, figsize=(6.4, 3.3)):
    fig, ax = plt.subplots(figsize=figsize)
    n = len(names); w = 0.8 / n
    ax.axvspan(-0.5, 0.5, color="#f2f2f2", zorder=0, lw=0)                  # full-sample band
    for i, (key, _, _) in enumerate(PERIODS):
        for j, c in enumerate(names):
            v = float(b[(b.name == c) & (b.window == key)]["ir"].iloc[0])
            ax.bar(i + (j - (n - 1) / 2) * w, v, w * 0.9, color=CLASS[c]["color"], hatch=CLASS[c]["hatch"],
                   edgecolor="white", linewidth=0, label=c if i == 0 else None, zorder=2)
    for x in (1.5, 2.5):
        ax.axvline(x, color="#dddddd", lw=0.6, zorder=1)
    style_axes(ax)
    ax.set_xlim(-0.5, len(PERIODS) - 0.5)
    ax.set_xticks(range(len(PERIODS))); ax.set_xticklabels([PLAB[k] for k, _, _ in PERIODS], fontsize=8.5)
    ax.set_ylabel("Information ratio"); ax.set_ylim(*ylim)
    ax.legend(frameon=False, ncol=n, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(); fig.savefig(f"{D}/{out}", dpi=300); plt.close(fig)


chart(["Energy", "Base Metals", "Precious Metals", "Agriculture"], "fig_4_2_ir_periods_v4.png", (-0.8, 1.45))
chart(["Petroleum", "Gas and Emissions", "NGL"], "fig_6_1_ir_periods_v5.png", (0, 2.2))
print("ok")
