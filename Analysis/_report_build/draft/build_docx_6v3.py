"""Section 6, version 3: same manner as Section 4 v3 (finding-first paragraphs, mechanism, evidence, salient-fact bullets, concise figure references).
-> Risk_Premia_Draft_S6_v3.docx. Run from the repo root (after make_figs46.py):  python -I Analysis/_report_build/draft/build_docx_6v3.py"""
import json
import numpy as np, pandas as pd
import sys
sys.path[:0] = ["Analysis/_report_build/draft"]
from chart_style import plt, CLASS, PERIODS, tint, style_axes
from matplotlib.patches import Patch

D = "Analysis/_report_build/draft"
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
b = met[met.level == "bucket"]
BUCKETS = ["Petroleum", "Gas and Emissions", "NGL"]
T61 = json.load(open(f"{D}/table_6_1.json"))
HD = json.load(open(f"{D}/heads_46.json"))

# ---------------- Figure 6.1: information ratio by bucket and period (hue = bucket, shade = period) ----------------
fig, ax = plt.subplots(figsize=(6.2, 3.2))
w = 0.19
for j, (key, lab, f) in enumerate(PERIODS):
    for i, c in enumerate(BUCKETS):
        v = float(b[(b.name == c) & (b.series == "EW PORT") & (b.window == key)]["ir"].iloc[0])
        ax.bar(i + (j - 1.5) * w, v, w * 0.92, color=tint(CLASS[c]["color"], f),
               edgecolor="#222222" if j == 0 else "none", linewidth=0.8 if j == 0 else 0)
style_axes(ax)
ax.set_xticks(range(3)); ax.set_xticklabels(BUCKETS); ax.set_ylabel("Information ratio"); ax.set_ylim(0, 2.2)
legend = [Patch(facecolor=tint("#555555", f), edgecolor="#222222" if j == 0 else "none", linewidth=0.8 if j == 0 else 0, label=lab) for j, (_, lab, f) in enumerate(PERIODS)]
ax.legend(handles=legend, frameon=False, ncol=4, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_1_ir_periods.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.2: information ratio by signal and bucket (hue and texture = bucket) ----------------
SIG = [("Momentum", "Momentum"), ("Carry", "Carry"), ("CarryMom", "Carry-Momentum"), ("Value", "Value"), ("Skewness", "Skewness"), ("EW PORT", "Five-signal\nportfolio")]
full = b[b.window == "Full 2012-"]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
w = 0.26
for j, c in enumerate(BUCKETS):
    vals = [float(full[(full.name == c) & (full.series == s_)]["ir"].iloc[0]) for s_, _ in SIG]
    ax.bar(np.arange(len(SIG)) + (j - 1) * w, vals, w * 0.92, color=CLASS[c]["color"], hatch=CLASS[c]["hatch"], edgecolor="white", linewidth=0, label=c)
style_axes(ax)
ax.set_xticks(range(len(SIG))); ax.set_xticklabels([l for _, l in SIG], fontsize=8.5); ax.set_ylabel("Information ratio, 2012-2026"); ax.set_ylim(-0.3, 1.4)
ax.legend(frameon=False, ncol=3, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_2_ir_signals.png", dpi=300); plt.close(fig)


# ---------------- Figure 6.3: Gas and Emissions seasonality, mean ln(F1/F2) by calendar month (gas contracts are monthly, so F1-F2 is one month) ----------------
import os, pickle, importlib
sys.path[:0] = ["Analysis/_report_build"]
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
import rb_core as R
GASL = [("energy", "NatGas", "Henry Hub", "#2e8b7a", "-", "o"), ("emissions", "TTF", "TTF", "#1b4f8a", "--", "s"), ("emissions", "UKGas", "UK Gas", "#a0522d", "-.", "^")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
fig, ax = plt.subplots(figsize=(6.2, 3.1))
for a, prod, lab, col, ls, mk in GASL:
    cv = importlib.import_module(a).load_curve(prod)
    sl = (np.log(cv["F1"] / cv["F2"]) * 100).loc["2012-01-01":].dropna()
    m = sl.groupby(sl.index.month).mean()
    ax.plot(range(12), m.values, color=col, ls=ls, marker=mk, ms=3.5, lw=1.4, label=lab)
style_axes(ax)
ax.set_xticks(range(12)); ax.set_xticklabels(MON); ax.set_ylabel("Mean F1/F2 slope (%)")
ax.legend(frameon=False, ncol=3, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_3_gas_seasonality.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.4: value of USD 100 in each bucket and in the portfolio of all three (log scale) ----------------
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
fig, ax = plt.subplots(figsize=(6.2, 3.3))
for k, lab in (("petroleum", "Petroleum"), ("pen", "Gas and Emissions"), ("ngl", "NGL")):
    s_ = res["buckets"][k]["ew"].loc[R.REPORT_START:].dropna()
    ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color=CLASS[lab]["color"], ls=CLASS[lab]["ls"], lw=1.2, label=lab)
s_ = res["books"]["energy3: EW signals / EW buckets"].loc[R.REPORT_START:].dropna()
ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color="#222222", lw=1.9, label="All three buckets")
ax.set_yscale("log"); ax.set_yticks([100, 200, 400, 800]); ax.set_yticklabels(["100", "200", "400", "800"]); ax.minorticks_off()
ax.axhline(100, color="#999999", lw=0.6, ls=":")
ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
ax.set_ylabel("Value of USD 100 invested (log scale)")
ax.legend(frameon=False, ncol=4, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_4_value100.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.5: correlation of the three bucket portfolios ----------------
names = ["Petroleum", "Gas and Emissions", "NGL"]
al, _ = R.align_intersection([res["buckets"][k]["ew"] for k in ("petroleum", "pen", "ngl")])
C = pd.concat(al, axis=1, keys=names).loc[R.REPORT_START:].dropna().corr()
fig, ax = plt.subplots(figsize=(3.9, 3.2))
ax.imshow(C.values, cmap="Blues", vmin=0, vmax=1)
for i in range(3):
    for j in range(3):
        v = C.values[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9, color="white" if v > 0.6 else "#222222")
lab3 = ["Petroleum", "Gas and\nEmissions", "NGL"]
ax.set_xticks(range(3)); ax.set_yticks(range(3)); ax.set_xticklabels(lab3, fontsize=8.5); ax.set_yticklabels(lab3, fontsize=8.5)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(length=0)
fig.tight_layout(); fig.savefig(f"{D}/fig_6_5_corr_buckets.png", dpi=300); plt.close(fig)
C.round(3).to_csv(f"{D}/corr_buckets_6_5.csv")

# ---------------- document ----------------
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, BUL, TABLE, CAP, NOTE, FIG, SRC = g["P"], g["H1"], g["BUL"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S6_v4.docx"
SRC["bogoradngl"] = "Bogorad, M. (n.d.), “Evaluating Trading Real Optionality Between NGLs and Petrochemicals”, unpublished M.S. paper, New York University, which describes NGLs as both energy sources and feedstocks for petrochemical production through fractionation, steam cracking and propane dehydrogenation."

H1("6. Three Energy Buckets")
P("Energy is not one market. Crude oil and refined products, natural gas and carbon allowances, and natural gas liquids are stored, shipped and priced in different ways, and Section 5 gives reason to expect the premium to differ with them. We therefore split energy into three buckets. Petroleum holds WTI, Brent, RBOB, Heating Oil and Gas Oil. Gas and Emissions holds Henry Hub, the two European gas benchmarks TTF and UK Gas, and EUA carbon allowances. NGL holds Ethane, Propane, Butane and Natural Gasoline, hydrocarbons separated from natural gas and crude oil that serve both as fuel and as petrochemical feedstock{fn:bogoradngl}. Naphtha is excluded because its market is too thin. Each bucket is built as in Section 4, and Figure 6.1 reports their information ratios over the full sample and the three sub-periods.", "j", keep=True)
FIG(f"{D}/fig_6_1_ir_periods.png", 6.0)
CAP("Figure 6.1", "Information ratio of the three energy buckets, full sample and sub-periods, before costs")

P(f"*Petroleum earns the steadiest premium.* Its portfolio has an IR of {HD['energy']['Petroleum']:.2f}, is positive in every sub-period and in 12 of the 15 calendar years, and remains profitable, with an IR of 0.76, when its best year, 2020, is excluded. As in the classical energy portfolio, the return comes from the signals that read inventories: Carry-Momentum is the strongest, followed by Momentum and Carry, and Skewness adds a smaller premium (Figure 6.2). Value loses on its own but, being negatively correlated with Momentum and Carry, still improves the portfolio. The premium is real but lumpy: the three best years account for about three quarters of the cumulative return.", "j")
BUL("Gas Oil is the strongest product of the bucket and the strongest after 2022.")
BUL("RBOB earns its premium only from 2017, and Brent has weakened since 2022.")
FIG(f"{D}/fig_6_2_ir_signals.png", 6.2)
CAP("Figure 6.2", "Information ratio by signal and energy bucket, 2012–2026, before costs")

P(f"*Gas and Emissions earns its premium from European gas, and mostly in a single period.* Its IR of {HD['energy']['Gas and Emissions']:.2f} is the lowest of the three buckets, and the years of the European gas crisis, 2021 and 2022, account for 59% of its cumulative return; excluding the best year, 2021, cuts the IR by almost two fifths, to 0.36. The gas curves follow the storage cycle (Figure 6.3). They are backwardated in winter, when gas is withdrawn from storage, and reach their deepest contango in September and October, at the end of the injection season, most of all in UK Gas. EUA, which has no physical storage cycle, sits in a small and almost constant contango throughout the year. Seasonality alone does not produce a premium, however: Henry Hub has one of the strongest seasonal cycles and earns nothing. Carry-Momentum and Carry are the strongest signals of the bucket, Skewness again adds to the portfolio, and Value loses and, unlike in Petroleum and NGL, lowers the performance of the portfolio.", "j")
BUL("TTF is the strongest product and was profitable in 13 of the 15 calendar years; UK Gas tracked it until 2022 and has faded since.")
BUL("Henry Hub and EUA earn no premium.")
FIG(f"{D}/fig_6_3_gas_seasonality.png", 5.8)
CAP("Figure 6.3", "Gas and Emissions: mean slope of the front spread, ln(F1/F2), by calendar month, 2012\u20132026 (positive values are backwardation)")

P(f"*NGL earns the largest premium, and the most evenly.* Its IR of {HD['energy']['NGL']:.2f} is the highest of the three buckets and is positive in every sub-period. It is also the premium that depends least on any one year: excluding the best year, 2020, leaves an IR of 1.18, and the three best years account for only about half of the cumulative return. Momentum, Carry-Momentum and Carry are all strong, while Value and Skewness add little. The curves are consistent with this pattern. After 2016 the Propane and Butane curves were mostly in backwardation, in contango on only 19% and 10% of days in 2017 to 2021, whereas the Ethane curve stayed in contango on about 60% of days.", "j")
BUL("Butane is the strongest product of the study, and Propane is close behind and the most consistent across sub-periods.")
BUL("Natural Gasoline earns its premium through Carry-Momentum and only from 2017; Ethane earns a moderate premium driven by Momentum.")

P("*The three buckets are only partly related.* Petroleum and NGL are moderately correlated, mainly because Natural Gasoline follows crude oil, while Gas and Emissions is only loosely related to either (Figure 6.5). Within the buckets the picture is similar. Petroleum behaves as one bet placed five ways, with WTI and Brent the closest pair; Gas and Emissions is two bets, European gas, where TTF and UK Gas move together, and the rest, since Henry Hub and EUA are almost unrelated to every other product; and in NGL, Propane and Butane move together while Ethane is almost independent of oil. The energy premium as a whole is also close to unrelated to the premia in metals and agriculture.", "j")
FIG(f"{D}/fig_6_5_corr_buckets.png", 3.4)
CAP("Figure 6.5", "Correlation of the daily returns of the three energy bucket portfolios, 2012\u20132026, before costs")

P(f"*Combining the buckets raises the information ratio and lowers volatility* (Figure 6.4 and Table 6.1). The portfolio of all three buckets has the highest IR, {T61['All three buckets'][0]:.2f}, and the lowest volatility, and it remains profitable, with an IR of 1.10, when its best year is excluded. Each bucket supplies a comparable share of its return, about a third from Petroleum, a quarter from Gas and Emissions and two fifths from NGL, so that even the weakest bucket on its own earns its place through its low correlation with the other two. Adding NGL lifts every combination, while the pair without it, Petroleum with Gas and Emissions, is the weakest of the three pairs. NGL is therefore the bucket that contributes most to a combined portfolio. It is also the thinnest market of the three, trading a small fraction of the volume of the oil contracts, and whether its premium survives the cost of trading is the subject of Section 7.", "j")
FIG(f"{D}/fig_6_4_value100.png", 6.0)
CAP("Figure 6.4", "Value of USD 100 invested in each energy bucket and in the portfolio of all three, before costs (log scale)")
CAP("Table 6.1", "Energy buckets and their combinations, before costs, 2012–2026")
rows = [["Portfolio", "Information ratio", "Return, % a year", "Volatility, % a year"]]
for k, v in T61.items():
    rows.append([k, f"{v[0]:.2f}", f"{v[1]:.1f}", f"{v[2]:.1f}"])
TABLE(rows, [2.6, 1.2, 1.4, 1.4], aligns=["l", "c", "c", "c"], size=9)
NOTE("Notes: equal weight across signals, products and buckets; annualised as in Section 3.")

exec(compile(tail, "tail", "exec"), g)
