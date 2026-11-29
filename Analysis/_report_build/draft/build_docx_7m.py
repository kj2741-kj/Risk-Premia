"""Section 7 in the CQL storytelling style (voice "we", "information ratio") -> Risk_Premia_Draft_S7_cql.docx.
Run from the repo root (after make_figs.py):  python -I Analysis/_report_build/draft/build_docx_7m.py"""
import json, sys
sys.path[:0] = ["Analysis/_report_build"]
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = "Analysis/_report_build/draft"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
T71 = json.load(open(f"{D}/table_7_1.json"))
EX = json.load(open(f"{D}/propane_example.json"))

# ---------------- Figure 7.2 with the information-ratio label ----------------
ORDER = ["Petroleum", "Gas and Emissions", "NGL", "Petroleum + Gas and Emissions", "Petroleum + NGL", "Gas and Emissions + NGL", "All three buckets"]
LLAB = ["No cost", "5 bps", "5 bps + penalty, USD 100M", "5 bps + penalty, USD 250M", "5 bps + penalty, USD 500M"]
cols = ["#bdbdbd", "#7f7f7f", "#9ecae1", "#4292c6", "#08519c"]
fig, ax = plt.subplots(figsize=(6.5, 3.7))
n, w = 5, 0.15
x = np.arange(len(ORDER))
for j, (l, c) in enumerate(zip(LLAB, cols)):
    vals = [T71[p][j] for p in ORDER]
    ax.bar(x + (j - (n - 1) / 2) * w, [max(v, 0.0) for v in vals], w, color=c, label=l)
    for xi, v in zip(x + (j - (n - 1) / 2) * w, vals):
        if v <= 0.0:
            ax.text(xi, 0.02, "neg.", rotation=90, ha="center", va="bottom", fontsize=6.5, color="#b3261e")
ax.set_xticks(x)
ax.set_xticklabels([p.replace(" + ", "\n+ ") if "+" in p else p.replace("Gas and Emissions", "Gas and\nEmissions").replace("All three buckets", "All three\nbuckets") for p in ORDER], fontsize=7.5)
ax.set_ylabel("Information ratio"); ax.set_ylim(0, 1.55)
ax.legend(frameon=False, fontsize=7.2, ncol=2, loc="upper center")
fig.tight_layout(); fig.savefig(f"{D}/fig_7_2_ir.png", dpi=300); plt.close(fig)

# ---------------- document ----------------
src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, EQ, TABLE, CAP, NOTE, FIG, doc, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["EQ"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["doc"], g["SRC"]
g["EQN"][0] = 12            # equations continue the numbering of Section 3
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S7_cql.docx"
SRC["impact"] = ("Loeb, T. F. (1983), “Trading Cost: The Critical Link Between Investment Information and Results”, *Financial Analysts Journal* 39, 39–44; "
                 "Grinold, R. C. and Kahn, R. N. (2000), *Active Portfolio Management*, 2nd ed., McGraw-Hill; "
                 "Tóth, B., Lempérière, Y., Deremble, C., de Lataillade, J., Kockelkoren, J. and Bouchaud, J.-P. (2011), “Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets”, *Physical Review X* 1(2), 021006; "
                 "Bouchaud, J.-P., Bonart, J., Donier, J. and Gould, M. (2018), *Trades, Quotes and Prices: Financial Markets Under the Microscope*, Cambridge University Press. "
                 "Almgren, R., Thum, C., Hauptmann, E. and Li, H. (2005), “Direct Estimation of Equity Market Impact”, *Risk* 18(7), 57–62, estimate an exponent of 3/5 for equities; the square root is used here as the simplest widely used form, not as an estimate for commodity swaps.")
c5, c1 = EX["cases"]["500"], EX["cases"]["100"]

H1("7. What Can Be Traded? Liquidity, Costs and the Price of Size")
P("A premium on paper is not yet a premium in a portfolio. Think of a trade as a crowd walking through a doorway. A few people pass unnoticed. A crowd has to queue and push, and everyone pays for the delay. Markets work the same way: a small order is absorbed without a ripple, and a large one moves the price against the trader who sends it. Sections 4 to 6 measured every premium at zero cost, and NGL came out strongest. NGL is also the thinnest of the three energy markets, so its doorway is the narrowest. This section asks how much of each premium survives when trading is priced, and which portfolio can carry the most capital. We apply three layers of cost in turn: no cost, a flat cost of 5 basis points per round trip, and the flat cost plus a market-impact penalty that grows with the size of each trade relative to the market.", "j")

H2("How wide is each doorway?")
P("We measure the width of a market by the notional value its 12-month strip trades on an average day in Calendar 2025. With ADV the average daily number of contracts traded across the strip, m the contract multiplier (units per contract) and p the price in USD per unit,", "j")
EQ("V = ADV × m × p")
P("is the daily traded notional in USD. For NGL we combine volume from CME and ICE. We apply the 2025 value to every year of the sample, which is a simplification. Figure 7.1 shows the result.", "j")
FIG(f"{D}/fig_7_1_volume.png", 6.0)
CAP("Figure 7.1", "Daily traded notional of the 12-month strip by product, Calendar 2025 (USD million, log scale)")
P("The markets differ by orders of magnitude. WTI and Brent trade tens of billions of dollars a day. Propane, the deepest NGL market, trades about USD 600 million, Butane about USD 200 million, and Ethane and Natural Gasoline only about USD 50 million each: more than a thousand times less than WTI. A trade that would be invisible in crude oil is a crowd in Ethane.", "j")

H2("Pricing a trade: the square-root penalty")
P("To price a crowd we need a rule for how the cost grows with its size. A portfolio of capital C allocates a share wᵢ of its capital to product i, with equal shares across buckets and across the products of a bucket. The allocation is split equally across the five signals, so that one unit of a signal's position corresponds to a notional of", "j")
EQ("Nᵢ = C × wᵢ / 5")
P("On day t the five signals of a product hold a net position Sᵢ(t), the sum of their positions in units. Signals that trade in opposite directions offset each other, and only the net trade is charged. The number of units traded is uᵢ(t) = |Sᵢ(t) − Sᵢ(t−1)|, plus the net position that is rolled on a roll day. The traded value, and the share of the day's market that it represents, are", "j")
EQ("Qᵢ(t) = uᵢ(t) × Nᵢ")
EQ("Φᵢ(t) = min( Qᵢ(t) / Vᵢ , 1 )")
P("We call Φᵢ(t) the participation: the share of one day's strip volume that the trade represents, capped at 100%. A trade below a threshold Φ₀ of 10% of a day's volume is assumed to be executed at the flat cost alone. Above it, we charge an extra cost on the excess share Eᵢ(t) = max(Φᵢ(t) − Φ₀, 0). The 10% level is the conventional capacity limit of the liquidity metric used in this study, and we report 5% as a sensitivity. The penalty in USD is", "j")
EQ("Iᵢ(t) = Qᵢ(t) × Y × σᵢ(t) × √Eᵢ(t)")
P("where σᵢ(t) is the standard deviation of the product's daily log returns over the 63 days ending on day t−1, and Y = 1 is the impact coefficient. The square-root form is the standard practitioner model of market impact and has since been given a theoretical basis: the price impact of a large order grows with the square root of its size relative to daily volume and in proportion to volatility{fn:impact}. The flat cost is a fixed fraction k of the traded value, k = 2.5 basis points, half of 5 basis points per round trip. The net daily return of a portfolio is therefore", "j")
EQ("r_{p}(t) = r_{p,gross}(t) − (1/C) × Σ_{i} [ k × Q_{i}(t) + I_{i}(t) ]")
P("Three properties matter below. The penalty is zero for small trades, it grows with capital because larger capital means larger trades, and it falls as market volume rises. It is also deliberately simple, and we state its limits next to its results. Each trade is completed within one day, the impact coefficient Y is not calibrated to commodity swap markets, and 2025 volume is used throughout. We read the results as a comparison of portfolios under one consistent rule, not as a forecast of execution costs.", "j")

H2("One day in Propane")
P("We start with a simple case. Suppose a market trades USD 100 of a good a day, the good moves 2% a day, and an investor buys USD 5. That is 5% of the day's volume, below the 10% threshold, so there is no penalty. If the investor buys USD 20, the participation is 20%, the excess is 10 percentage points, its square root is 0.32, and the extra cost is 20 × 1 × 0.02 × 0.32 = USD 0.13, against a flat cost of 20 × 0.00025 = USD 0.005. Quadrupling the trade raises the extra cost from zero to about 25 times the flat cost. Propane works the same way, at a larger scale.", "j")
P(f"The 12-month Propane strip traded on average {EX['adv']:,.0f} contracts a day in 2025, each of {EX['mult']:,.0f} gallons at USD {EX['price']:.2f} a gallon, so V = {EX['adv']:,.0f} × {EX['mult']:,.0f} × {EX['price']:.4f} ≈ USD {EX['V']/1e6:,.0f} million a day. Take an NGL portfolio of USD 500 million with four products in equal shares. Propane receives USD 125 million, so one unit of one signal is N = USD {c5['unit']/1e6:.0f} million. On 8 November 2024 the net position of the five Propane signals moved from {EX['S_prev']:.0f} to +{EX['S_now']:.0f} units, because Carry and Carry-Momentum both flipped from short to long. The investor therefore trades u = {c5['u']:.0f} units, a value of Q = USD {c5['Q']/1e6:.0f} million. Here is what that costs:", "j", after=3)
BUL(f"Participation: Φ = {c5['Q']/1e6:.0f} / {EX['V']/1e6:,.0f} = {c5['P']*100:.1f}% of a day's volume, above the 10% threshold.")
BUL(f"Excess: E = {c5['P']*100:.1f}% − 10% = {c5['E']*100:.1f}%, and √E = {c5['sqrtE']:.3f}.")
BUL(f"Rate: with a trailing daily volatility of {EX['sigma']*100:.2f}% and Y = 1, the extra cost is {EX['sigma']*100:.2f}% × {c5['sqrtE']:.3f} = {c5['rate']*100:.2f}% of the traded value.")
BUL(f"Cost: the penalty is USD {c5['Q']/1e6:.0f} million × {c5['rate']*100:.2f}% = USD {c5['pen']/1e3:,.0f} thousand, against a flat cost of USD {c5['flat']/1e3:,.0f} thousand. As a share of the portfolio this single day costs {c5['pen_bps_of_C']:.1f} basis points, against {c5['flat_bps_of_C']:.1f} basis points for the flat cost.")
P(f"The same trade in an NGL portfolio of USD 100 million has units of USD {c1['unit']/1e6:.0f} million, a value of USD {c1['Q']/1e6:.0f} million and a participation of {c1['P']*100:.1f}%, below the threshold, so that only the flat cost applies. The penalty therefore separates portfolios by size, not by signal, and it is concentrated in the days on which several signals change together.", "j")

H2("What size does to each portfolio")
P("Table 7.1 gives the information ratio of each energy bucket, of the three pairs and of the portfolio of all three, under the three cost layers, and Figure 7.2 shows the same results. A portfolio with an IR below zero no longer earns a premium and is marked “neg.”.", "j")
CAP("Table 7.1", "Information ratio of the energy portfolios by cost layer, 2012–2026")
rows = [["Portfolio", "No cost", "5 bps", "Penalty, USD 100M", "Penalty, USD 250M", "Penalty, USD 500M"]]
for k, v in T71.items():
    rows.append([k] + [("neg." if x <= 0 else f"{x:.2f}") for x in v])
TABLE(rows, [2.0, 0.8, 0.7, 1.0, 1.0, 1.0], aligns=["l", "c", "c", "c", "c", "c"], size=9)
NOTE("Notes: equal weight across signals, products and buckets. The penalty columns include the flat cost of 5 basis points and use a participation threshold of 10%; capital is that of the portfolio itself. “neg.”: information ratio below zero.")
FIG(f"{D}/fig_7_2_ir.png", 6.4)
CAP("Figure 7.2", "Information ratio of the energy portfolios under the three cost layers (bars below zero are shown as “neg.”)")
P("Reading Figure 7.2 from left to right, four things stand out.", "j", after=3)
BUL("*The flat cost trims every premium and changes no ranking.* The 5 basis points lower the IR of each portfolio by less than 0.1, and the order of the buckets is the one found at zero cost.")
BUL("*Petroleum and Gas and Emissions are hardly touched by the penalty.* Their markets are deep enough that even the largest trades stay below the threshold. Petroleum is untouched at every size we tested. Gas and Emissions starts to be affected only at USD 1 billion, and almost entirely through UK Gas, its thinnest market.")
BUL("*NGL loses most of its premium by USD 100 million and all of it by USD 250 million.* The doorway is too narrow for the size of the crowd.")
BUL("*Adding NGL helps only at small capital.* At USD 100 million the portfolio of all three buckets is the best, with an IR of 1.24. From USD 250 million, Petroleum combined with Gas and Emissions is the best, at 1.03, while the three-bucket portfolio falls to 0.94 and the two pairs that contain NGL fall faster.")

H2("Who pays the penalty?")
P("The loss in NGL is not spread evenly across its four products. Table 7.2 shows what the penalty costs each product, as a share of the portfolio's capital each year. At USD 250 million, Ethane and Natural Gasoline, the two markets of about USD 50 million a day, cost the portfolio about 21 percentage points a year between them, more than the whole 14% that NGL earns before the penalty. Butane costs about 2 points, and Propane, the deepest NGL market, almost nothing. At USD 100 million the same two products already cost about 11 points a year.", "j")
CAP("Table 7.2", "Annual cost of the penalty by NGL product, per cent of the portfolio's capital, 2012–2026")
TABLE([
    ["Product", "USD 100M", "USD 250M", "USD 500M"],
    ["Ethane", "5.9", "11.3", "14.9"],
    ["Natural Gasoline", "4.9", "9.3", "12.2"],
    ["Butane", "0.1", "2.0", "4.5"],
    ["Propane", "0.0", "0.1", "0.7"],
], [2.2, 1.3, 1.3, 1.3], aligns=["l", "c", "c", "c"], size=9)
NOTE("Notes: portfolio of the four NGL products in equal shares, penalty above 10% of a day's volume; the costs add up, approximately, to the fall in the portfolio's return between the 5 bps and penalty cases of Table 7.1.")
P("This also shows that NGL does not fail as a whole. Propane and Butane could carry far more capital than Ethane and Natural Gasoline can, which suggests that the capacity limit belongs to products and not to buckets. We leave that refinement for further work.", "j")

H2("Do the results hold up?")
P("Two checks leave the ranking unchanged. Lowering the participation threshold to 5% makes the penalty harsher without changing the order of the portfolios. And with flat costs of 10 and 20 basis points, every energy portfolio keeps a premium; the lowest IR, for Gas and Emissions at 20 basis points, is 0.50. Both checks are in the appendix. The check we have not done is the one that matters most for the size of the NGL result: the impact coefficient Y is set to 1, and a smaller value would soften the loss and move the capital at which NGL stops paying. We have not measured by how much.", "j")

H2("What the penalty tells us")
P("NGL is the strongest energy premium on paper, but it is the least tradable. Its advantage is real at small capital and disappears as capital grows, because the signals that earn the premium trade in markets that cannot absorb them. Petroleum, together with Gas and Emissions, is the portfolio whose performance does not depend on the size of the capital. That leaves the practical question: which portfolio would we hold, and at what size? Section 8 answers it.", "j")

CAP("Table 7.3", "Symbols used in Section 7")
TABLE([
    ["Symbol", "Meaning"],
    ["V", "Daily traded notional of a product's 12-month strip in Calendar 2025 (USD)"],
    ["ADV, m, p", "Average daily volume in contracts, contract multiplier, price per unit (USD)"],
    ["C", "Capital of the portfolio (USD)"],
    ["wᵢ", "Share of capital allocated to product i"],
    ["Nᵢ", "Notional of one unit of one signal's position in product i, C × wᵢ / 5"],
    ["Sᵢ(t), uᵢ(t)", "Net position of the five signals in product i (units) and units traded on day t"],
    ["Qᵢ(t)", "Value traded in product i on day t (USD)"],
    ["Φᵢ(t), Φ₀", "Participation (share of daily volume, capped at 1) and the threshold, 10%"],
    ["Eᵢ(t)", "Excess participation above the threshold, max(Φᵢ(t) − Φ₀, 0)"],
    ["σᵢ(t)", "Standard deviation of daily log returns over the 63 days to t−1"],
    ["Y", "Impact coefficient, set to 1"],
    ["Iᵢ(t)", "Market-impact penalty (USD)"],
    ["k", "Flat cost per unit of value traded, 2.5 basis points"],
    ["rₚ(t)", "Net daily log return of portfolio p"],
], [1.5, 5.0], size=9, aligns=["l", "l"])

exec(compile(tail, "tail", "exec"), g)
