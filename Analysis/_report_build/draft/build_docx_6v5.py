"""Section 6, version 5 (2026-11-29): numbered subsections 6.1-6.6 and one storyline (storage economics) drawn from our v4 and
Kartavya's updated Section 5 (Risk_Premia_Section5.docx, his Section 5 = our Section 6). Kartavya's claims used here are checked on our
zero-cost data in Analysis/_report_build/check/check_s6_k.py (-> check_s6_k.json).
-> Risk_Premia_Draft_S6_v5.docx (v4 is left untouched). Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_6v5.py
Reuses figures 6.1, 6.2 (build_docx_6v3.py) and the value-of-USD-100 and correlation charts; builds two new charts."""
import json, os, sys, pickle, importlib
import numpy as np, pandas as pd
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["Analysis/_report_build/draft", "Analysis/_report_build", "research", "research/configs", "scripts", "scripts/final_dashboard"]
from chart_style import plt, CLASS, tint, style_axes
from matplotlib.patches import Patch
import rb_core as R

D = "Analysis/_report_build/draft"
T61 = json.load(open(f"{D}/table_6_1.json"))
HD = json.load(open(f"{D}/heads_46.json"))
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
SIGS = [("Momentum", "Momentum"), ("Carry", "Carry"), ("CarryMom", "Carry-Momentum"), ("Value", "Value"), ("Skewness", "Skewness")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# ---------------- Figure 6.3: Petroleum, annualised log return by state of the curve (F1 vs F13), mean over the five products ----------------
st_rows = []
for m in R.REPORT["petroleum"][1]:
    cv = importlib.import_module(m[0]).load_curve(m[1])
    state = np.log(cv["F1"] / cv["F13"])
    for s, _ in SIGS:
        r = res["products"][m]["styles"][s].loc[R.REPORT_START:]
        z = state.reindex(r.index)
        st_rows.append(dict(p=m[1], s=s, back=r[z > 0].mean() * 25200, cont=r[z < 0].mean() * 25200))
st = pd.DataFrame(st_rows).groupby("s")[["back", "cont"]].mean().reindex([s for s, _ in SIGS])
st.round(1).to_csv(f"{D}/fig_6_3_curve_state.csv")
col = CLASS["Petroleum"]["color"]
fig, ax = plt.subplots(figsize=(6.2, 3.1))
x = np.arange(len(SIGS)); w = 0.36
ax.bar(x - w / 2, st.back.values, w * 0.92, color=tint(col, 0.40), label="Backwardation days")
ax.bar(x + w / 2, st.cont.values, w * 0.92, color=col, label="Contango days")
style_axes(ax)
ax.set_xticks(x); ax.set_xticklabels([l for _, l in SIGS]); ax.set_ylabel("Annualised log return (%)")
ax.legend(frameon=False, ncol=2, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_3_curve_state.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.4: the storage cycle, gas (ln F1/F2) and NGL (ln F2/F4), mean by calendar month ----------------
GAS = [("energy", "NatGas", "Henry Hub", "#2e8b7a", "-", "o"), ("emissions", "TTF", "TTF", "#1b4f8a", "--", "s"), ("emissions", "UKGas", "UK Gas", "#a0522d", "-.", "^")]
NGLS = [("ngl", "Ethane", "Ethane", "#2e8b7a", "-", "o"), ("ngl", "Propane", "Propane", "#d9822b", "--", "s"), ("ngl", "Butane", "Butane", "#1b4f8a", "-.", "^"), ("mmb", "NatGasoline", "Natural Gasoline", "#7a7a7a", ":", "D")]
fig, axs = plt.subplots(2, 1, figsize=(6.2, 5.4), sharex=True)
seas = {}
for ax, lst, (a_, b_), ttl in ((axs[0], GAS, ("F1", "F2"), "Gas: mean ln(F1/F2), %"), (axs[1], NGLS, ("F2", "F4"), "NGL: mean ln(F2/F4), %")):
    for a, prod, lab, c, ls, mk in lst:
        cv = importlib.import_module(a).load_curve(prod)
        sl = (np.log(cv[a_] / cv[b_]) * 100).loc[R.REPORT_START:].dropna()
        mth = sl.groupby(sl.index.month).mean()
        seas[lab] = mth.round(1).tolist()
        ax.plot(range(12), mth.values, color=c, ls=ls, marker=mk, ms=3.5, lw=1.4, label=lab)
    style_axes(ax)
    ax.set_ylabel(ttl)
    ax.legend(frameon=False, ncol=4, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
axs[1].set_xticks(range(12)); axs[1].set_xticklabels(MON)
fig.tight_layout(); fig.savefig(f"{D}/fig_6_4_storage_cycle.png", dpi=300); plt.close(fig)
json.dump(seas, open(f"{D}/fig_6_4_storage_cycle.json", "w"), indent=1)

# ---------------- document ----------------
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, TABLE, CAP, NOTE, FIG, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S6_v5.docx"
SRC["bogoradngl"] = "Bogorad, M. (n.d.), “Evaluating Trading Real Optionality Between NGLs and Petrochemicals”, unpublished M.S. paper, New York University, which describes NGLs as both energy sources and feedstocks for petrochemical production through fractionation, steam cracking and propane dehydrogenation."
IRP, IRG, IRN = HD['energy']['Petroleum'], HD['energy']['Gas and Emissions'], HD['energy']['NGL']

H1("6. Three Energy Buckets")
P("Section 5 traced the energy premium to storage: the signals pay where inventories are costly to hold and the futures curve reports their state. Energy, however, is not one storage market. Crude oil and refined products are held in tanks and shipped worldwide; natural gas is injected into regional storage in summer and withdrawn in winter; and natural gas liquids are produced with gas and oil but stored and sold much like refined products, as fuel and as petrochemical feedstock{fn:bogoradngl}. If the premium originates in storage, it should differ across these markets with their storage economics. We test this by splitting energy into three buckets. Petroleum holds WTI, Brent, RBOB, Heating Oil and Gas Oil; Gas and Emissions holds Henry Hub, the European gas benchmarks TTF and UK Gas, and EUA carbon allowances; and NGL holds Ethane, Propane, Butane and Natural Gasoline. Naphtha is excluded, as it is a refinery and petrochemical feedstock rather than a natural gas liquid and its market is too thin to trade. Each bucket is built as in Section 4, and all results in this section are before costs.", "j")
P(f"*The premium is present in all three buckets but differs in size and in reliability* (Figure 6.1). NGL earns the largest premium, with an IR of {IRN:.2f}, Petroleum a slightly smaller one, and Gas and Emissions the smallest, and all three are positive in every sub-period. The same signals carry the premium throughout. Momentum, Carry and Carry-Momentum, the three readings of inventories, are profitable in every bucket, Skewness adds a smaller premium, and Value earns little or nothing (Figure 6.2). What differs is the storage market beneath the signals.", "j")
FIG(f"{D}/fig_6_1_ir_periods_v5.png", 6.0)
CAP("Figure 6.1", "Information ratio of the three energy buckets, full sample and sub-periods, before costs")
FIG(f"{D}/fig_6_2_ir_signals.png", 6.2)
CAP("Figure 6.2", "Information ratio by signal and energy bucket, 2012–2026, before costs")

# ---- 6.1 ----
H2("6.1 Petroleum")
P(f"*Petroleum earns a steady premium, and earns most of it when the market is oversupplied.* Crude oil and its products are stored in tanks and traded worldwide, so a surplus in one region can be absorbed by storage, at a cost that the futures curve displays as contango. The Petroleum portfolio has an IR of {IRP:.2f}, is positive in 12 of the 15 calendar years and remains profitable without its best year, 2020. Every product contributes, each supplying between a seventh and a quarter of the bucket's return, yet the premium is earned unevenly over time: the three best years account for about three quarters of the cumulative return.", "j")
P("*The storage signals earn several times more on contango days than on backwardation days* (Figure 6.3), although the petroleum curves were in contango on only a fifth to a third of the days in the sample. Contango marks a market in which inventories are building and their holders sell futures to hedge them. On those days the three storage signals are more often short than long, which is consistent with a premium paid by inventory hedgers to the traders who take the other side. Value is the mirror image: it earns a little in backwardation and loses heavily in contango, because it buys into markets that keep falling. It still improves the portfolio, as it moves against Momentum and Carry. Skewness, which reads the shape of the return distribution rather than the curve, earns its premium in backwardation instead.", "j")
FIG(f"{D}/fig_6_3_curve_state.png", 6.0)
CAP("Figure 6.3", "Petroleum: annualised log return of each signal on backwardation and contango days (F1 against F13), mean of the five products, 2012–2026, before costs")
BUL("Gas Oil has the strongest five-signal portfolio of the bucket, and WTI Carry-Momentum is its strongest single strategy.")
BUL("In the refined products, RBOB, Heating Oil and Gas Oil, the storage signals earn mainly on long positions; in crude oil they earn on both sides of the market.")
BUL("Seasonality belongs to the refined products: the RBOB curve moves from contango in winter to backwardation in summer, while the crude curves show little seasonal pattern.")

# ---- 6.2 ----
H2("6.2 Gas and Emissions")
P(f"*Gas and Emissions earns the smallest premium, and earns it in Europe and mostly in a single episode.* Natural gas is injected into regional storage in summer and withdrawn in winter, and the gas curves follow that cycle (Figure 6.4, upper panel). The front spread is backwardated in winter and reaches its deepest contango in September and October, at the end of the injection season, most of all in UK Gas. The bucket has an IR of {IRG:.2f}, the lowest of the three, and TTF and UK Gas generate nearly all of its return. The years of the European gas crisis, 2021 and 2022, account for 59% of the cumulative return, so the gas premium depends far more on one episode than the oil premium does.", "j")
P("*A storage cycle alone does not produce a premium.* Henry Hub has one of the strongest seasonal cycles in the data and earns nothing, and its Carry and Carry-Momentum, like every signal in UK Gas, make money only on short positions. The European advantage rests on the curve signals in TTF and on Momentum and Skewness in both European markets; TTF and UK Gas are the only products of the study in which Skewness is profitable in every sub-period. EUA, a carbon allowance with no physical storage cycle, sits in a small and almost constant contango throughout the year and earns no premium. Value loses here as well and, unlike in Petroleum and NGL, lowers the performance of the portfolio.", "j")
BUL("TTF is the strongest product and was profitable in 13 of the 15 calendar years; UK Gas tracked it until 2022 and has faded since.")
BUL("Without its best year, 2021, the IR of the bucket falls to 0.36, against 0.76 for Petroleum and 1.18 for NGL without theirs.")

# ---- 6.3 ----
H2("6.3 Natural Gas Liquids")
P(f"*NGL earns the largest and most evenly spread premium, and its products have the clearest storage cycle.* Natural gas liquids sit between the two other markets. Ethane is priced with natural gas and Natural Gasoline with crude oil, while Propane and Butane, used for heating and as petrochemical feedstock, are built up in summer and drawn from storage in winter. Their curves follow that cycle closely, backwardated in winter and in contango in summer; Ethane follows a weaker version of it, and Natural Gasoline hardly moves with the season (Figure 6.4, lower panel). The NGL portfolio has an IR of {IRN:.2f}, the highest of the three buckets, and depends least on any single year: without its best year the IR is still 1.18, and the three best years account for only about half of the cumulative return.", "j")
FIG(f"{D}/fig_6_4_storage_cycle.png", 5.8)
CAP("Figure 6.4", "The storage cycle: mean slope of the front of the curve by calendar month, 2012–2026; gas ln(F1/F2), NGL ln(F2/F4), where F2 is the first tradable NGL swap (positive values are backwardation)")
P("*Carry earns most where the storage cycle is clearest.* Momentum, Carry and Carry-Momentum are profitable in all four products, and Carry is strongest in Propane and Butane, the two products with the most pronounced seasonal cycle, which is the pattern the theory of storage predicts. The products also inherit the behaviour of the markets that price them. Ethane's Carry and Carry-Momentum make money only on short positions, as in Henry Hub; in Natural Gasoline, which follows crude oil, Carry-Momentum is the only strong signal; and Butane earns mainly on long positions.", "j")
BUL("Butane has the strongest five-signal portfolio of the study, and Propane, close behind, is the most consistent across sub-periods.")
BUL("After 2016 the Propane and Butane curves were mostly in backwardation, in contango on only 19% and 10% of days in 2017 to 2021, whereas the Ethane curve stayed in contango on about 60% of days.")

# ---- 6.4 ----
H2("6.4 The Energy Portfolio")
P("*The three buckets respond to different storage cycles, and their returns are only partly related* (Figure 6.5). Petroleum and NGL are moderately correlated, as Propane, Butane and Natural Gasoline are priced partly off crude oil, while Gas and Emissions is close to independent of both. The pattern repeats within the buckets. Petroleum is one bet placed five ways, with WTI and Brent the closest pair; Gas and Emissions is European gas, where TTF and UK Gas move together, plus two markets almost unrelated to anything else, Henry Hub and EUA; and in NGL, Propane and Butane move together while Ethane is almost independent of oil.", "j")
FIG(f"{D}/fig_6_5_corr_buckets.png", 3.4)
CAP("Figure 6.5", "Correlation of the daily returns of the three energy bucket portfolios, 2012–2026, before costs")
P(f"*Combining the buckets raises the information ratio and lowers volatility* (Figure 6.6 and Table 6.1). The portfolio of all three buckets has an IR of {T61['All three buckets'][0]:.2f}, level with the best pair, Petroleum with NGL, at the lowest volatility of any combination, and it remains profitable, with an IR of 1.10, without its best year. Each bucket supplies a comparable share of the return, about a third from Petroleum, a quarter from Gas and Emissions and two fifths from NGL, so that even the weakest bucket earns its place through its low correlation with the other two. Adding NGL lifts every combination, and the pair without it, Petroleum with Gas and Emissions, is the weakest of the three pairs.", "j")
BUL("Weighting the buckets by inverse volatility instead of equally gives almost the same result (Appendix).")
BUL("More product and signal pairs are profitable in all three sub-periods than chance would produce: 12 of 25 in Petroleum, 6 of 20 in Gas and Emissions and 9 of 20 in NGL, against about three expected by chance in each bucket.")
FIG(f"{D}/fig_6_4_value100.png", 6.0)
CAP("Figure 6.6", "Value of USD 100 invested in each energy bucket and in the portfolio of all three, before costs (log scale)")
CAP("Table 6.1", "Energy buckets and their combinations, before costs, 2012–2026")
rows = [["Portfolio", "Information ratio", "Return, % a year", "Volatility, % a year"]]
for k, v in T61.items():
    rows.append([k, f"{v[0]:.2f}", f"{v[1]:.1f}", f"{v[2]:.1f}"])
TABLE(rows, [2.6, 1.2, 1.4, 1.4], aligns=["l", "c", "c", "c"], size=9)
NOTE("Notes: equal weight across signals, products and buckets; annualised as in Section 3.")

# ---- 6.5 ----
H2("6.5 Not a Long Position in Energy")
P("*The energy portfolio is not a disguised long position in energy.* We compare it with a passive portfolio that holds the same thirteen contracts long, built from the same continuous series and combined in the same two stages. The two are only weakly related. Their monthly correlation is about 0.2, the sensitivity of the energy portfolio to the passive portfolio is below 0.1, and passive exposure explains about 5% of its variance; the same holds for each bucket on its own. Over the sample the passive portfolio lost money, while the energy portfolio earned its premium.", "j")
P("*The relation is convex: the portfolio gains in large moves in either direction.* In the passive portfolio's worst tenth of months the energy portfolio gained on average, in its best tenth it gained more, and in the months between it earned little. Signals that follow persistent trends in inventories and prices should have this profile. The energy portfolio gained about 11% in the oil collapse of 2014–2016, when the passive portfolio lost nearly two thirds of its value, and about 25% in the COVID crash of early 2020, when the passive portfolio lost about half. It also gained in the decline of 2022–2023, and it captured about a third of the rally of 2021–2022.", "j")

# ---- 6.6 ----
H2("6.6 Summary")
P("*The energy premium is broad but not uniform, and it is largest where the market is thinnest.* The pattern is consistent with the storage account of Section 5. The premium is steady in Petroleum, where storage is global and the curve reports the state of inventories; it is concentrated in European gas, where regional storage was tested by the crisis of 2021–2022; and it is largest and most evenly spread in NGL, where the seasonal cycle of Propane and Butane is clearest. NGL is, however, the thinnest of the three markets. Its four swaps trade a small fraction of the volume of the oil contracts, and Carry-Momentum, among its strongest signals, is also the signal that trades most, changing position about one and a half to two times as often as Momentum or Carry. Every result so far treats each contract as if it could be traded at no cost, which flatters NGL most. Section 7 adds transaction costs and a liquidity penalty and asks how much of the energy premium survives at a realistic portfolio size.", "j")

exec(compile(tail, "tail", "exec"), g)
print(st.round(1)); print(json.dumps(seas))
