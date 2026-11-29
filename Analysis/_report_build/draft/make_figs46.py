"""Figures and tables for Sections 4 and 6 (zero cost, 0930 basis, equal weight). Run from the repo root: python -I Analysis/_report_build/draft/make_figs46.py"""
import sys, pickle, json
sys.path[:0] = ["Analysis/_report_build"]
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import rb_core as R

D = "Analysis/_report_build/draft"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
full = met[met.window == "Full 2012-"]

def eq100(s):
    s = s.loc[R.REPORT_START:].dropna()
    return 100 * np.exp(s.cumsum())

CLS = {"c_energy": ("Energy", "#1f4e79"), "c_metals": ("Base Metals", "#7f7f7f"), "c_precious": ("Precious Metals", "#c9a227"), "c_agri": ("Agriculture", "#5b8c3a")}
BUCK = {"petroleum": ("Petroleum", "#1f4e79"), "pen": ("Gas and Emissions", "#2e8b7a"), "ngl": ("NGL", "#d9822b")}

# ---------------- Figure 4.1 ----------------
fig, ax = plt.subplots(figsize=(6.3, 3.4))
for k, (nm, c) in CLS.items():
    s = eq100(res["buckets"][k]["ew"]); ax.plot(s.index, s.values, color=c, lw=1.5 if k == "c_energy" else 1.1, label=nm)
ax.axhline(100, color="#999999", lw=0.6, ls=":")
ax.set_ylabel("Value of USD 100 invested"); ax.legend(frameon=False, ncol=4, loc="upper left", fontsize=8)
fig.tight_layout(); fig.savefig(f"{D}/fig_4_1_classes.png", dpi=300); plt.close(fig)

# ---------------- Figure 4.2: Energy by signal ----------------
b = full[(full.level == "bucket") & (full.name == "Energy")].set_index("series")["ir"]
order = ["Momentum", "Carry", "CarryMom", "Value", "Skewness", "EW PORT"]
labs = ["Momentum", "Carry", "Carry-\nMomentum", "Value", "Skewness", "Five-signal\nportfolio"]
vals = [float(b[o]) for o in order]
fig, ax = plt.subplots(figsize=(5.6, 3.1))
cols = ["#9ecae1"] * 5 + ["#1f4e79"]
ax.bar(range(6), [max(v, 0) for v in vals], color=cols, width=0.62)
for i, v in enumerate(vals):
    if v <= 0:
        ax.text(i, 0.02, "neg.", ha="center", va="bottom", fontsize=8, color="#b3261e")
    else:
        ax.text(i, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
ax.set_xticks(range(6)); ax.set_xticklabels(labs, fontsize=8); ax.set_ylabel("Sharpe ratio"); ax.set_ylim(0, 1.05)
fig.tight_layout(); fig.savefig(f"{D}/fig_4_2_energy_signals.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.1: energy buckets and the combined portfolio ----------------
fig, ax = plt.subplots(figsize=(6.3, 3.4))
for k, (nm, c) in BUCK.items():
    s = eq100(res["buckets"][k]["ew"]); ax.plot(s.index, s.values, color=c, lw=1.2, label=nm)
s = eq100(res["books"]["energy3: EW signals / EW buckets"]); ax.plot(s.index, s.values, color="black", lw=1.6, ls="--", label="All three buckets")
ax.set_ylabel("Value of USD 100 invested"); ax.legend(frameon=False, ncol=4, loc="upper left", fontsize=8)
fig.tight_layout(); fig.savefig(f"{D}/fig_6_1_buckets.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.2: correlation heat map of the 13 energy products ----------------
cols, grp = {}, {}
for k in BUCK:
    for m in R.REPORT[k][1]:
        nm = R.LABEL.get(m[1], m[1]); cols[nm] = res["products"][m]["ew"].loc[R.REPORT_START:]; grp[nm] = BUCK[k][0]
C = pd.concat(cols, axis=1).corr(min_periods=250)
names = list(C.columns)
fig, ax = plt.subplots(figsize=(6.4, 5.4))
im = ax.imshow(C.values, cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(len(names))); ax.set_yticks(range(len(names)))
ax.set_xticklabels(names, rotation=60, ha="right", fontsize=7.5); ax.set_yticklabels(names, fontsize=7.5)
for i in range(len(names)):
    for j in range(len(names)):
        v = C.values[i, j]
        ax.text(j, i, f"{v:.2f}" if v >= 0 else "0.00", ha="center", va="center", fontsize=5.8, color="white" if v > 0.55 else "#222222")
for edge in (4.5, 8.5):
    ax.axhline(edge, color="black", lw=0.8); ax.axvline(edge, color="black", lw=0.8)
for sp in ax.spines.values():
    sp.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02); cb.ax.tick_params(labelsize=7)
fig.tight_layout(); fig.savefig(f"{D}/fig_6_2_corr.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.3: Sharpe by product ----------------
rows = []
for k, (bn, c) in BUCK.items():
    for m in R.REPORT[k][1]:
        nm = R.LABEL.get(m[1], m[1])
        v = float(full[(full.level == "product") & (full.name == nm) & (full.series == "EW PORT")]["ir"].iloc[0])
        rows.append((bn, nm, v, c))
fig, ax = plt.subplots(figsize=(6.5, 3.3))
x = np.arange(len(rows))
ax.bar(x, [max(r[2], 0) for r in rows], color=[r[3] for r in rows], width=0.7)
for i, r in enumerate(rows):
    if r[2] <= 0:
        ax.text(i, 0.02, "neg.", ha="center", va="bottom", fontsize=7.5, color="#b3261e")
    else:
        ax.text(i, r[2] + 0.02, f"{r[2]:.2f}", ha="center", va="bottom", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels([r[1].replace("Natural Gasoline", "Natural\nGasoline").replace("Heating Oil", "Heating\nOil").replace("Henry Hub", "Henry\nHub") for r in rows], fontsize=7.2)
ax.set_ylabel("Sharpe ratio"); ax.set_ylim(0, 1.4)
ax.legend(handles=[Patch(color=c, label=b) for b, (b, c) in {k: v for k, v in BUCK.items()}.items()], frameon=False, ncol=3, loc="upper right", fontsize=8)
fig.tight_layout(); fig.savefig(f"{D}/fig_6_3_products.png", dpi=300); plt.close(fig)

# ---------------- tables (numbers read back by build) ----------------
d = pd.read_csv("Analysis/_report_build/out/penalty_table.csv")
order = ["Petroleum", "Gas and Emissions", "NGL", "Petroleum + Gas and Emissions", "Petroleum + NGL", "Gas and Emissions + NGL", "Energy-only portfolio"]
t61 = {}
for p in order:
    r = d[(d.portfolio == p) & (d.case == "flat cost") & (d.tc_bps == 0)].iloc[0]
    t61[p.replace("Energy-only portfolio", "All three buckets")] = [float(r.ir), float(r.ret), float(r.vol)]
json.dump(t61, open(f"{D}/table_6_1.json", "w"))
# headline numbers
book = full[(full.level == "book")].set_index("name")["ir"]
heads = dict(classical=float(book["classical: EW signals / EW buckets"]),
             energy={k: float(full[(full.level == "bucket") & (full.name == k) & (full.series == "EW PORT")]["ir"].iloc[0]) for k in ["Energy", "Base Metals", "Precious Metals", "Agriculture", "Petroleum", "Gas and Emissions", "NGL"]})
json.dump(heads, open(f"{D}/heads_46.json", "w"), indent=1)
print(json.dumps(heads, indent=1)); print(t61)
print(C.round(2).to_string())
