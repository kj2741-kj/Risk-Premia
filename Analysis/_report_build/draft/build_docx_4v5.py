"""Section 4 (Section 3 of the report), version 5 (2026-12-11): v4 with the changes of Kartavya's Risk_Premia_Report_Full_v3.docx for the
mentor comments 1, 34, 36, 39 and 40: the asset-class table and the correlation table move from the appendix into the text (Tables 4.1 and
4.2, shown as 3.1 and 3.2), 4.3 is split into 4.3 Precious Metals and 4.4 Agriculture with the non-systematic drivers of each class and a
coffee hypothesis, and the Henry Hub bullet explains the short-side roll. Changes from his v3 (user, 2026-12-11): the lists of signal and
product IRs in 4.3 and 4.4 are left to the appendix tables, the coffee paragraph is shortened and says where the hypothesis fails, and the
three non-academic coffee sources are dropped (the coffee price comes from our own data). Appendix links are written inline with the OLD
appendix numbers; assemble_report.py renumbers them. Runs only inside assemble_report.py / record_calls.py."""
import json
D = "Analysis/_report_build/draft"
A = "Analysis/_report_build/appendix"
T = json.load(open(f"{A}/ap_tables.json", encoding="utf-8"))
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, CAP, FIG, TABLE, NOTE = g["P"], g["H1"], g["H2"], g["BUL"], g["CAP"], g["FIG"], g["TABLE"], g["NOTE"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S4_v5.docx"
L = lambda b, t: "[[ap:" + b + "|" + t + "]]"


def TAB_BODY(tid, label):
    t = T[tid]
    CAP(label, t["title"])
    TABLE([t["header"]] + t["rows"], t["widths"], aligns=["l"] + ["c"] * (len(t["header"]) - 1), size=t.get("size", 8.5))
    if t.get("note"):
        NOTE("Notes: " + t["note"])


H1("4. The Classical Portfolio: Four Asset Classes")
P("A conventional commodity allocation spreads money across four groups: energy, base metals, precious metals and agriculture. If risk premia were a general feature of commodity futures, a rules-based investor should find them in all four. We therefore apply the same five signals, with the same rules and equal weights, to each group, and we ask one question: where do they pay? Figure 4.1 gives the first answer. USD 100 invested in the energy portfolio in 2012 grows to roughly USD 400. The same amount in base metals ends about where it started, and in precious metals and agriculture it ends below.", "j")
FIG(f"{D}/fig_4_1_classes_v3.png", 6.2)
CAP("Figure 4.1", "Value of USD 100 invested in each classical asset class, five-signal equal-weight portfolios, before costs")
P("The difference is not the product of a single period. Figure 4.2 reports the information ratio (IR), the annualised return divided by the annualised volatility, of each portfolio over the full sample and the three sub-periods, and energy leads in each of them (Table 4.1).", "j")
FIG(f"{D}/fig_4_2_ir_periods_v4.png", 6.2)
CAP("Figure 4.2", "Information ratio of the four asset-class portfolios, full sample and sub-periods, before costs")
TAB_BODY("A1", "Table 4.1")

H2("4.1 Energy")
P("*Energy is the only asset class in which the signals earn a persistent premium.* Its portfolio has an IR of 0.83 from January 2012 to September 2026 and is positive in each of the three sub-periods. The return comes from Momentum, Carry and Carry-Momentum, which are profitable in all five contracts, with Carry-Momentum the strongest of the three (Figure 4.3). All three read the same underlying information. Oil supply and demand adjust slowly, so imbalances in inventories persist and appear as trends in prices and in the slope of the futures curve: Carry reads the slope, Carry-Momentum its change, and Momentum the trend in prices. The three signals are therefore positively correlated, and Momentum and Carry behave much like a single position (Table 4.2). Value, a bet that prices return to their five-year average, loses in four of the five contracts, since prices in so inelastic a market can stay away from any estimate of fair value for years. Value is, however, negatively correlated with Momentum and Carry, and the five-signal portfolio performs better with it than without it.", "j")
BUL(f"The premium is not confined to one contract. WTI, Brent, Heating Oil and RBOB each contribute between 19% and 32% of the portfolio's return, and each remains profitable when its best calendar year is excluded ({L('AppTabA4', 'Appendix Table A.4')}).")
BUL(f"Henry Hub is the exception. Its curve was in contango on about 70% of days, and its Carry and Carry-Momentum earn almost entirely on the short side, as a short position collects the roll, but the same signals lose on their long days and the five-signal portfolio of the contract earns an IR of only 0.03 ({L('AppTabB5', 'Appendix Table B.5')} and {L('AppTabA7', 'Table A.7')}; Section 5.2).")
BUL(f"Skewness is profitable in each of the four oil contracts over the full sample, but only after 2016 ({L('AppTabA7', 'Appendix Table A.7')}).")
FIG(f"{D}/fig_4_3_ir_signals.png", 6.2)
CAP("Figure 4.3", "Information ratio by signal and asset class, 2012–2026, before costs")
TAB_BODY("X1", "Table 4.2")             # mentor comment 36 (2026-12-11)

H2("4.2 Base Metals")
P(f"*Base metals carry a single premium, and it belongs to Value, the signal that fails in energy.* Like oil, the industrial metals are traded on deep exchange curves, yet the signals behave in the opposite way. Value is profitable in all four metals ({L('AppTabA8', 'Appendix Table A.8')}). This is consistent with a faster supply response in industrial metals than in oil: high prices may bring idle smelting capacity and scrap back to the market and low prices may push high-cost producers to curtail output, which would explain why prices that move far from their five-year average have tended to revert. We do not test this explanation. The same mean reversion works against Momentum, which loses in three of the four metals. Carry and Carry-Momentum add little, because the LME curves sat in contango on most days and seldom signalled scarcity. With one signal in five earning a premium, equal weighting dilutes Value, and the portfolio ends close to zero.", "j")
BUL(f"Aluminium is the strongest metal at the portfolio level, and Lead offsets most of its contribution ({L('AppTabA4', 'Appendix Table A.4')}).")
BUL("Lead has the most consistent Value result of the four metals, yet its five-signal portfolio loses because Momentum, Carry and Carry-Momentum all lose.")

H2("4.3 Precious Metals")
P(f"*Precious metals show no premium.* Their prices move mainly for reasons other than a shortage of stored metal. Gold is held mainly as a financial asset, and its price responds to interest rates, the dollar and central-bank buying (World Gold Council, 2026). Silver is also used in solar panels and electronics and is mined mostly as a by-product of lead, zinc, copper and gold (Silver Institute, 2025). Palladium is used chiefly in the catalytic converters of gasoline cars, and platinum and palladium are mined largely in South Africa and Russia (Johnson Matthey, 2026). The curves show the same: gold and silver were in contango on essentially every day of the sample ({L('AppTabA4', 'Appendix Table A.4')}). The portfolio of the four metals loses over the full sample and in two of the three sub-periods (Table 4.1). Momentum, Carry, Carry-Momentum and Value all lose, and only Skewness earns a small return ({L('AppTabA2', 'Appendix Table A.2')}), which disappears once each metal's best year is excluded.", "j")
BUL(f"Gold's signals lost in 2017 to 2021 and earned in 2022 to 2026, when its price rose about 2.3 times, a result that reflects a single rally rather than a premium ({L('AppFigA2', 'Appendix Figure A.2')}).")
BUL(f"Palladium is the weakest metal. Its curve was in contango on only 19% of days in 2017 to 2021, and its signals still lost ({L('AppTabA4', 'Appendix Table A.4')} and {L('AppTabA11', 'Table A.11')}).")

H2("4.4 Agriculture")
P(f"*Agriculture shows no premium either.* Crop prices are governed by weather and the annual harvest, and a supply shock is often absorbed by the next harvest, which denies Momentum, Carry and Carry-Momentum the persistence they need. Live Cattle is livestock and follows feedlot placements and a herd cycle of about ten years (Williams et al., 2025), yet its signals also lose, so a long cycle does not by itself produce a premium. The portfolio of the six products loses over the full sample and in two of the three sub-periods (Table 4.1). Every signal except Skewness loses ({L('AppTabA2', 'Appendix Table A.2')}), and Coffee is the only product whose five-signal portfolio is positive, and only just ({L('AppTabA3', 'Appendix Table A.3')}).", "j")
BUL(f"Live Cattle is the weakest of the 19 products, with negative performance in every sub-period ({L('AppTabA10', 'Appendix Table A.10')}).")
BUL(f"Coffee is the only agricultural product in which Momentum, Carry and Carry-Momentum are all profitable ({L('AppTabA10', 'Appendix Table A.10')}). One possible reason is that coffee is a tree crop: frost or drought in Brazil, its largest producer, damages the trees and not only one harvest, so a shortage can last several seasons. The evidence does not support this, however. The gains came in 2012 to 2021. After the Brazilian drought and frost of 2021 (International Coffee Organization, 2021) the curve moved into backwardation and the front-month price reached USD 4.39 per pound in February 2025, the highest in our sample, yet Carry and Carry-Momentum lost in 2022 to 2026, exactly when the shortage persisted ({L('AppTabA10', 'Appendix Table A.10')} and {L('AppTabA11', 'Table A.11')}). Without its best year, 2012, the five-signal portfolio is negative ({L('AppTabA4', 'Appendix Table A.4')}).")

H2("4.5 The Four-Class Portfolio")
P("*Diversification across the four asset classes reduces risk but not the dependence on energy.* Because the four portfolios are nearly uncorrelated (Table 4.3), the combined portfolio runs at about a third of the volatility of energy alone, yet its IR of 0.44 is also about half. " + f"Energy accounts for about 127% of the combined portfolio's cumulative return ({L('AppTabA6', 'Appendix Table A.6')}), while precious metals and agriculture subtract from it. What the four-asset-class portfolio earns is, in effect, an energy premium. The same five signals, applied with the same rules, pay in the oil contracts and not in Henry Hub, metals or agriculture, so the difference must lie in the markets rather than in the signals. It points to the economics of storage, which Section 5 examines.", "j")
TAB_BODY("A5", "Table 4.3")

exec(compile(tail, "tail", "exec"), g)
