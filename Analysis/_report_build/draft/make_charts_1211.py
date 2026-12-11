"""Chart labels after Kartavya's v3 draft and mentor comment 11 (2026-12-11): "sub-sector" for "bucket" and US spelling "Aluminum".
Rebuilds only the three report charts whose image text changed, with the same code as their original builders
(Figure 4.1 of the report = fig_5_1_contango_v3.png from build_docx_5v3.py; Figure 5.6 = fig_6_4_value100.png from patch_s6_charts.py;
Figure 6.3 = fig_7_2_capital_v3.png from build_docx_7v4.py), so that the older builders and their Word drafts are not rerun.
Run from the repo root:  python -I Analysis/_report_build/draft/make_charts_1211.py"""
import os, sys, json, pickle
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["Analysis/_report_build/draft", "Analysis/_report_build", "research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np, pandas as pd
from chart_style import plt, CLASS
from matplotlib.patches import Patch
import rb_core as R

D = "Analysis/_report_build/draft"

# ---------------- Figure 4.1: share of days in contango by product ----------------
rows = json.load(open(f"{D}/contango_share.json"))
fig, ax = plt.subplots(figsize=(6.4, 3.3))
x = np.arange(len(rows))
for i, (cls, prod, v) in enumerate(rows):
    ax.bar(i, v, 0.72, color=CLASS[cls]["color"], hatch=CLASS[cls]["hatch"], edgecolor="white", linewidth=0)
ax.axhline(50, color="#777777", lw=0.7, ls=":")
ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
short = {"Heating Oil": "Heating\nOil", "Henry Hub": "Henry\nHub", "Live Cattle": "Live\nCattle", "Aluminium": "Alumi-\nnum", "Platinum": "Plati-\nnum",
         "Palladium": "Palla-\ndium", "Soybean": "Soy-\nbean", "Coffee": "Cof-\nfee", "Copper": "Cop-\nper"}
ax.set_xticks(x); ax.set_xticklabels([short.get(r[1], r[1]) for r in rows], fontsize=6.6)
ax.set_ylabel("Share of days in contango (%)"); ax.set_ylim(0, 105)
ax.legend(handles=[Patch(facecolor=CLASS[c]["color"], hatch=CLASS[c]["hatch"], edgecolor="white", label=c) for c in ["Energy", "Base Metals", "Precious Metals", "Agriculture"]],
          frameon=False, ncol=4, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_5_1_contango_v3.png", dpi=300); plt.close(fig)

# ---------------- Figure 5.6: value of USD 100 in each sub-sector and in the portfolio of all three (log scale) ----------------
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
fig, ax = plt.subplots(figsize=(6.2, 3.3))
for k, lab in (("petroleum", "Petroleum"), ("pen", "Gas and Emissions"), ("ngl", "NGL")):
    s_ = res["buckets"][k]["ew"].loc[R.REPORT_START:].dropna()
    ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color=CLASS[lab]["color"], ls=CLASS[lab]["ls"], lw=1.2, label=lab)
s_ = res["books"]["energy3: EW signals / EW buckets"].loc[R.REPORT_START:].dropna()
ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color="#222222", lw=1.9, label="All three sub-sectors")
ax.set_yscale("log"); ax.set_yticks([100, 200, 400, 800]); ax.set_yticklabels(["100", "200", "400", "800"]); ax.minorticks_off()
ax.axhline(100, color="#999999", lw=0.6, ls=":")
ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
ax.set_ylabel("Value of USD 100 invested (log scale)")
ax.legend(frameon=False, ncol=4, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_4_value100.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.3: information ratio against portfolio capital (flat 5 bps plus penalty) ----------------
pen = pd.read_csv("Analysis/_report_build/out/penalty_table.csv")
LINES = [("Petroleum", "Petroleum", "#1b4f8a", "-", "o"), ("Gas and Emissions", "Gas and Emissions", "#2e8b7a", "--", "s"),
         ("NGL", "NGL", "#d9822b", "-.", "^"), ("Petroleum + Gas and Emissions", "Petroleum + Gas and Emissions", "#6a3d9a", ":", "D"),
         ("Energy-only portfolio", "All three sub-sectors", "#222222", "-", "o")]
XL = ["5 bps only", "USD 100M", "USD 250M", "USD 500M", "USD 1B"]
fig, ax = plt.subplots(figsize=(6.2, 3.4))
for key, lab, col, ls, mk in LINES:
    y = [float(pen[(pen.portfolio == key) & (pen.case == "flat cost") & (pen.tc_bps == 5)].ir.iloc[0])]
    y += [float(pen[(pen.portfolio == key) & (pen.case != "flat cost") & (pen.capital_m == c) & (pen.p0 == 0.10)].ir.iloc[0]) for c in (100, 250, 500, 1000)]
    ax.plot(range(5), y, color=col, ls=ls, marker=mk, ms=4, lw=1.6 if key == "Energy-only portfolio" else 1.2, label=lab)
ax.axhline(0, color="#777777", lw=0.8)
ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
ax.set_xticks(range(5)); ax.set_xticklabels(XL); ax.set_ylabel("Information ratio")
ax.set_ylim(0, 1.45)
ax.text(1.62, 0.04, "NGL falls below zero", fontsize=7.5, color="#d9822b")
ax.legend(frameon=False, ncol=3, fontsize=7.2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_7_2_capital_v3.png", dpi=300); plt.close(fig)
print("charts written")
