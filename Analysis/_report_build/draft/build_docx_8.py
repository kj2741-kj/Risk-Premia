"""Draft of Section 8 (Conclusion) -> Risk_Premia_Draft_S8.docx. Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_8.py"""
src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, BUL, doc = g["P"], g["H1"], g["BUL"], g["doc"]
g["OUTFILE"] = "Analysis/_report_build/draft/Risk_Premia_Draft_S8.docx"

H1("8. Conclusion")
P("This study asked where commodity risk premia work and how much capital can harvest them. Five fixed signals were applied to 27 futures products, and three answers emerged.", "j")
P("*The premium is not general.* Of the four classical asset classes only Energy rewards the signals. Base Metals, Precious Metals and Agriculture earn little or nothing, so the classical portfolio is the performance of its Energy component, diluted by the rest. The pattern fits the theory of storage: where holding the physical commodity is costly and inventories persist, the curve and the trend carry information, and the signals that read them are rewarded.", "j")
P("*Inside energy the premium differs by market.* Petroleum, Gas and Emissions, and NGL all earn a premium. NGL earns the most and is only partly correlated with the others, so before costs the best portfolio is the one that holds all three buckets. Petroleum is the steadiest, and Gas and Emissions is the most uneven and depends on European gas.", "j")
P("*Capacity changes the ranking.* NGL markets trade a small fraction of the volume of the oil markets. Once trading is priced with a square-root market-impact penalty, NGL loses most of its premium at USD 100 million of capital and all of it at USD 250 million, while Petroleum and Gas and Emissions are hardly affected. The portfolio of all three buckets is best at small capital; from USD 250 million, Petroleum combined with Gas and Emissions is best. Naphtha, which is thinner still, cannot be justified and is excluded. In practice this means:", "j", after=3)
BUL("At small capital, NGL improves an energy portfolio and is worth holding.")
BUL("At larger capital, standard petroleum, together with gas and emissions, is the base on which a portfolio can be built, and NGL no longer pays for its illiquidity.")
P("These conclusions rest on a historical backtest of fixed rules and should be read with three limits in mind. The penalty uses one impact coefficient that is not calibrated to commodity swaps, assumes each trade is completed within a day, and applies 2025 trading volumes to the whole sample. The choice to exclude Naphtha uses today's liquidity in a backtest that starts in 2012. And the link to storage is an explanation that fits the results, not a test, because inventories are not measured. Natural extensions are to calibrate the impact coefficient, to allow trades to be spread over several days, to use liquidity that varies through time, and to test the storage explanation directly with inventory data.", "j")
P("The premium in energy is real, but it is capacity, not existence, that separates its markets: the same signals that earn the largest premium in NGL are the ones its markets can least absorb, and the oil and gas markets that can carry large capital earn a smaller premium that holds up as capital grows.", "j")

exec(compile(tail, "tail", "exec"), g)
