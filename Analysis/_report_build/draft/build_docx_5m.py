"""Section 5 in the CQL storytelling style (voice "we") with one data figure -> Risk_Premia_Draft_S5_cql.docx.
Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_5m.py"""
import json, sys, os, importlib
sys.path[:0] = ["Analysis/_report_build"]
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import rb_core as R

D = "Analysis/_report_build/draft"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

# ---------------- Figure 5.1: share of days in contango, about a year out ----------------
LONG = {"precious": {"Gold": "F7", "Silver": "F6", "Platinum": "F5", "Palladium": "F5"}, "agri": {"Corn": "F6", "Wheat": "F6", "Soybean": "F7", "LiveCattle": "F7", "Sugar": "F6", "Coffee": "F6"}}
GROUPS = [("Energy", "#1f4e79", R.REPORT["c_energy"][1]), ("Base Metals", "#7f7f7f", R.REPORT["c_metals"][1]),
          ("Precious Metals", "#c9a227", R.REPORT["c_precious"][1]), ("Agriculture", "#5b8c3a", R.REPORT["c_agri"][1])]
rows = []
for gname, col, members in GROUPS:
    for a, p in members:
        cfg = importlib.import_module(a)
        c = cfg.load_curve(p)
        far = "F13" if a in ("metals", "energy") else LONG["agri" if a in ("agri", "softs") else a][p]
        s = ((c["F1"] - c[far]) / c["F1"]).loc[R.REPORT_START:].dropna()
        rows.append((gname, R.LABEL.get(p, p), float((s < 0).mean() * 100), col))
json.dump([(r[0], r[1], r[2]) for r in rows], open(f"{D}/contango_share.json", "w"))
fig, ax = plt.subplots(figsize=(6.4, 3.5))
x = np.arange(len(rows))
ax.bar(x, [r[2] for r in rows], color=[r[3] for r in rows], width=0.7)
for i, r in enumerate(rows):
    ax.text(i, r[2] + 1.5, f"{r[2]:.0f}", ha="center", va="bottom", fontsize=7)
ax.axhline(50, color="#888888", lw=0.7, ls=":")
ax.set_xticks(x); ax.set_xticklabels([r[1].replace("Heating Oil", "Heating\nOil").replace("Henry Hub", "Henry\nHub").replace("Live Cattle", "Live\nCattle").replace("Aluminium", "Alumin-\nium").replace("Platinum", "Plati-\nnum").replace("Palladium", "Palla-\ndium").replace("Soybean", "Soy-\nbean").replace("Coffee", "Cof-\nfee").replace("Copper", "Cop-\nper") for r in rows], fontsize=6.6)
ax.set_ylabel("Share of days in contango (%)"); ax.set_ylim(0, 112)
ax.legend(handles=[Patch(color=c, label=n) for n, c, _ in GROUPS], frameon=False, ncol=4, loc="upper center", fontsize=7.5, bbox_to_anchor=(0.5, 1.08))
fig.tight_layout(); fig.savefig(f"{D}/fig_5_1_contango.png", dpi=300); plt.close(fig)

# ---------------- document ----------------
src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, CAP, NOTE, FIG, doc, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["CAP"], g["NOTE"], g["FIG"], g["doc"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S5_cql.docx"
SRC["storagefive"] = "Kaldor (1939), Working (1949) and Brennan (1958), cited in Section 2. Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013), “The Fundamentals of Commodity Futures Returns”, *Review of Finance* 17(1), 35–105, show that the convenience yield is a decreasing, nonlinear function of inventories and that the futures basis and past returns reflect the state of inventories."
SRC["cqlstorage"] = "Bouchouev, I. (2026), “An Introduction to the Theory of Storage”, CQL Working Paper No. 3, Carnegie Mellon University Commodities Quant Lab, November 2026, pp. 3–4. The terms “stock-out” and “tank tops” are his."
SRC["cqlshort"] = "Bouchouev (2026), pp. 3–4, cited above."
SRC["vbmomentum"] = "Bouchouev, I. (2023), *Virtual Barrels: Quantitative Trading in the Oil Market*, Springer, pp. 87–88 on momentum and pp. 97–98 on carry; on Value (p. 83) he argues that betting on mean reversion in oil futures is not viable because of the headwind of negative carry."
SRC["vbprofit"] = "Bouchouev (2023), p. 86."

H1("5. Why Energy? Inventories Decide Whether the Curve Has Anything to Say")
P("Section 4 left us with a puzzle. We applied the same rules to oil, gas, metals and crops, and only energy paid. To see why, picture a market for any good that can be put in a warehouse. The warehouse is a shock absorber. When more of the good arrives than is needed, the surplus goes on the shelf; when less arrives, stock is drawn down. As long as the warehouse has room and stock, the price today and the price for delivery in a year differ by little more than the cost of storing the good and the interest on the money tied up. The futures curve then has little to say. When the shelves are nearly empty or nearly full, the shock absorber stops working, and the curve starts to carry information.", "j")

H2("What the theory of storage says")
P("This is the theory of storage{fn:storagefive}. When stocks are scarce, holding the physical good is valuable, so nearby contracts trade above deferred ones, a shape known as backwardation. When stocks are ample, storage and financing costs dominate, and the curve slopes upwards, a shape known as contango. In the extremes the theory has names. A stock-out is a market whose shelves are empty and whose price can rise without limit; tank tops are a market whose storage is full and whose price can collapse{fn:cqlstorage}.", "j")
P("Each of our signals reads a different part of this picture. Carry reads the state of inventories through the shape of the curve. Carry-Momentum reads how that state is changing. Momentum reads the price trend that follows when supply and demand are slow to adjust, so that a build or a draw in inventories tends to continue. If the theory is right, the signals should pay where inventories matter most.", "j")

H2("Where the warehouse matters most")
P("Inventories matter most where storage is costly or limited. Metals and agricultural goods are easier to store than energy products, so early research on storage concentrated on stock-outs, whereas in energy limited storage capacity also makes inventories hard to carry when supply is excessive{fn:cqlshort}. Supply and demand in energy also adjust slowly, so that imbalances persist in inventories and then in prices{fn:vbmomentum}. We cannot observe inventories in our data, but we can observe the curve, and Figure 5.1 shows how often it slopes upwards, measured between the nearest contract and the contract about a year out.", "j")
FIG(f"{D}/fig_5_1_contango.png", 6.3)
CAP("Figure 5.1", "Share of days in contango (nearest contract below the contract about a year out), 2012 to 2026, by product")
P("The picture is consistent with the theory, with two exceptions. The oil products spent most of their days in backwardation, in contango on only between a fifth and about a third of days, which is what a market whose stocks run short from time to time looks like. Gold, silver and platinum, at the other extreme, were in contango on essentially every day: for metals held largely as financial assets the curve mostly prices the cost of financing the stock, not the scarcity of the metal. The industrial metals sit in between, closer to the precious metals than to oil.", "j")
P("The exceptions matter as much as the rule. Henry Hub is an energy contract, yet its curve was in contango on about 70% of days, and it is the one energy contract in Section 4 that earns no premium. Soybean and Live Cattle go the other way: their curves switch between contango and backwardation about half the time, and they earn nothing. For crops a plausible reading is that backwardation reflects the harvest cycle, which repairs a shortage within a season, instead of a lasting imbalance. Figure 5.1 is therefore a pattern, not a proof.", "j")

H2("What practitioners see")
P("Practitioners report the same pattern. In a diversified commodity risk premia portfolio the largest part of the profit is typically generated by energy, and the other sectors mainly diversify{fn:vbprofit}. Our results in Section 4 agree. They also agree with a smaller detail: Value, which bets on a return to a long-run price, does not perform on its own in energy, where prices can stay away from any estimate of fair value for a long time and the curve works against the bet.", "j")

H2("What this does and does not show")
P("We have not tested the theory. We do not measure inventories, and storage is an explanation that fits the pattern of our results, not a variable that we estimate. The curve evidence in Figure 5.1 supports the explanation without proving it, and the crops show that the shape of the curve alone is not enough. What the explanation does give us is a prediction that we can check inside energy. If storage costs, capacity and seasonality differ across crude oil and refined products, natural gas, carbon allowances and natural gas liquids, then the strength of the premium should differ too. In Section 6 we split energy into three buckets, Petroleum, Gas and Emissions, and NGL, and ask where the premium is strongest.", "j")

exec(compile(tail, "tail", "exec"), g)
