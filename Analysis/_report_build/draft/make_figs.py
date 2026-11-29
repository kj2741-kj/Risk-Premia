"""Figures and numbers for the draft of Sections 3 and 7 (all read from Analysis/_report_build/out/*.csv and the 0930 pipeline files).
Run from the repo root: python -I Analysis/_report_build/draft/make_figs.py"""
import sys, pickle, json
sys.path[:0] = ["Analysis/_report_build"]
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import rb_core as R
import liquidity_penalty as lp

OUT = "Analysis/_report_build/draft"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
BUCKET_COL = {"Petroleum": "#1f4e79", "Gas and Emissions": "#2e8b7a", "NGL": "#d9822b"}

# ---------------- Figure 7.1: daily traded notional of the 12-month strip, log scale ----------------
pr = pd.read_csv("Analysis/_report_build/out/penalty_products_250m.csv")
pr = pr.sort_values("daily_volume_usd_m")
fig, ax = plt.subplots(figsize=(6.3, 3.6))
ax.barh(pr["product"], pr["daily_volume_usd_m"], color=[BUCKET_COL[b] for b in pr["bucket"]], height=0.65)
ax.set_xscale("log")
ax.set_xlabel("Daily traded notional of the 12-month strip, USD million (log scale)")
ax.axvline(100, color="#999999", lw=0.8, ls=":")
for i, (v, p) in enumerate(zip(pr["daily_volume_usd_m"], pr["product"])):
    ax.text(v * 1.12, i, f"{v:,.0f}", va="center", fontsize=7.5)
ax.set_xlim(10, 400000)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=c, label=b) for b, c in BUCKET_COL.items()], loc="lower right", frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_7_1_volume.png", dpi=300)
plt.close(fig)

# ---------------- Table 7.1 / Figure 7.2: Sharpe by cost layer ----------------
d = pd.read_csv("Analysis/_report_build/out/penalty_table.csv")
ORDER = ["Petroleum", "Gas and Emissions", "NGL", "Petroleum + Gas and Emissions", "Petroleum + NGL", "Gas and Emissions + NGL", "Energy-only portfolio"]
LAB = {"Energy-only portfolio": "All three buckets"}
def get(p, layer):
    if layer == "none":
        r = d[(d.portfolio == p) & (d.case == "flat cost") & (d.tc_bps == 0)]
    elif layer == "flat":
        r = d[(d.portfolio == p) & (d.case == "flat cost") & (d.tc_bps == 5)]
    else:
        r = d[(d.portfolio == p) & (d.case != "flat cost") & (d.capital_m == layer) & (d.p0 == 0.10)]
    assert len(r) == 1, (p, layer)
    return float(r.ir.iloc[0])
LAYERS = ["none", "flat", 100, 250, 500]
LLAB = ["No cost", "5 bps", "5 bps + penalty, USD 100M", "5 bps + penalty, USD 250M", "5 bps + penalty, USD 500M"]
tab = {LAB.get(p, p): [get(p, l) for l in LAYERS] for p in ORDER}
json.dump(tab, open(f"{OUT}/table_7_1.json", "w"))

cols = ["#bdbdbd", "#7f7f7f", "#9ecae1", "#4292c6", "#08519c"]
fig, ax = plt.subplots(figsize=(6.5, 3.7))
n = len(LAYERS); w = 0.15
x = np.arange(len(ORDER))
for j, (l, c) in enumerate(zip(LLAB, cols)):
    vals = [tab[LAB.get(p, p)][j] for p in ORDER]
    clipped = [max(v, 0.0) for v in vals]
    ax.bar(x + (j - (n - 1) / 2) * w, clipped, w, color=c, label=l)
    for xi, v in zip(x + (j - (n - 1) / 2) * w, vals):
        if v <= 0.0:
            ax.text(xi, 0.02, "neg.", rotation=90, ha="center", va="bottom", fontsize=6.5, color="#b3261e")
ax.set_xticks(x)
ax.set_xticklabels([LAB.get(p, p).replace(" + ", "\n+ ").replace("Gas and Emissions", "Gas and\nEmissions") if "+" not in p else p.replace(" + ", "\n+ ") for p in ORDER], fontsize=7.5)
ax.set_ylabel("Sharpe ratio")
ax.set_ylim(0, 1.55)
ax.legend(frameon=False, fontsize=7.2, ncol=2, loc="upper center")
fig.tight_layout()
fig.savefig(f"{OUT}/fig_7_2_sharpe.png", dpi=300)
plt.close(fig)

# ---------------- propane worked example (real day) ----------------
trades, sigs = pickle.load(open(R.OUT / "products_trades.pkl", "rb"))
k = ("ngl", "Propane")
pos = pd.DataFrame(R.pos[k])
S = pos.sum(axis=1)
day = pd.Timestamp("2024-11-08")
sig = float(sigs[k].loc[day])
S_t, S_p = float(S.loc[day]), float(S.shift(1).loc[day])
V = lp.daily_notional_volume()["Propane"]
liq = pd.read_csv("Analysis/Liquidity_Cal2025_results.csv").set_index("product").loc["Propane"]
adv, mult, price = float(liq["adv_strip"]), float(liq["mult"]), float(liq["price_usd_unit"])
assert abs(adv * mult * price - V) / V < 1e-6
res = {}
for C in (500e6, 100e6):
    unit = C / 4 / 5
    u = abs(S_t - S_p)
    Q = u * unit
    P = min(Q / V, 1.0)
    E = max(P - 0.10, 0.0)
    rate = 1.0 * sig * np.sqrt(E)
    res[int(C / 1e6)] = dict(unit=unit, u=u, Q=Q, P=P, E=E, sqrtE=float(np.sqrt(E)), rate=rate, pen=Q * rate, flat=Q * 5 / 2 / 1e4, pen_bps_of_C=Q * rate / C * 1e4, flat_bps_of_C=Q * 5 / 2 / 1e4 / C * 1e4)
ex = dict(day=str(day.date()), sigma=sig, S_prev=S_p, S_now=S_t, V=V, adv=adv, mult=mult, price=price, cases=res,
          positions=R.pos[k].__class__(pos.loc[day]).to_dict() if False else {c: float(pos.loc[day, c]) for c in pos.columns},
          positions_prev={c: float(pos.shift(1).loc[day, c]) for c in pos.columns})
json.dump(ex, open(f"{OUT}/propane_example.json", "w"), indent=1)
print(json.dumps(ex, indent=1))
print(tab)
