"""Section 3, version 4 (2026-11-29): same manner as Sections 1-2 and 4-8 (opening that links to the design of Section 2.3, numbered
subsections in title case, finding-first italic topic sentences where a choice is explained), "information ratio" instead of "Sharpe ratio",
Table 3.2 with the F1-F3 short pair for TTF and UK Gas (2026-11-29 decision), storage footnote shortened (full citation in Section 2).
Every formula and parameter was checked against the engine on 2026-11-29: exec_shift (position = signal two days earlier), momentum_composite_position,
carry_zsum.carry_z / carry_slope_change / summed_signal, value_v1_position (F3; F2 for Precious and Agriculture; 1,260 days, 504 minimum, +-10%),
Skewness (252-day skew of the continuous log returns), run_regime_table._metrics (IR = compound annual return / volatility of simple returns).
-> Risk_Premia_Draft_S3_v4.docx (Risk_Premia_Draft_S3_S7.docx untouched). Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_3v4.py"""
D = "Analysis/_report_build/draft"
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, EQ, TABLE, CAP, NOTE, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["EQ"], g["TABLE"], g["CAP"], g["NOTE"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S3_v4.docx"
SRC["zscore"] = "The z-score is z(t) = ( s(t) − m(t) ) / v(t), where m(t) and v(t) are the mean and the standard deviation of the slope s over the past 252 observations. The denominator is therefore the volatility of the slope itself, not of prices."
SRC["skdef"] = "SK(t) is the sample skewness: the average cubed deviation of the daily log returns from their mean, divided by the cube of their standard deviation, with the usual small-sample adjustment."
SRC["storage"] = "Kaldor (1939), Working (1949) and Brennan (1958), cited in Section 2."

H1("3. Data and Methodology")
P("The design of the study rests on one principle: the method is held fixed and only the market varies, so that any difference in the results can be attributed to the market. Five rule-based signals are applied with identical rules to 27 futures products, grouped in two ways: into four classical asset classes, Energy, Base Metals, Precious Metals and Agriculture, and into three energy buckets, Petroleum, Gas and Emissions, and natural gas liquids (NGL). Each signal takes a position of +1 (long), 0 (flat) or −1 (short) in each product, and returns are combined from products to signals, from signals to a portfolio and from buckets to multi-bucket portfolios, always with equal weights. No parameter is estimated or optimised on the data. Costs are zero in Sections 4 to 6 and enter in Section 7.", "j")

# ---- 3.1 ----
H2("3.1 Data and Universe")
P("*The universe covers the four traditional commodity groups and, within energy, three markets with different storage economics.* Daily prices are Bloomberg generic futures series. For each product F1 denotes the nearest contract, F2 the next, and so on up to the longest tenor a signal requires. Table 3.1 lists the products and their exchanges. Henry Hub belongs both to the classical Energy asset class and to the Gas and Emissions bucket, and the four oil contracts of the classical asset class form the core of Petroleum, which adds Gas Oil. Naphtha is not used, because its market is too thin to trade (Section 7.7).", "j")
CAP("Table 3.1", "Asset classes, energy buckets and products")
TABLE([
    ["Group", "Products", "Exchange"],
    ["Energy (5)", "WTI, Brent, RBOB Gasoline, Heating Oil, Henry Hub", "NYMEX; ICE (Brent)"],
    ["Base Metals (4)", "Copper, Aluminium, Lead, Zinc", "LME"],
    ["Precious Metals (4)", "Gold, Silver, Platinum, Palladium", "COMEX (Gold, Silver); NYMEX (Platinum, Palladium)"],
    ["Agriculture (6)", "Corn, Wheat (SRW), Soybean, Live Cattle, Sugar No.11, Coffee C", "CBOT (Corn, Wheat, Soybean); CME (Live Cattle); ICE US (Sugar, Coffee)"],
    ["Petroleum (5)", "WTI, Brent, RBOB Gasoline, Heating Oil, Gas Oil (ICE Low Sulphur)", "NYMEX; ICE"],
    ["Gas and Emissions (4)", "Henry Hub, TTF, UK Gas (NBP), EUA carbon allowances", "NYMEX; ICE Endex (TTF, EUA); ICE Futures Europe (UK Gas)"],
    ["NGL (4)", "Ethane, Propane, Butane, Natural Gasoline", "CME Mont Belvieu swaps"],
], [1.45, 2.9, 2.15], size=9)
NOTE("Notes: all series end on 30 September 2026. The first four rows form the classical portfolio of Section 4; the last three rows are the energy buckets of Section 6.")
P("Results are reported from 1 January 2012 to 30 September 2026, for the full sample and for three sub-periods, 2012 to 2016, 2017 to 2021 and 2022 to 2026. Earlier history is used only to initialise signals with long look-back windows: each signal is computed on the full history of its product and the resulting returns are then cut to the reporting window.", "j")

# ---- 3.2 ----
H2("3.2 Contract Rolls and the Continuous Price Series")
P("*A position earns the return of the contract it actually holds, so each product needs a continuous price series that follows the held contract through its rolls.* Each contract is rolled on the fifth trading day of the month in which its last trade date falls. Let F1(t) and F2(t) be the settlement prices on day t of the nearest and the second generic contracts, and P(t) the level of the continuous series. Before the roll day the nearest contract is held; from the roll day to the last trade date the second contract is held; and on the first day after the last trade date the position moves to the contract that was second the day before:", "j")
EQ("P(t) = P(t−1) × F1(t) / F1(t−1)        before the roll day")
EQ("P(t) = P(t−1) × F2(t) / F2(t−1)        from the roll day to the last trade date")
EQ("P(t) = P(t−1) × F1(t) / F2(t−1)        on the first day after the last trade date")
P("The multiplicative construction keeps the series positive and preserves percentage moves across rolls. For the NGL swaps the first generic series is an average-price contract that does not reflect where a position would be traded, so the second and third generic contracts take the roles of the nearest and the second contract.", "j")

# ---- 3.3 ----
H2("3.3 Signals")
P("*Each signal is the practical expression of one source of commodity risk premia, and each is implemented with a delay that rules out look-ahead.* A signal computed from data to the close of day t is traded at the close of day t+1 and earns the return of day t+2. Writing π(t) for the position held over day t,", "j")
EQ("π(t) = signal(t − 2),")
P("with the position flat until the first signal exists. The same delay applies to every signal and product. Momentum, Carry and Carry-Momentum read how prices and the futures curve reflect scarce or ample inventories, the mechanism of the theory of storage{fn:storage}; Value bets on a return to a long-run price; and Skewness collects the premium for bearing crash-prone returns.", "j")
P("*Momentum.* Let MA(n) be the n-day simple moving average of the nearest-contract price. A crossover of a fast window m and a slow window n gives the signal sign(MA(m) − MA(n)). Three crossovers, (m, n) = (1, 20), (5, 60) and (20, 250), cover short, medium and long horizons, and the composite signal is the sign of their average, which is a majority vote{fn:momentum}:", "j")
EQ("Mom(t) = sign( ⅓ × Σ_{k} sign( MA(m_{k}) − MA(n_{k}) ) ),   k = 1, 2, 3")
P("*Carry.* For a pair of tenors the carry slope is the relative difference between the near and the far price, positive when the curve is backwardated and negative when it is in contango:", "j")
EQ("s(t) = ( F_{near}(t) − F_{far}(t) ) / F_{near}(t)")
P("For each pair, z(t) is the z-score of s(t) against the pair's own trailing 252 observations{fn:zscore}. Each product has a short and a long tenor pair (Table 3.2), and the Carry signal is the sign of the sum of the two z-scores{fn:carry}:", "j")
EQ("Carry(t) = sign( z_{short}(t) + z_{long}(t) )")
P("A long position is therefore held when the curve is more backwardated than is usual for the product, and a short position when it is less backwardated. On a day when a contract of a pair is not quoted, the previous day's position is kept.", "j")
P("*Carry-Momentum.* Whereas Carry reads the level of the slope, Carry-Momentum reads its direction{fn:cm}. With Δs(t) = s(t) − s(t−20) the change of the slope over 20 observations for each pair,", "j")
EQ("CM(t) = sign( Δs_{short}(t) + Δs_{long}(t) )")
P("so that a long position is held when the curve is becoming more backwardated.", "j")
P("*Value.* The Value contract is the third generic contract (F3), or the second (F2) for Precious Metals and Agriculture, whose contract cycles are sparse. Let P_{V}(t) be its price and MA_{5y}(t) its 1,260-observation, or about five-year, simple average, for which at least 504 observations are required{fn:value}. The deviation is", "j")
EQ("d(t) = ( P_{V}(t) − MA_{5y}(t) ) / MA_{5y}(t),")
P("and the signal is +1 if d(t) < −10%, −1 if d(t) > +10%, and 0 otherwise.", "j")
P("*Skewness.* Investors who prefer lottery-like payoffs overpay for positively skewed products, so negatively skewed products earn a premium{fn:skew}. We use a time-series version. With SK(t) the skewness of the daily log returns of the continuous series over the past 252 observations{fn:skdef},", "j")
EQ("Skew(t) = − sign( SK(t) ),")
P("so that a product is held long after crash-prone returns and short after spike-prone returns.", "j")
P("*The tenor pairs follow one rule: a short pair about two months apart where the contract cycle allows it, and a long pair about a year apart* (Table 3.2). Where contracts are listed less often, the nearest available contracts are used. The long pair of TTF joins the signal once its far contract is quoted and its z-score exists, from September 2014; before then TTF Carry uses the short pair alone.", "j")
CAP("Table 3.2", "Tenor pairs used by Carry and Carry-Momentum")
TABLE([
    ["Group", "Short pair", "Long pair"],
    ["Energy, Petroleum, Base Metals (incl. Henry Hub, Gas Oil)", "F1–F3", "F1–F13"],
    ["TTF, UK Gas", "F1–F3", "F1–F13"],
    ["EUA (quarterly contracts)", "F1–F2", "F1–F5"],
    ["NGL (Ethane, Propane, Butane, Natural Gasoline)", "F2–F4", "F2–F14"],
    ["Precious Metals", "F1–F2", "F1–F7 (Gold), F1–F6 (Silver), F1–F5 (Platinum, Palladium)"],
    ["Agriculture", "F1–F2", "F1–F6 (Corn, Wheat, Sugar, Coffee), F1–F7 (Soybean, Live Cattle)"],
], [3.0, 1.0, 2.5], size=9)
NOTE("Notes: EUA contracts are quarterly, so F1–F2 spans about three months and F1–F5 about a year. For the NGL swaps F2 is the first tradable contract (Section 3.2).")

# ---- 3.4 ----
H2("3.4 Returns and Performance Measures")
P("*Performance is measured by the information ratio of unfunded positions.* The daily log return of a position is its position times the change in the log of the continuous price, less the cost of trading, which is zero in Sections 4 to 6:", "j")
EQ("r(t) = π(t) × [ ln P(t) − ln P(t−1) ] − cost(t)")
P("Positions are unfunded: no collateral interest, financing cost or leverage is included, and each product carries one unit of notional exposure. The annualised return is (exp(252 × mean of r) − 1) × 100, and the annualised volatility is the standard deviation of the simple daily returns, exp(r) − 1, times √252. The information ratio (IR) is the annualised return divided by the annualised volatility. No risk-free rate is deducted, because the positions are unfunded and earn no collateral interest. The maximum drawdown is the largest peak-to-trough loss of cumulative value.", "j")

# ---- 3.5 ----
H2("3.5 Portfolio Construction")
P("*Portfolios are built in stages, always with equal weights, so that no weight is estimated from the data.* Within a bucket, the products are first combined with equal weights into one sleeve for each signal, on the dates common to all products. The five sleeves are then averaged into the bucket portfolio, and multi-bucket portfolios average their buckets on common dates. Equal weighting is the simplest way to combine the signals and has been found to be the most effective in energy futures{fn:ew}. As a check we also weight the sleeves by inverse volatility, so that sleeve i has weight", "j")
EQ("w(i,t) = [ 1 / σ(i,t) ] / Σⱼ [ 1 / σ(j,t) ]")
P("with σ(i,t) the standard deviation of the sleeve's daily returns over the 63 observations ending on day t−1. These results are reported in the appendix and do not change the conclusions.", "j")

# ---- 3.6 ----
H2("3.6 Transaction Costs and Liquidity")
P("*Costs are introduced only once the premia have been measured.* Sections 4 to 6 report returns before costs, so that the premium of each market is measured on its own terms. Section 7 then adds a flat cost of 5 basis points per round trip and a market-impact penalty that depends on the size of each trade relative to the market's daily volume. Both are charged on each product's net trade across its five signals, so that signals trading in opposite directions offset each other.", "j")

CAP("Table 3.3", "Symbols used in Section 3")
TABLE([
    ["Symbol", "Meaning"],
    ["t", "Trading day"],
    ["F1(t), F2(t)", "Settlement price of the nearest and second generic futures contract on day t"],
    ["F_{near}(t), F_{far}(t)", "Prices of the near and far contract of a tenor pair"],
    ["P(t)", "Level of the continuous (roll-adjusted) price series"],
    ["π(t)", "Position held over day t: +1 long, 0 flat, −1 short"],
    ["MA(n)", "n-day simple moving average of the nearest-contract price"],
    ["(mₖ, nₖ)", "Fast and slow window of crossover k: (1, 20), (5, 60), (20, 250)"],
    ["s(t)", "Carry slope of a tenor pair, relative price difference between near and far contract"],
    ["z(t)", "z-score of s(t) over its trailing 252 observations"],
    ["Δs(t)", "Change of the carry slope over 20 observations, s(t) − s(t−20)"],
    ["P_{V}(t), d(t)", "Price of the Value contract and its relative deviation from its five-year average"],
    ["MA_{5y}(t)", "1,260-observation simple moving average of the Value contract"],
    ["SK(t)", "Skewness of daily log returns over the past 252 observations"],
    ["r(t)", "Daily log return of a position"],
    ["w(i,t), σ(i,t)", "Weight of sleeve i and its trailing 63-day volatility (appendix)"],
], [1.5, 5.0], size=9, aligns=["l", "l"])

exec(compile(tail, "tail", "exec"), g)
