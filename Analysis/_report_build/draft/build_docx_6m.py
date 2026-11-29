"""Section 6 in the CQL storytelling style (voice "we", "information ratio") -> Risk_Premia_Draft_S6_cql.docx.
Run from the repo root (after make_figs46.py):  python -I Analysis/_report_build/draft/build_docx_6m.py"""
import json, sys
sys.path[:0] = ["Analysis/_report_build"]
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import rb_core as R

D = "Analysis/_report_build/draft"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
full = met[met.window == "Full 2012-"]
BUCK = {"petroleum": ("Petroleum", "#1f4e79"), "pen": ("Gas and Emissions", "#2e8b7a"), "ngl": ("NGL", "#d9822b")}

# ---------------- Figure 6.3 with the information-ratio label ----------------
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
ax.set_ylabel("Information ratio"); ax.set_ylim(0, 1.4)
ax.legend(handles=[Patch(color=c, label=b) for k, (b, c) in BUCK.items()], frameon=False, ncol=3, loc="upper right", fontsize=8)
fig.tight_layout(); fig.savefig(f"{D}/fig_6_3_products_ir.png", dpi=300); plt.close(fig)

T61 = json.load(open(f"{D}/table_6_1.json"))
HD = json.load(open(f"{D}/heads_46.json"))

# ---------------- document ----------------
src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, TABLE, CAP, NOTE, FIG, doc, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["doc"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S6_cql.docx"
SRC["bogoradngl"] = "Bogorad, M. (n.d.), “Evaluating Trading Real Optionality Between NGLs and Petrochemicals”, unpublished M.S. paper, New York University, which describes NGLs as both energy sources and feedstocks for petrochemical production through fractionation, steam cracking and propane dehydrogenation."

H1("6. Inside Energy: Three Markets, Three Premia")
P("Energy is one word for three very different businesses. A refinery buys crude oil and sells gasoline and gasoil. A European utility buys gas and carbon allowances to cover its emissions. A petrochemical plant buys ethane, propane and butane as feedstock. Each stores, ships and prices its goods in its own way, and Section 5 gave us a reason to expect the premium to differ with them. We therefore split the classical energy portfolio into three buckets and look at each in turn.", "j")
BUL("*Petroleum* holds WTI, Brent, RBOB, Heating Oil and Gas Oil, the crude oil and refined product contracts.")
BUL("*Gas and Emissions* holds Henry Hub, the US natural gas contract, together with TTF and UK Gas, the two European gas benchmarks, and EUA carbon allowances.")
BUL("*NGL* holds natural gas liquids: Ethane, Propane, Butane and Natural Gasoline. These are hydrocarbons separated from natural gas and crude oil, used both as fuel and as feedstock for the petrochemical industry{fn:bogoradngl}.")
P("Naphtha, a fifth NGL contract, is left out because its market is too thin. The buckets are built exactly as in Section 4: five signals, equal weights, before costs.", "j")

H2("Petroleum: the steadiest premium")
P(f"Petroleum earns an IR of {HD['energy']['Petroleum']:.2f}, and it is the steadiest of the three buckets: positive in every sub-period and in 12 of the 15 calendar years. As in classical energy, Carry-Momentum is the strongest signal, followed by Momentum and Carry, and Skewness adds a smaller premium. Value does not perform on its own, but it improves the portfolio because it moves against Momentum and Carry.", "j")
P("The limit is concentration. About three quarters of the cumulative return came in the three best years, led by 2020, and the IR is still 0.76 once 2020 is removed. The premium is real, but it was earned in a few large moves.", "j")
BUL("*Gas Oil* is the strongest product, and the strongest after 2022.")
BUL("*WTI and Heating Oil* are positive in every sub-period.")
BUL("*RBOB* earns its premium from 2017 onwards.")
BUL("*Brent* has weakened since 2022.")

H2("Gas and Emissions: a European gas story")
P(f"Gas and Emissions earns an IR of {HD['energy']['Gas and Emissions']:.2f}, and it is the most uneven bucket. Most of the premium was earned in 2017 to 2021, and removing the single best year, 2021, cuts the IR by about a third to 0.44, the largest relative fall of the three buckets. The premium comes from European gas. TTF's curve was in contango on about 82% of days in 2012 to 2016 and on 43% of days after 2022, so Carry, the strongest signal in this bucket, had a changing curve to read. Skewness matters here: without it the bucket would be clearly weaker. Value has negative performance and reduces the performance of the portfolio, unlike in Petroleum and NGL.", "j")
BUL("*TTF* is the strongest product and was profitable in 13 of the 15 calendar years.")
BUL("*UK Gas* followed TTF until 2022 and has faded since.")
BUL("*Henry Hub* earns no premium.")
BUL("*EUA* has negative performance. Its curve was in contango on every day of the sample.")

H2("NGL: the largest premium, and the most evenly earned")
P(f"NGL earns the highest IR of the three buckets, {HD['energy']['NGL']:.2f}, and it does so in every sub-period. It is also the premium that depends least on any single year. Removing the best year, 2020, leaves an IR of 1.18, and the three best years account for only about half of the cumulative return, against about three quarters for Petroleum and for Gas and Emissions. Momentum, Carry-Momentum and Carry all work well. Skewness and Value add little, although the portfolio is stronger with Value than without it.", "j")
P("The curves help to explain why. After 2016 the Propane and Butane curves spent most days in backwardation, in contango on only 19% and 10% of days in 2017 to 2021, whereas Ethane's curve stayed in contango on about 60% of days. That may be why Propane and Butane are the strongest NGL products, although we have not tested it.", "j")
BUL("*Butane* is the strongest product of the study, and *Propane* is close behind and the most consistent across sub-periods.")
BUL("*Ethane* earns a moderate premium, driven by Momentum.")
BUL("*Natural Gasoline* works through Carry-Momentum and earns its premium only from 2017 onwards.")

P("Figure 6.3 puts the 13 products side by side.", "j", after=3, keep=True)
FIG(f"{D}/fig_6_3_products_ir.png", 6.3)
CAP("Figure 6.3", "Information ratio of the five-signal portfolio of each energy product, before costs (“neg.”: below zero)")
P("Two things stand out. Butane and Propane lead the study, ahead of Gas Oil and TTF. And Gas and Emissions contains two products, Henry Hub and EUA, that earn nothing, a reminder that a bucket's premium is not every product's.", "j")

H2("Three buckets, how many bets?")
P("A premium is more useful if it comes from independent sources, so we ask how much the buckets move together (Figure 6.2). Petroleum is one bet placed five ways: WTI and Brent are the closest pair, and the five products share one large oil premium rather than five. Gas and Emissions is two bets, European gas, where TTF and UK Gas move together, and everything else, because Henry Hub and EUA are almost unrelated to the rest. NGL lies in between. Propane and Butane move together, Natural Gasoline rides with crude oil, and Ethane stands almost alone.", "j")
FIG(f"{D}/fig_6_2_corr.png", 6.0)
CAP("Figure 6.2", "Correlation of the daily returns of the five-signal portfolios of the 13 energy products, 2012 to 2026, before costs")
P("Across buckets the picture is the same. Petroleum and NGL are moderately correlated, mainly through Natural Gasoline, while Gas and Emissions is only loosely connected to either. The energy premium is also close to unrelated to the premia in metals and agriculture, which supports treating energy as a separate source of return and not as a general commodity effect.", "j")

H2("Putting the buckets together")
P("Because the buckets are only partly correlated, combining them should help. Table 6.1 and Figure 6.1 show each bucket, the three pairs and the portfolio of all three, with equal weights across buckets.", "j")
CAP("Table 6.1", "Energy buckets and their combinations, before costs, 2012 to 2026")
rows = [["Portfolio", "Information ratio", "Return, % a year", "Volatility, % a year"]]
for k, v in T61.items():
    rows.append([k, f"{v[0]:.2f}", f"{v[1]:.1f}", f"{v[2]:.1f}"])
TABLE(rows, [2.6, 1.2, 1.4, 1.4], aligns=["l", "c", "c", "c"], size=9)
NOTE("Notes: equal weight across signals, products and buckets; annualised as in Section 3.")
FIG(f"{D}/fig_6_1_buckets.png", 6.2)
CAP("Figure 6.1", "Value of USD 100 invested in each energy bucket and in the portfolio of all three, before costs")
P(f"The portfolio of all three buckets has the highest IR of all, {T61['All three buckets'][0]:.2f}, and the lowest volatility. Petroleum with NGL comes next. Adding NGL lifts every combination, and the pair without NGL, Petroleum with Gas and Emissions, is the weakest of the pairs. Adding Gas and Emissions to NGL lowers the IR slightly but also lowers the volatility. NGL is therefore the bucket that adds the most to a combined portfolio. As for the limit, the all-three portfolio still has an IR of 1.15 without its best year, so the result does not hang on a single year.", "j")

H2("A premium is only as good as the market that must absorb it")
P("Before costs, all three energy buckets earn a premium, NGL earns the most, and the best portfolio is the one that includes it. This is only half of the picture. An investor has to trade these positions, and NGL markets trade a small fraction of the volume of the oil markets. How deep are these markets, and what happens to each premium when we pay for trading in them? That is the subject of Section 7.", "j")

exec(compile(tail, "tail", "exec"), g)
