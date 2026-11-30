"""Section 7, version 4 (2026-11-29): v3 text with a storyline opening that picks up Section 6.6, the symbols table moved to the end of 7.2,
and a closing 7.6 Summary that leads into Section 8 -> Risk_Premia_Draft_S7_v4.docx (v3 untouched).
Run from the repo root (after make_figs.py):  python -I Analysis/_report_build/draft/build_docx_7v4.py"""
import json, sys
import numpy as np, pandas as pd
sys.path[:0] = ["Analysis/_report_build/draft"]
from chart_style import plt, CLASS
from matplotlib.patches import Patch

D = "Analysis/_report_build/draft"
T71 = json.load(open(f"{D}/table_7_1.json"))
EX = json.load(open(f"{D}/propane_example.json"))
pen = pd.read_csv("Analysis/_report_build/out/penalty_table.csv")
vol = pd.read_csv("Analysis/_report_build/out/penalty_products_250m.csv")

# ---------------- Figure 7.1: daily traded notional by product (log scale, colour and texture = bucket) ----------------
v = vol.sort_values("daily_volume_usd_m")
fig, ax = plt.subplots(figsize=(6.2, 3.5))
for i, r in enumerate(v.itertuples()):
    ax.barh(i, r.daily_volume_usd_m, 0.68, color=CLASS[r.bucket]["color"], hatch=CLASS[r.bucket]["hatch"], edgecolor="white", linewidth=0)
ax.set_yticks(range(len(v))); ax.set_yticklabels([p.replace("UKGas", "UK Gas") for p in v["product"]], fontsize=8)
ax.set_xscale("log"); ax.set_xlim(10, 200000)
ax.set_xlabel("Daily traded notional of the 12-month strip, USD million (log scale)")
ax.xaxis.grid(True, color="#e8e8e8", lw=0.6, which="major"); ax.set_axisbelow(True)
ax.legend(handles=[Patch(facecolor=CLASS[b]["color"], hatch=CLASS[b]["hatch"], edgecolor="white", label=b) for b in ["Petroleum", "Gas and Emissions", "NGL"]],
          frameon=False, ncol=3, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_7_1_volume_v3.png", dpi=300); plt.close(fig)

# ---------------- Figure 7.2: information ratio against portfolio capital (flat 5 bps plus penalty) ----------------
LINES = [("Petroleum", "Petroleum", "#1b4f8a", "-", "o"), ("Gas and Emissions", "Gas and Emissions", "#2e8b7a", "--", "s"),
         ("NGL", "NGL", "#d9822b", "-.", "^"), ("Petroleum + Gas and Emissions", "Petroleum + Gas and Emissions", "#6a3d9a", ":", "D"),
         ("Energy-only portfolio", "All three buckets", "#222222", "-", "o")]
XL = ["5 bps only", "USD 100M", "USD 250M", "USD 500M", "USD 1B"]
fig, ax = plt.subplots(figsize=(6.2, 3.4))
for key, lab, col, ls, mk in LINES:
    y = [float(pen[(pen.portfolio == key) & (pen.case == "flat cost") & (pen.tc_bps == 5)].ir.iloc[0])]
    y += [float(pen[(pen.portfolio == key) & (pen.case != "flat cost") & (pen.capital_m == c) & (pen.p0 == 0.10)].ir.iloc[0]) for c in (100, 250, 500, 1000)]
    ax.plot(range(5), y, color=col, ls=ls, marker=mk, ms=4, lw=1.6 if key == "Energy-only portfolio" else 1.2, label=lab)
ax.axhline(0, color="#777777", lw=0.8)
ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
ax.set_xticks(range(5)); ax.set_xticklabels(XL); ax.set_ylabel("Information ratio")
ax.set_ylim(0, 1.45)                        # NGL leaves the chart below zero; the axis shows no negative scale
ax.text(1.62, 0.04, "NGL falls below zero", fontsize=7.5, color="#d9822b")
ax.legend(frameon=False, ncol=3, fontsize=7.2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_7_2_capital_v3.png", dpi=300); plt.close(fig)

# ---------------- document ----------------
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, EQ, TABLE, CAP, NOTE, FIG, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["EQ"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["SRC"]
g["EQN"][0] = 12            # equations continue the numbering of Section 3
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S7_v4.docx"
SRC["impact"] = ("Loeb, T. F. (1983), “Trading Cost: The Critical Link Between Investment Information and Results”, *Financial Analysts Journal* 39, 39–44; "
                 "Grinold, R. C. and Kahn, R. N. (2000), *Active Portfolio Management*, 2nd ed., McGraw-Hill; "
                 "Tóth, B., Lempérière, Y., Deremble, C., de Lataillade, J., Kockelkoren, J. and Bouchaud, J.-P. (2011), “Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets”, *Physical Review X* 1(2), 021006; "
                 "Bouchaud, J.-P., Bonart, J., Donier, J. and Gould, M. (2018), *Trades, Quotes and Prices: Financial Markets Under the Microscope*, Cambridge University Press. "
                 "Almgren, R., Thum, C., Hauptmann, E. and Li, H. (2005), “Direct Estimation of Equity Market Impact”, *Risk* 18(7), 57–62, estimate an exponent of 3/5 for equities; the square root is used here as the simplest widely used form, not as an estimate for commodity swaps.")
c5, c1 = EX["cases"]["500"], EX["cases"]["100"]

H1("7. Liquidity, Transaction Costs and Portfolio Capacity")
P("*The energy premium is largest where the market is thinnest, so the question that matters to an investor is not whether the premium exists but how much capital it can carry.* Sections 4 to 6 reported every result before costs, as if each contract could be traded in any size at no cost. That assumption flatters NGL most: its four swaps trade a small fraction of the volume of the oil contracts, and its strongest signals change position often. We therefore add costs in two layers: a flat cost of 5 basis points per round trip, charged on every trade, and a market-impact penalty that applies only when a trade is large relative to the market and that grows with its size.", "j")

H2("7.1 The Liquidity Metric")
P("*The energy markets differ in depth by three orders of magnitude.* We measure the depth of a product by the notional value that its 12-month strip trades on an average day in Calendar 2025. With ADV the average daily number of contracts traded across the strip, m the contract multiplier (units per contract) and p the price in USD per unit, the daily traded notional is", "j")
EQ("V = ADV × m × p")
P("For NGL, CME and ICE volume are combined, and the 2025 value is applied to every year of the sample. WTI and Brent trade tens of billions of dollars a day, Propane about USD 600 million, Butane about USD 200 million, and Ethane and Natural Gasoline about USD 50 million each, more than a thousand times less than WTI (Figure 7.1).", "j")
FIG(f"{D}/fig_7_1_volume_v3.png", 5.8)
CAP("Figure 7.1", "Daily traded notional of the 12-month strip by product, Calendar 2025 (USD million, log scale)")

H2("7.2 Transaction Costs and the Market-Impact Penalty")
P("*The penalty is zero for small trades and grows with the square root of the excess over a participation threshold.* A portfolio of capital C allocates a share wᵢ of its capital to product i, with equal shares across buckets and across the products of a bucket, and splits each allocation equally across the five signals. One unit of a signal's position therefore corresponds to a notional of", "j")
EQ("Nᵢ = C × wᵢ / 5")
P("On day t the five signals of a product hold a net position Sᵢ(t), the sum of their positions in units, so that signals trading in opposite directions offset each other and only the net trade is charged. With uᵢ(t) = |Sᵢ(t) − Sᵢ(t−1)| units traded, plus the net position rolled on a roll day, the traded value and its share of the day's market, the participation, are", "j")
EQ("Qᵢ(t) = uᵢ(t) × Nᵢ")
EQ("Φᵢ(t) = min( Qᵢ(t) / Vᵢ , 1 )")
P("A trade below a threshold Φ₀ of 10% of a day's volume, the conventional capacity limit of the liquidity metric used in this study, is assumed to be executed at the flat cost alone; 5% is reported as a sensitivity. Above the threshold, an extra cost is charged on the excess participation Eᵢ(t) = max(Φᵢ(t) − Φ₀, 0):", "j")
EQ("Iᵢ(t) = Qᵢ(t) × Y × σᵢ(t) × √Eᵢ(t)")
P("Here σᵢ(t) is the standard deviation of the product's daily log returns over the 63 days ending on day t−1 and Y = 1 is the impact coefficient. The square-root form is the standard practitioner model of market impact and has since been given a theoretical basis: the price impact of a large order grows with the square root of its size relative to daily volume and in proportion to volatility{fn:impact}. With the flat cost a fixed fraction k = 2.5 basis points of the traded value, half of 5 basis points per round trip, the net daily return of a portfolio is", "j")
EQ("r_{p}(t) = r_{p,gross}(t) − (1/C) × Σ_{i} [ k × Q_{i}(t) + I_{i}(t) ]")
P("The penalty grows with capital, because a larger portfolio trades larger amounts, and falls with market volume. It rests on three simplifications: each trade is completed within one day, Y is not calibrated to commodity swap markets, and 2025 volume is applied throughout. It is therefore a consistent rule for comparing portfolios rather than a forecast of execution costs.", "j")

CAP("Table 7.1", "Symbols used in Section 7")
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


H2("7.3 A Worked Example: Propane")
P("*A trade that costs nothing extra in a small portfolio can be expensive in a large one.* Consider first a market that trades USD 100 of a good a day, with a daily volatility of 2%. A purchase of USD 5 is 5% of the day's volume and pays only the flat cost. A purchase of USD 20 is 20% of the volume, 10 percentage points above the threshold, and pays an extra 20 × 1 × 0.02 × √0.10 = USD 0.13, about 25 times the flat cost of USD 0.005.", "j")
P(f"Propane works the same way at a larger scale. Its 12-month strip traded on average {EX['adv']:,.0f} contracts a day in 2025, each of {EX['mult']:,.0f} gallons at USD {EX['price']:.2f} a gallon, so that V ≈ USD {EX['V']/1e6:,.0f} million. In an NGL portfolio of USD 500 million with four products in equal shares, one unit of one Propane signal is N = USD {c5['unit']/1e6:.0f} million. On 8 November 2024 Carry and Carry-Momentum both flipped from short to long, and the net position of the five signals moved from {EX['S_prev']:.0f} to +{EX['S_now']:.0f} units, a trade of Q = USD {c5['Q']/1e6:.0f} million:", "j", after=3)
BUL(f"participation Φ = {c5['Q']/1e6:.0f} / {EX['V']/1e6:,.0f} = {c5['P']*100:.1f}%, so that E = {c5['E']*100:.1f}% and √E = {c5['sqrtE']:.3f};")
BUL(f"with a trailing daily volatility of {EX['sigma']*100:.2f}% and Y = 1, the extra cost is {EX['sigma']*100:.2f}% × {c5['sqrtE']:.3f} = {c5['rate']*100:.2f}% of the traded value;")
BUL(f"the penalty is USD {c5['pen']/1e3:,.0f} thousand against a flat cost of USD {c5['flat']/1e3:,.0f} thousand, or {c5['pen_bps_of_C']:.1f} against {c5['flat_bps_of_C']:.1f} basis points of the portfolio on that day.")
P(f"In an NGL portfolio of USD 100 million the same signals trade USD {c1['Q']/1e6:.0f} million, a participation of {c1['P']*100:.1f}%, and pay only the flat cost. The penalty therefore separates portfolios by size rather than by signal, and it falls on the days on which several signals change together.", "j")

H2("7.4 Results")
P("*The flat cost trims every premium; the penalty reorders the portfolios* (Table 7.2 and Figure 7.2). A flat cost of 5 basis points lowers the IR of each portfolio by less than 0.1 and leaves the ranking found before costs unchanged. The penalty does not touch Petroleum at any size tested and affects Gas and Emissions only at USD 1 billion, almost entirely through UK Gas, its thinnest market. NGL, by contrast, loses most of its premium at USD 100 million and all of it at USD 250 million. The best portfolio therefore depends on capital: at USD 100 million the portfolio of all three buckets leads with an IR of 1.19, whereas from USD 250 million Petroleum combined with Gas and Emissions leads with 0.97, ahead of the three-bucket portfolio at 0.90 and only slightly ahead of Petroleum alone at 0.95.", "j")
CAP("Table 7.2", "Information ratio of the energy portfolios by cost layer, 2012–2026")
rows = [["Portfolio", "No cost", "5 bps", "Penalty, USD 100M", "Penalty, USD 250M", "Penalty, USD 500M"]]
for k, vv in T71.items():
    rows.append([k] + [("neg." if x <= 0 else f"{x:.2f}") for x in vv])
TABLE(rows, [2.0, 0.8, 0.7, 1.0, 1.0, 1.0], aligns=["l", "c", "c", "c", "c", "c"], size=9)
NOTE("Notes: equal weight across signals, products and buckets. The penalty columns include the flat cost of 5 basis points and use a participation threshold of 10%; capital is that of the portfolio itself. “neg.”: information ratio below zero.")
FIG(f"{D}/fig_7_2_capital_v3.png", 6.0)
CAP("Figure 7.2", "Information ratio against portfolio capital, flat cost of 5 basis points plus the market-impact penalty")
P("The ranking survives two checks reported in the appendix. A participation threshold of 5% makes the penalty harsher without changing the order of the portfolios, and with flat costs of 10 and 20 basis points every energy portfolio keeps a premium, the lowest IR being 0.41 for Gas and Emissions at 20 basis points. The impact coefficient Y was not varied; a smaller value would soften the loss in NGL and move the capital at which it stops paying.", "j")

H2("7.5 Where the Penalty Falls")
P("*Within NGL the penalty falls almost entirely on two products* (Table 7.3). At USD 250 million, Ethane and Natural Gasoline, the two markets that trade about USD 50 million a day, cost the portfolio about 21 percentage points of capital a year between them, more than the 14% a year that NGL earns before the penalty. Butane costs about 2 points and Propane, the deepest NGL market, almost nothing. The capacity limit therefore belongs to individual products rather than to the bucket as a whole, a distinction that matters for the choice of portfolio in Section 8.", "j")
CAP("Table 7.3", "Annual cost of the penalty by NGL product, per cent of the portfolio's capital, 2012–2026")
TABLE([
    ["Product", "USD 100M", "USD 250M", "USD 500M"],
    ["Ethane", "5.9", "11.3", "14.9"],
    ["Natural Gasoline", "4.9", "9.3", "12.2"],
    ["Butane", "0.1", "2.0", "4.5"],
    ["Propane", "0.0", "0.1", "0.7"],
], [2.2, 1.3, 1.3, 1.3], aligns=["l", "c", "c", "c"], size=9)
NOTE("Notes: NGL portfolio of four products in equal shares, penalty above 10% of a day's volume; the costs add up, approximately, to the fall in the portfolio's return between the 5 bps and penalty cases of Table 7.2.")

H2("7.6 Summary")
P("*Capacity, not existence, separates the energy markets.* The flat cost trims every premium by a similar small amount and leaves the ranking of Section 6 intact. The market-impact penalty does not. It leaves Petroleum untouched, reaches Gas and Emissions only at the largest size, and removes the NGL premium from USD 250 million, because Ethane and Natural Gasoline cannot absorb the trades of a large portfolio. The portfolio that is best before costs is therefore best only at small capital; for larger portfolios, Petroleum combined with Gas and Emissions is the more robust choice. Section 8 draws these results together.", "j")

exec(compile(tail, "tail", "exec"), g)
