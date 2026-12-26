"""Merged Section 4 (our draft + Kartavya's analysis, CQL storytelling style, voice "we", "information ratio") -> Risk_Premia_Draft_S4_merged.docx.
Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_4m.py"""
import json, pickle, sys
sys.path[:0] = ["Analysis/_report_build"]
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import rb_core as R

D = "Analysis/_report_build/draft"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
full = met[met.window == "Full 2012-"]

# ---------------- Figure 4.2 (information ratio label) ----------------
b = full[(full.level == "bucket") & (full.name == "Energy")].set_index("series")["ir"]
order = ["Momentum", "Carry", "CarryMom", "Value", "Skewness", "EW PORT"]
labs = ["Momentum", "Carry", "Carry-\nMomentum", "Value", "Skewness", "Five-signal\nportfolio"]
vals = [float(b[o]) for o in order]
fig, ax = plt.subplots(figsize=(5.6, 3.1))
ax.bar(range(6), [max(v, 0) for v in vals], color=["#9ecae1"] * 5 + ["#1f4e79"], width=0.62)
for i, v in enumerate(vals):
    if v <= 0:
        ax.text(i, 0.02, "neg.", ha="center", va="bottom", fontsize=8, color="#b3261e")
    else:
        ax.text(i, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
ax.set_xticks(range(6)); ax.set_xticklabels(labs, fontsize=8); ax.set_ylabel("Information ratio"); ax.set_ylim(0, 1.05)
fig.tight_layout(); fig.savefig(f"{D}/fig_4_2_energy_signals_ir.png", dpi=300); plt.close(fig)

# ---------------- Figure 4.3: contribution to the four-asset-class portfolio ----------------
ews = {k: res["buckets"][k]["ew"] for k in R.CLASSICAL}
al, idx = R.align_intersection(list(ews.values()))
df = pd.concat(al, axis=1, keys=list(ews)).loc[R.REPORT_START:]
c = (df * 0.25).sum(); share = (c / c.sum() * 100)
vals = [float(share[k]) for k in R.CLASSICAL]
fig, ax = plt.subplots(figsize=(5.4, 3.0))
ax.bar(range(4), vals, color=["#1f4e79", "#7f7f7f", "#c9a227", "#5b8c3a"], width=0.6)
ax.axhline(0, color="black", lw=0.8)
for i, v in enumerate(vals):
    if v > 0:
        ax.text(i, v + 3, f"{v:.0f}%", ha="center", va="bottom", fontsize=8.5)
    else:
        ax.text(i, v - 3, "subtracts", ha="center", va="top", fontsize=8, color="#b3261e")
ax.set_xticks(range(4)); ax.set_xticklabels(["Energy", "Base Metals", "Precious Metals", "Agriculture"], fontsize=8.5)
ax.set_ylabel("Share of the portfolio's cumulative return (%)"); ax.set_ylim(-45, 150)
fig.tight_layout(); fig.savefig(f"{D}/fig_4_3_contribution.png", dpi=300); plt.close(fig)
HD = json.load(open(f"{D}/heads_46.json"))

# ---------------- document ----------------
src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, TABLE, CAP, NOTE, FIG, doc = g["P"], g["H1"], g["H2"], g["BUL"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["doc"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S4_merged.docx"

H1("4. The Classical Portfolio: Where Do the Signals Pay?")
P("A conventional commodity allocation spreads money across four groups: energy, base metals, precious metals and agriculture. If risk premia were a general feature of commodity futures, a rules-based investor should find them in all four. We therefore apply the same five signals, with the same rules and equal weights, to each group, and we ask one question: where do they pay? Figure 4.1 gives the first answer. USD 100 invested in the energy portfolio in 2012 grows to roughly USD 400. The same amount in base metals ends about where it started, and in precious metals and agriculture it ends below.", "j")
FIG(f"{D}/fig_4_1_classes.png", 6.2)
CAP("Figure 4.1", "Value of USD 100 invested in each classical asset class, five-signal equal-weight portfolios, before costs")
P("Only the energy line leaves the starting line, and it does so in two bursts rather than a steady climb. We measure performance throughout with the information ratio (IR), the annualised return divided by the annualised volatility, and we start with energy.", "j")

H2("Energy: the signals that read inventories pay")
P(f"Energy earns an IR of {HD['energy']['Energy']:.2f}, and we find it positive in each of the three sub-periods (2012 to 2016, 2017 to 2021 and 2022 to 2026). The gains do not arrive evenly: most came in 2020 to 2022 and again in 2026, with flat years in between. The return comes from three signals, Carry-Momentum, Momentum and Carry (Figure 4.2), and each is profitable in all five contracts. They are three ways of reading the same thing. Carry reads the shape of the futures curve, Carry-Momentum reads how that shape is changing, and Momentum reads the price trend that follows when inventories build or run down. Because they read the same thing, they move together, and Momentum and Carry behave almost like a single position.", "j")
P("Value is the odd one out. It bets that prices return to their five-year average, and in energy it loses in four of the five contracts: when supply and demand react slowly, prices can stay far from any estimate of fair value for years. Value does not perform on its own, but it moves against Momentum and Carry, and we find that the five-signal portfolio does better with it than without it. Skewness adds a smaller premium in the four oil contracts, and only after 2016.", "j")
FIG(f"{D}/fig_4_2_energy_signals_ir.png", 5.2)
CAP("Figure 4.2", "Energy: information ratio by signal and for the five-signal portfolio, before costs (“neg.”: below zero)")
P("Read from left to right, the three curve and trend signals each earn a solid IR, Skewness a small one and Value none. The portfolio matches the best signal, Carry-Momentum, in IR but with less than half of its volatility, which is the benefit of holding all five.", "j")
P("The premium is not the story of one contract. WTI, Brent, Heating Oil and RBOB each contribute between a fifth and a third of the bucket's return, and each remains profitable when its best calendar year, 2020 in every case, is taken out. The exception is Henry Hub. US natural gas was in contango, a curve that slopes upwards, on about 70% of days, whereas the oil curves were in contango on only between a fifth and about a third of days. Henry Hub's Carry and Carry-Momentum earn almost everything on the short side, its Skewness signal loses, and the product nets to no premium.", "j")

H2("Base metals: one signal works, for the opposite reason")
P("Base metals earn a premium from one signal only, and it is the one that fails in energy. Value is profitable in all four metals, and in three of them it remains clearly profitable once the best year is removed. One plausible reading, which we have not tested, is that supply responds to price more readily in industrial metals than in oil: high prices bring idle capacity and scrap back to the market, low prices push high-cost producers to cut output, and prices that stray far from their average tend to return. The same behaviour works against Momentum, which loses in three of the four metals. Carry and Carry-Momentum add little, because the LME curves sat in contango on most days, 88% for aluminium and 85% for lead, and so seldom signalled scarcity. With one signal in five earning a premium, equal weighting dilutes Value, and the portfolio ends close to zero.", "j")

H2("Precious metals and agriculture: curves with little to say")
P("We find no premium in precious metals or agriculture. Momentum and Value lose in most products of both groups, and no signal pays consistently across products. For precious metals, our reading is that the curve carries little information about physical scarcity: gold and silver were in contango on essentially every day, as one would expect of metals held largely as financial assets, whose curves reflect the cost of financing the stock. For agriculture, prices follow the weather and the crop cycle, and a shortage is often repaired by the next harvest, which denies Momentum and Carry the persistence they need. Only Skewness earns something in both groups, and in precious metals that gain disappears once each metal's best year is removed.", "j")
BUL("*Gold* lost money on most signals in 2017 to 2021 and earned in 2022 to 2026, when its price nearly doubled: a result that reflects one rally, not a premium.")
BUL("*Palladium* is the weakest precious metal, and its Momentum has negative performance in every sub-period.")
BUL("*Live Cattle* is the weakest of the 19 products, with negative performance in every sub-period.")
BUL("*Coffee* is the only agricultural product in which Momentum, Carry and Carry-Momentum are all profitable, and each of the three is small.")
CAP("Table 4.1", "Where the signals work, by asset class")
TABLE([
    ["Asset class", "Premium?", "What works", "What does not"],
    ["Energy", "Yes", "Carry-Momentum, Momentum, Carry; Skewness (smaller)", "Value on its own; Henry Hub"],
    ["Base Metals", "Almost none", "Value (all four metals)", "Momentum (three of four); Carry and Carry-Momentum add little"],
    ["Precious Metals", "No", "Skewness (small, one rally)", "Momentum and Carry-Momentum; Palladium weakest"],
    ["Agriculture", "No", "Skewness (Corn, Soybean, Wheat)", "Carry, Carry-Momentum, Value; Live Cattle in every sub-period"],
], [1.2, 0.9, 2.2, 2.2], size=9)

H2("Diversification lowers the noise, not the dependence on Energy")
P(f"Because the four portfolios are almost uncorrelated, combining them cuts volatility to about a third of Energy's. The IR, however, falls to {HD['classical']:.2f}, about half of Energy's, and Figure 4.3 shows why. Energy supplies more than the whole of the combined portfolio's cumulative return, while precious metals and agriculture subtract from it. What the four-asset-class portfolio earns is, in effect, an energy premium. Diversification lowers the noise of a portfolio, but it cannot add a signal that is not there.", "j")
FIG(f"{D}/fig_4_3_contribution.png", 4.8)
CAP("Figure 4.3", "Contribution of each asset class to the cumulative return of the equal-weight four-asset-class portfolio")
P("This leaves a question that Figure 4.1 cannot answer. Oil, gas and their products pay, while metals and crops do not, although we applied the same rules to all of them. What is different about energy? In Section 5 we look for the answer in how each market stores its goods.", "j")

exec(compile(tail, "tail", "exec"), g)
