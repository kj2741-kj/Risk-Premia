"""Section 4, version 4 (2026-11-29): numbered subsections and one storyline. Text = the user-edited Risk_Premia_Draft_S4_v3.docx
(edited in Word 2026-11-29), with subsection headings, finding-first topic sentences and transitions added, and the repeated
'financial assets' sentence in the precious-metals paragraph merged. Figures are the existing v3 files (not rebuilt here).
-> Risk_Premia_Draft_S4_v4.docx (v3 untouched). Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_4v4.py"""
D = "Analysis/_report_build/draft"
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, CAP, FIG = g["P"], g["H1"], g["H2"], g["BUL"], g["CAP"], g["FIG"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S4_v4.docx"

H1("4. The Classical Portfolio: Four Asset Classes")
P("A conventional commodity allocation spreads money across four groups: energy, base metals, precious metals and agriculture. If risk premia were a general feature of commodity futures, a rules-based investor should find them in all four. We therefore apply the same five signals, with the same rules and equal weights, to each group, and we ask one question: where do they pay? Figure 4.1 gives the first answer. USD 100 invested in the energy portfolio in 2012 grows to roughly USD 400. The same amount in base metals ends about where it started, and in precious metals and agriculture it ends below.", "j")
FIG(f"{D}/fig_4_1_classes_v3.png", 6.2)
CAP("Figure 4.1", "Value of USD 100 invested in each classical asset class, five-signal equal-weight portfolios, before costs")
P("The difference is not the product of a single period. Figure 4.2 reports the information ratio (IR), the annualised return divided by the annualised volatility, of each portfolio over the full sample and the three sub-periods, and energy leads in each of them.", "j")
FIG(f"{D}/fig_4_2_ir_periods_v4.png", 6.2)
CAP("Figure 4.2", "Information ratio of the four asset-class portfolios, full sample and sub-periods, before costs")

H2("4.1 Energy")
P("*Energy is the only asset class in which the signals earn a persistent premium.* Its portfolio has an IR of 0.83 from January 2012 to September 2026 and is positive in each of the three sub-periods. The return comes from Momentum, Carry and Carry-Momentum, which are profitable in all five contracts, with Carry-Momentum the strongest of the three (Figure 4.3). All three read the same underlying information. Oil supply and demand adjust slowly, so imbalances in inventories persist and appear as trends in prices and in the slope of the futures curve: Carry reads the slope, Carry-Momentum its change, and Momentum the trend in prices. The three signals are therefore positively correlated, and Momentum and Carry behave much like a single position. Value, a bet that prices return to their five-year average, loses in four of the five contracts, since prices in so inelastic a market can stay away from any estimate of fair value for years. Value is, however, negatively correlated with Momentum and Carry, and the five-signal portfolio performs better with it than without it.", "j")
BUL("The premium is not confined to one contract. WTI, Brent, Heating Oil and RBOB each contribute between a fifth and a third of the portfolio's return, and each remains profitable when its best calendar year is excluded.")
BUL("Henry Hub is the exception. Its curve was in contango on about 70% of days, its Carry and Carry-Momentum earn almost entirely on the short side, and the contract adds no premium.")
BUL("Skewness is profitable in each of the four oil contracts over the full sample, but only after 2016.")
FIG(f"{D}/fig_4_3_ir_signals.png", 6.2)
CAP("Figure 4.3", "Information ratio by signal and asset class, 2012–2026, before costs")

H2("4.2 Base Metals")
P("*Base metals carry a single premium, and it belongs to Value, the signal that fails in energy.* Like oil, the industrial metals are traded on deep exchange curves, yet the signals behave in the opposite way. Value is profitable in all four metals. This is consistent with a faster supply response in industrial metals than in oil: high prices bring idle smelting capacity and scrap back to the market, low prices push high-cost producers to curtail output, and prices that move far from their five-year average have tended to revert. The same mean reversion works against Momentum, which loses in three of the four metals. Carry and Carry-Momentum add little, because the LME curves sat in contango on most days and seldom signalled scarcity. With one signal in five earning a premium, equal weighting dilutes Value, and the portfolio ends close to zero.", "j")
BUL("Aluminium is the strongest metal at the portfolio level, and Lead offsets most of its contribution.")
BUL("Lead has the most consistent Value result of the four metals, yet its five-signal portfolio loses because Momentum, Carry and Carry-Momentum all lose.")

H2("4.3 Precious Metals and Agriculture")
P("*Precious metals and agriculture show no premium.* Momentum and Value lose in most products of both groups, and no signal pays consistently across products. In precious metals the futures curve carries little information about physical scarcity: gold and silver were in contango on essentially every day of the sample, as one would expect of metals held largely as financial assets, whose curves price the cost of financing a stored asset. Agricultural prices are governed by weather and the crop cycle, and a supply shock is often absorbed by the next harvest, which denies Momentum, Carry and Carry-Momentum the persistence they need. Only Skewness earns a small return in both groups, and in precious metals that gain disappears once each metal's best year is excluded.", "j")
BUL("Gold's signals lost in 2017 to 2021 and earned in 2022 to 2026, when its price nearly doubled, a result that reflects a single rally rather than a premium.")
BUL("Live Cattle is the weakest of the 19 products, with negative performance in every sub-period.")
BUL("Coffee is the only agricultural product in which Momentum, Carry and Carry-Momentum are all profitable.")

H2("4.4 The Four-Class Portfolio")
P("*Diversification across the four asset classes reduces risk but not the dependence on energy.* Because the four portfolios are nearly uncorrelated, the combined portfolio runs at about a third of the volatility of energy alone, yet its IR of 0.44 is also about half. Energy accounts for about 127% of the combined portfolio's cumulative return, while precious metals and agriculture subtract from it. What the four-asset-class portfolio earns is, in effect, an energy premium. The same five signals, applied with the same rules, pay in the oil contracts and not in Henry Hub, metals or crops, so the difference must lie in the markets rather than in the signals. It points to the economics of storage, which Section 5 examines.", "j")

exec(compile(tail, "tail", "exec"), g)
