"""Section 7, version 5 (2026-11-29): best of our Section 7 v4 and Kartavya's Section 6 (Risk_Premia_Section6.docx, his Section 6 = our 7),
one storyline: premium highest where markets are thinnest -> how to measure liquidity -> cost model -> why square root and threshold ->
worked example -> results -> robustness -> where the penalty falls (incl. Naphtha) -> summary.
All of Kartavya's numbers used here were recomputed on our pipeline: Analysis/_report_build/check/check_s7_k.py (variants, Naphtha) and
check_s7_held.py (held-contract volume, Naphtha IR); they match to two decimals.
-> Risk_Premia_Draft_S7_v5.docx (v4 untouched). Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_7v5.py"""
import json, sys, math, pickle
import numpy as np, pandas as pd
sys.path[:0] = ["Analysis/_report_build/draft", "Analysis/_report_build"]
from chart_style import plt, CLASS, style_axes

D = "Analysis/_report_build/draft"
T71 = json.load(open(f"{D}/table_7_1.json"))
EX = json.load(open(f"{D}/propane_example.json"))
CK = json.load(open("Analysis/_report_build/check/check_s7_k.json"))
CH = json.load(open("Analysis/_report_build/check/check_s7_held.json"))
pen = pd.read_csv("Analysis/_report_build/out/penalty_table.csv")
liq = pd.read_csv("Analysis/Liquidity_Cal2025_results.csv").set_index("product")
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")

# checks of the facts quoted in the text
assert round(liq.loc["Naphtha", "adv_strip_med"]) == 5 and abs(liq.loc["Naphtha", "share_days_print"] - 0.55) < 0.02, liq.loc["Naphtha"]
assert CH["naphtha_ir0"] == 1.27 and CK["naphtha|NGL+Naphtha"][0] > CK["naphtha|NGL"][0]
assert all(CK["naphtha|Energy+Naphtha"][k] < CK["naphtha|Energy"][k] for k in range(2, 6))

# ---------------- Figure 7.1: IR before costs against the liquidity metric L, energy products (+ Naphtha, excluded) ----------------
PRODS = [("Petroleum", "WTI", "WTI"), ("Petroleum", "Brent", "Brent"), ("Petroleum", "RBOB", "RBOB"), ("Petroleum", "HeatingOil", "Heating Oil"), ("Petroleum", "SingaporeGasoil", "Gasoil"),
         ("Gas and Emissions", "NatGas", "Henry Hub"), ("Gas and Emissions", "TTF", "TTF"), ("Gas and Emissions", "UKGas", "UK Gas"), ("Gas and Emissions", "EUA", "EUA"),
         ("NGL", "Ethane", "Ethane"), ("NGL", "Propane", "Propane"), ("NGL", "Butane", "Butane"), ("NGL", "NatGasoline", "Natural Gasoline")]
ir0 = lambda name: float(met[(met.level == "product") & (met.name == name) & (met.series == "EW PORT") & (met.window == "Full 2012-")]["ir"].iloc[0])
MK = {"Petroleum": "o", "Gas and Emissions": "s", "NGL": "^"}
fig, ax = plt.subplots(figsize=(6.2, 3.6))
for b, key, lab in PRODS:
    x, y = liq.loc[key, "L_strip"], ir0({"UK Gas": "UKGas", "Gasoil": "Gas Oil"}.get(lab, lab))
    ax.scatter(x, y, s=34, color=CLASS[b]["color"], marker=MK[b], zorder=3)
    ax.annotate(lab, (x, y), xytext=(4, 3), textcoords="offset points", fontsize=7, color="#333333")
ax.scatter(liq.loc["Naphtha", "L_strip"], CH["naphtha_ir0"], s=34, facecolor="white", edgecolor=CLASS["NGL"]["color"], marker="^", lw=1.2, zorder=3)
ax.annotate("Naphtha (excluded)", (liq.loc["Naphtha", "L_strip"], CH["naphtha_ir0"]), xytext=(-78, 4), textcoords="offset points", fontsize=7, color="#333333")
ax.set_xscale("log"); ax.set_xlim(4e-4, 30)
style_axes(ax)
ax.set_xlabel("Liquidity metric L: days to trade USD 1 million of daily risk (log scale; lower is more liquid)")
ax.set_ylabel("Information ratio before costs")
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], ls="", marker=MK[b], color=CLASS[b]["color"], label=b) for b in MK], frameon=False, ncol=3, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_7_1_ir_liquidity.png", dpi=300); plt.close(fig)

# ---------------- Figure 7.2: cost per dollar traded against participation (sigma 2%, Y = 1) ----------------
pr = np.linspace(0, 0.5, 501)
fig, ax = plt.subplots(figsize=(6.2, 3.2))
for t0, lab, c, ls in ((0.10, "Penalty above 10% (headline)", "#1b4f8a", "-"), (0.05, "Penalty above 5%", "#2e8b7a", "--"), (0.0, "Square-root law, no threshold", "#d9822b", "-.")):
    ax.plot(pr * 100, 2.5 + 1e4 * 0.02 * np.sqrt(np.maximum(pr - t0, 0)), color=c, ls=ls, lw=1.5, label=lab)
ax.plot(pr * 100, np.full_like(pr, 2.5), color="#777777", ls=":", lw=1.2, label="Flat cost only")
style_axes(ax)
ax.set_xlabel("Participation: trade as a share of the day's traded value (%)"); ax.set_ylabel("Cost per dollar traded (bps)")
ax.set_xlim(0, 50); ax.set_ylim(0, 150)
ax.legend(frameon=False, ncol=2, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_7_2_cost_curve.png", dpi=300); plt.close(fig)

# ---------------- Propane worked example at four capitals (recomputed from the stored inputs) ----------------
V, sg, u = EX["V"], EX["sigma"], EX["S_now"] - EX["S_prev"]
prop = {}
for C in (100e6, 250e6, 500e6, 1000e6):
    N = C * 0.25 / 5; Q = u * N; P = min(Q / V, 1.0); E = max(P - 0.10, 0.0); r = sg * math.sqrt(E)
    prop[C] = dict(N=N, Q=Q, P=P, E=E, sq=math.sqrt(E), rate=r, pen=Q * r, flat=Q * 2.5e-4, pen_bps=Q * r / C * 1e4, flat_bps=Q * 2.5e-4 / C * 1e4)
assert abs(prop[500e6]["pen"] - EX["cases"]["500"]["pen"]) < 1 and prop[250e6]["pen"] == 0

# ---------------- document ----------------
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, EQ, TABLE, CAP, NOTE, FIG, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["EQ"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["SRC"]
g["EQN"][0] = 12            # equations continue the numbering of Section 3
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S7_v5.docx"
SRC["impact"] = ("Loeb, T. F. (1983), “Trading Cost: The Critical Link Between Investment Information and Results”, *Financial Analysts Journal* 39, 39–44; "
                 "Grinold, R. C. and Kahn, R. N. (2000), *Active Portfolio Management*, 2nd ed., McGraw-Hill; "
                 "Tóth, B., Lempérière, Y., Deremble, C., de Lataillade, J., Kockelkoren, J. and Bouchaud, J.-P. (2011), “Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets”, *Physical Review X* 1(2), 021006; "
                 "Sato, Y. and Kanazawa, K. (2025), “Strict Universality of the Square-Root Law in Price Impact across Stocks: A Complete Survey of the Tokyo Stock Exchange”, *Physical Review Letters* 135, 257401; "
                 "Bouchaud, J.-P., Bonart, J., Donier, J. and Gould, M. (2018), *Trades, Quotes and Prices: Financial Markets Under the Microscope*, Cambridge University Press. "
                 "Almgren, R., Thum, C., Hauptmann, E. and Li, H. (2005), “Direct Estimation of Equity Market Impact”, *Risk* 18(7), 57–62, estimate an exponent of 3/5 for equities.")
SRC["bucci"] = "Bucci, F., Benzaquen, M., Lillo, F. and Bouchaud, J.-P. (2019), “Crossover from Linear to Square-Root Market Impact”, *Physical Review Letters* 122, 108302."
SRC["tothshape"] = "Tóth et al. (2011), cited above, derive a V-shaped profile of latent supply and demand around the price from a model of order flow in which prices move close to a random walk."
rows_ir = lambda s: s if s != "Energy-only portfolio" else "All three buckets"

def pv(key, cap):
    return float(pen[(pen.portfolio == key) & (pen.case != "flat cost") & (pen.capital_m == cap) & (pen.p0 == 0.10)].ir.iloc[0])

fmt = lambda x: "neg." if x <= 0 else f"{x:.2f}"

H1("7. Liquidity, Transaction Costs and Portfolio Capacity")
P("*The energy premium is largest where the market is thinnest, so the question that matters to an investor is not whether the premium exists but how much capital it can carry.* Figure 7.1 sets the information ratio of each energy product before costs against the liquidity of its market. The relation runs against the investor. The three highest ratios belong to Naphtha, which Section 6 left out, and to Butane and Propane, and all three trade in markets thinner than any petroleum or gas contract. Sections 4 to 6 treated every contract as if it could be traded in any size at no cost, an assumption that flatters exactly these markets. We therefore measure liquidity, add costs in two layers, a flat cost charged on every trade and a market-impact penalty charged only on trades that are large relative to the market, and ask how much of each premium survives at a given amount of capital.", "j")
FIG(f"{D}/fig_7_1_ir_liquidity.png", 6.0)
CAP("Figure 7.1", "Information ratio before costs against market liquidity, energy products, 2012–2026 (liquidity of Calendar 2025)")

# ---- 7.1 ----
H2("7.1 The Liquidity Metric")
P("*We measure liquidity as the time a market needs to absorb a fixed amount of risk.* Contract volumes cannot be compared across commodities, since contracts differ in size, price and volatility, so we convert each market's volume into the risk it turns over in a day. For every product we use the 12-month strip in Calendar 2025. With m the contract multiplier in units per contract, p the average 2025 price per unit and σ₂₅ the standard deviation of daily log returns in 2025, the risk of one contract, the risk the market trades in a day and the liquidity metric are", "j")
EQ("R = m × p × σ_{25}")
EQ("x = ADV × R")
EQ("L = K / x")
P("where ADV is the average number of contracts traded per day across the strip and K = USD 1 million is a one-standard-deviation daily position. L is the number of days of the market's whole risk turnover needed to trade that position, so a lower value means a deeper market; because K scales every product alike, the ranking does not depend on it. Dividing x by σ₂₅ gives the value the market trades in a day, which the penalty uses:", "j")
EQ("V = x / σ_{25} = ADV × m × p")
P("*The energy markets differ in depth by more than three orders of magnitude.* WTI and Brent trade tens of billions of dollars a day and need about a thousandth of a day to absorb USD 1 million of risk, and the other petroleum contracts and Henry Hub are close behind. European gas and EUA sit in the middle. The four NGL swaps are the thinnest markets in the energy portfolio even with CME and ICE volume combined: Propane trades about USD 600 million a day, Butane about USD 200 million, and Ethane and Natural Gasoline about USD 50 million each. The inputs for every product are in the Appendix.", "j")

# ---- 7.2 ----
H2("7.2 Transaction Costs and the Market-Impact Penalty")
P("*Every trade pays a flat cost; only a large trade also pays for its impact.* The flat cost is 5 basis points per round trip, so that k = 2.5 basis points of the value traded is charged each time a position changes, and a position held through a roll is charged once more. The penalty depends on the size of the trade relative to the market. Both costs are charged on a product's net trade: if one signal buys a unit while another sells a unit of the same contract, nothing reaches the market.", "j")
P("A portfolio of capital C allocates a share wᵢ of its capital to product i, with equal shares across buckets and across the products of a bucket, and splits each allocation equally across the five signals. One unit of a signal's position therefore corresponds to a notional of", "j")
EQ("Nᵢ = C × wᵢ / 5")
P("On day t the five signals of a product hold a net position Sᵢ(t), the sum of their positions in units. With uᵢ(t) = |Sᵢ(t) − Sᵢ(t−1)| units traded, plus the net position rolled on a roll day, the traded value and its share of the day's market, the participation, are", "j")
EQ("Qᵢ(t) = uᵢ(t) × Nᵢ")
EQ("Φᵢ(t) = min( Qᵢ(t) / Vᵢ , 1 )")
P("A trade below a threshold Φ₀ = 10% of a day's volume pays the flat cost alone. Above the threshold an extra cost is charged on the excess participation Eᵢ(t) = max(Φᵢ(t) − Φ₀, 0):", "j")
EQ("Iᵢ(t) = Qᵢ(t) × Y × σᵢ(t) × √Eᵢ(t)")
P("Here σᵢ(t) is the standard deviation of the product's daily log returns over the 63 days ending on day t−1 and Y = 1 is the impact coefficient. The net daily return of a portfolio is then", "j")
EQ("r_{p}(t) = r_{p,gross}(t) − (1/C) × Σ_{i} [ k × Q_{i}(t) + I_{i}(t) ]")
P("The penalty is zero up to the threshold and starts from zero there without a jump, because only the excess is charged. It rises with the capital of the portfolio and falls with the volume of the market. One assumption matters throughout: each day's trade is completed within that day, against the volume of the 12-month strip. Table 7.1 lists the symbols.", "j")
CAP("Table 7.1", "Symbols used in Section 7")
TABLE([
    ["Symbol", "Meaning"],
    ["R, x, L, K", "Daily risk of one contract, daily risk traded by the market, liquidity metric (days), USD 1 million of daily risk"],
    ["V; ADV, m, p, σ₂₅", "Daily traded value of the 12-month strip (USD); average daily contracts, multiplier, price per unit, 2025 daily volatility"],
    ["C, wᵢ, Nᵢ", "Capital of the portfolio, share of capital in product i, notional of one unit of one signal's position (C × wᵢ / 5)"],
    ["Sᵢ(t), uᵢ(t), Qᵢ(t)", "Net position of the five signals (units), units traded on day t, value traded on day t (USD)"],
    ["Φᵢ(t), Φ₀, Eᵢ(t)", "Participation (capped at 1), threshold (10%), excess participation max(Φᵢ(t) − Φ₀, 0)"],
    ["σᵢ(t), Y, Iᵢ(t)", "Daily volatility over the 63 days to t−1, impact coefficient (1), market-impact penalty (USD)"],
    ["k, rₚ(t)", "Flat cost per unit of value traded (2.5 basis points), net daily log return of portfolio p"],
], [1.7, 4.8], size=9, aligns=["l", "l"])

# ---- 7.3 ----
H2("7.3 Why a Square Root and a Threshold")
P("*The price impact of a large order grows roughly with the square root of its size.* Tóth et al. (2011) write the impact of an order of value Q as Y × σ × √(Q / V), with σ the daily volatility and Y a constant of order one, and report from nearly 500,000 trades in futures markets an exponent of about 0.5 for contracts with a small tick and 0.6 for those with a large tick. Sato and Kanazawa (2025) find an exponent of one half in a complete record of trading on the Tokyo Stock Exchange, and other studies report exponents between about 0.4 and 0.7{fn:impact}. The square root is therefore a well-supported approximation rather than an exact constant.", "j")
P("A simple picture explains the shape. Little can be traded close to the current price and more becomes available further from it. If the quantity offered at a distance D from the price rises in proportion to D, at a rate a, the total offered up to D is the area of a triangle, a × D² / 2. A buyer of Q must move the price until that area equals Q, so that D = √(2Q / a): an order four times as large moves the price only twice as far{fn:tothshape}. In cost terms, such an order pays twice as much per dollar and eight times as much in total. Total cost thus rises faster than the size of the trade, and this is what limits the capacity of a strategy.", "j")
P("*The threshold is a modelling convention, and a lenient one.* The square-root law has no free region and charges impact on every order, whereas our rule charges nothing beyond the flat cost below Φ₀, on the assumption that an order of that size can be worked into the day's trading. At a daily volatility of 2% the law puts the impact of an order equal to 1% of the day's volume at 20 basis points, eight times the 2.5 basis points we charge (Figure 7.2). We set the threshold at 10% because it sits at the edge of the range in which the law has been measured: for US equity orders the square root describes impact between about 0.1% and 10% of daily volume{fn:bucci}, and the futures sample of Tóth et al. (2011) reaches only a few per cent. The penalty is therefore applied where the law is least tested, and we use it as one consistent rule for comparing portfolios rather than as a forecast of execution costs. Section 7.6 shows which conclusions survive other choices.", "j")
FIG(f"{D}/fig_7_2_cost_curve.png", 5.8)
CAP("Figure 7.2", "Cost per dollar traded as participation rises, daily volatility of 2% and Y = 1 (the flat cost is paid in every case)")

# ---- 7.4 ----
H2("7.4 A Worked Example: Propane")
P("*A trade that pays only the flat cost at one size can pay many times more at twice that size.* In a market that trades USD 100 a day with a daily volatility of 2%, a purchase of USD 10 is 10% of the day's volume and pays only the flat cost, a quarter of a cent. A purchase of USD 20 is 10 percentage points above the threshold and pays an extra 2% × √0.10 = 0.63% on the whole amount, about 13 cents.", "j")
P(f"Propane works the same way at a larger scale. On 8 November 2024, a day without a roll, Carry and Carry-Momentum both moved from short to long while the other three signals kept their positions, so the net position of the five signals rose from zero to four units. Propane's strip trades about USD {V/1e6:,.0f} million a day. Table 7.2 follows these four units through each step in an NGL portfolio of four products in equal shares, at four sizes of portfolio. At USD 100 million and USD 250 million the trade stays below the threshold and pays only the flat cost. At USD 500 million it takes {prop[500e6]['P']*100:.1f}% of the day's volume and the penalty is more than twenty times the flat cost. At USD 1 billion the participation doubles and the penalty rises almost fourfold, because the trade is larger and each dollar of it also costs more. The penalty therefore separates portfolios by size rather than by signal, and it falls on the days on which several signals change together.", "j")
CAP("Table 7.2", "Propane, 8 November 2024: the same trade at four portfolio sizes")
caps = (100e6, 250e6, 500e6, 1000e6)
TABLE([
    ["Step", "USD 100M", "USD 250M", "USD 500M", "USD 1B"],
    ["N = C × w / 5 (USD m)"] + [f"{prop[c]['N']/1e6:.2f}" for c in caps],
    ["Q = u × N, with u = 4 (USD m)"] + [f"{prop[c]['Q']/1e6:.0f}" for c in caps],
    ["Φ = Q / V"] + [f"{prop[c]['P']*100:.1f}%" for c in caps],
    ["E = max(Φ − 10%, 0)"] + [f"{prop[c]['E']*100:.1f}%" for c in caps],
    [f"Extra rate σ × √E, with σ = {sg*100:.2f}%"] + [f"{prop[c]['rate']*100:.2f}%" for c in caps],
    ["Penalty I (USD thousand)"] + [f"{prop[c]['pen']/1e3:,.0f}" for c in caps],
    ["Flat cost, 2.5 bps of Q (USD thousand)"] + [f"{prop[c]['flat']/1e3:,.1f}" for c in caps],
    ["Penalty, bps of the portfolio's capital"] + [f"{prop[c]['pen_bps']:.1f}" for c in caps],
    ["Flat cost, bps of the portfolio's capital"] + [f"{prop[c]['flat_bps']:.1f}" for c in caps],
], [2.6, 0.95, 0.95, 0.95, 0.95], aligns=["l", "c", "c", "c", "c"], size=9)
NOTE(f"Notes: NGL portfolio of four products in equal shares (w = 25%). V uses 2025 values: {EX['adv']:,.0f} contracts a day × {EX['mult']:,.0f} gallons × USD {EX['price']:.3f} a gallon. σ is measured over the 63 days to 7 November 2024.")

# ---- 7.5 ----
H2("7.5 Results")
P(f"*The flat cost trims every premium; the penalty reorders the portfolios* (Table 7.3 and Figure 7.3). A flat cost of 5 basis points lowers the IR of each portfolio by less than 0.1 and leaves the ranking of Section 6 unchanged. The penalty does not touch Petroleum at any size tested and affects Gas and Emissions only at USD 1 billion, almost entirely through UK Gas, its thinnest market. NGL, by contrast, loses most of its premium at USD 100 million and all of it at USD 250 million. The best portfolio therefore depends on capital. At USD 100 million the portfolio of all three buckets leads with an IR of {pv('Energy-only portfolio', 100):.2f}; from USD 250 million Petroleum combined with Gas and Emissions leads with {pv('Petroleum + Gas and Emissions', 250):.2f}, ahead of the three-bucket portfolio at {pv('Energy-only portfolio', 250):.2f} and slightly ahead of Petroleum alone at {pv('Petroleum', 250):.2f}.", "j")
P("The ratios below zero in Table 7.3 describe the rule as specified, which completes every change of position within one day at any size. They do not mean that the NGL premium disappears; a manager would trade more slowly or hold less. Flat costs of 10 and 20 basis points leave every energy portfolio with a premium and do not change the ranking (Appendix).", "j")
CAP("Table 7.3", "Information ratio of the energy portfolios by cost layer, 2012–2026")
rows = [["Portfolio", "No cost", "5 bps", "Penalty, USD 100M", "Penalty, USD 250M", "Penalty, USD 500M", "Penalty, USD 1B"]]
KEYMAP = {"All three buckets": "Energy-only portfolio"}
for k, vv in T71.items():
    rows.append([k] + [fmt(x) for x in vv] + [fmt(pv(KEYMAP.get(k, k), 1000))])
TABLE(rows, [1.9, 0.65, 0.6, 0.85, 0.85, 0.85, 0.85], aligns=["l", "c", "c", "c", "c", "c", "c"], size=8.5)
NOTE("Notes: equal weight across signals, products and buckets. The penalty columns include the flat cost of 5 basis points and use a participation threshold of 10% and Y = 1; capital is that of the portfolio itself. “neg.”: information ratio below zero.")
FIG(f"{D}/fig_7_2_capital_v3.png", 6.0)
CAP("Figure 7.3", "Information ratio against portfolio capital, flat cost of 5 basis points plus the market-impact penalty")

# ---- 7.6 ----
H2("7.6 How Robust Is the Ranking?")
e, pg = "headline|Energy", "headline|Pet+GE"
P(f"*Two conclusions hold under every variant of the penalty; the rest depend on its assumptions* (Table 7.4). Of the three buckets, Petroleum loses the least and NGL the most at every size, and from USD 500 million Petroleum combined with Gas and Emissions stays ahead of the portfolio of all three buckets. Which of the two leads at USD 100 or 250 million changes with the threshold, the impact coefficient and the volume used. A threshold of 20% or an impact coefficient of one half keeps the three-bucket portfolio ahead up to USD 250 million, whereas a threshold of 5% moves the lead to Petroleum with Gas and Emissions from USD 250 million, and the law without a threshold moves it there already at USD 100 million. The harshest variant is the one that changes the volume. The signals hold one contract, which trades between about a fifth and a third of the volume of the strip, and measured against that contract alone the IR of the three-bucket portfolio at USD 100 million falls from {CK[e][0]:.2f} to {CH['Energy'][0]:.2f}. We therefore read no single capital figure as an estimate of capacity, and rely on the conclusions that hold across the variants.", "j")
CAP("Table 7.4", "All three buckets against Petroleum + Gas and Emissions under each variant of the penalty (information ratios)")
VAR = [("Headline: threshold 10%, Y = 1, strip volume", "headline"), ("Threshold 5%", "T5"), ("Threshold 20%", "T20"), ("No threshold (square-root law as written)", "none"), ("Y = 0.5", "Y0.5")]
rows = [["Variant of the penalty", "USD 100M", "USD 250M", "USD 500M", "USD 1B"]]
for lab, k in VAR:
    rows.append([lab] + [f"{fmt(CK[k + '|Energy'][j])} / {fmt(CK[k + '|Pet+GE'][j])}" for j in range(4)])
rows.append(["Volume of the held contract only"] + [f"{fmt(CH['Energy'][j])} / {fmt(CH['Pet+GE'][j])}" for j in range(4)])
TABLE(rows, [2.6, 0.95, 0.95, 0.95, 0.95], aligns=["l", "c", "c", "c", "c"], size=8.5)
NOTE("Notes: each cell shows all three buckets first and Petroleum + Gas and Emissions second; flat cost of 5 basis points plus the penalty. “neg.”: information ratio below zero. Results of every variant for all portfolios are in the Appendix.")

# ---- 7.7 ----
H2("7.7 Where the Penalty Falls")
P("*Within NGL the penalty falls almost entirely on two products* (Table 7.5). At USD 250 million, Ethane and Natural Gasoline, the two markets that trade about USD 50 million a day, cost an NGL portfolio about 21 percentage points of capital a year between them, more than the 14% a year that NGL earns before the penalty. Butane costs about 2 points and Propane, the deepest NGL market, almost nothing. No petroleum or gas product trades more than 10% of its daily volume in the energy portfolio at any size we test. The capacity limit therefore belongs to individual products rather than to a whole bucket.", "j")
CAP("Table 7.5", "Annual cost of the penalty by NGL product, per cent of the portfolio's capital, 2012–2026")
TABLE([
    ["Product", "USD 100M", "USD 250M", "USD 500M"],
    ["Ethane", "5.9", "11.3", "14.9"],
    ["Natural Gasoline", "4.9", "9.3", "12.2"],
    ["Butane", "0.1", "2.0", "4.5"],
    ["Propane", "0.0", "0.1", "0.7"],
], [2.2, 1.3, 1.3, 1.3], aligns=["l", "c", "c", "c"], size=9)
NOTE("Notes: NGL portfolio of four products in equal shares, penalty above 10% of a day's volume; the costs add up, approximately, to the fall in the portfolio's return between the 5 bps and penalty cases of Table 7.3.")
P(f"*Naphtha is the extreme case: the strongest premium before costs, in a market too thin to collect it.* Its IR before costs, {CH['naphtha_ir0']:.2f}, is the highest of the fourteen energy products, and adding it would raise the IR of NGL and of the energy portfolio before costs. Its strip, however, trades a median of five contracts a day and records a trade on little more than half of the days. In the energy portfolio one unit of a single signal reaches the threshold at under USD 50 million of capital, against close to USD 300 million for Ethane and Natural Gasoline, the thinnest products that remain. Once the penalty applies, adding Naphtha lowers the IR of NGL and of the energy portfolio at every size and under every variant we test. We therefore exclude it on liquidity, not on performance.", "j")

# ---- 7.8 ----
H2("7.8 Summary")
P("*Capacity, not existence, separates the energy markets.* The flat cost trims every premium by a similar small amount and leaves the ranking of Section 6 intact. The market-impact penalty does not. It leaves Petroleum untouched, reaches Gas and Emissions only at the largest size, and removes the NGL premium from USD 250 million, because Ethane and Natural Gasoline cannot absorb the trades of a large portfolio. The capital at which the ranking changes depends on assumptions that a backtest cannot settle, but the direction does not: the energy premium that survives at scale is mainly the premium of petroleum combined with gas and emissions, while the NGL premium belongs to a small portfolio. Section 8 draws these results together.", "j")

exec(compile(tail, "tail", "exec"), g)
print({c: (round(prop[c]['P'] * 100, 1), round(prop[c]['pen'] / 1e3)) for c in caps})
