"""Abstract and Introduction, version 5 (2026-12-05): abstract replaced by option D of Risk_Premia_Abstract_Conclusion_Options.docx
(user choice) and left unnumbered; 2.4 Main Findings shortened to one paragraph (2026-12-05, it repeated the abstract and conclusion); the Introduction text is unchanged (its numbers are shifted at assembly). Version 4 (2026-11-29): same manner as Sections 4-8 (finding-first italic topic sentences, numbered
subsections 2.1-2.5, one storyline that sets up the chain of Sections 4-8), updated to the findings of S4_v4, S5_v4, S6_v5, S7_v5, S8_v4
(curve-state result, passive-long comparison, robustness of the penalty ranking, Naphtha excluded on liquidity). Same 8 verified
footnotes as build_docx_12.py. -> Risk_Premia_Draft_S1_S2_v5.docx (earlier versions untouched).
Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_12v5.py"""
D = "Analysis/_report_build/draft"
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, SRC = g["P"], g["H1"], g["H2"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S1_S2_v5.docx"

old = open(f"{D}/build_docx_12.py", encoding="utf-8").read()
block = old[old.index("SRC.update({"):old.index("})\n", old.index("SRC.update({")) + 2]
exec(block, {"SRC": SRC})

H1("Abstract")
P("The theory of storage implies that futures curves carry information about returns where inventories are costly to hold. We examine whether commodity risk premia follow this pattern by applying five rule-based signals with the same rules to 27 futures products from 2012 to 2026. The signals earn a persistent premium in energy, whose stocks are expensive to carry and periodically run short, and little or none in metals, whose curves sit in contango on most days, or in crops, whose shortages are repaired by the next harvest. Inside energy, the premium is largest and most evenly earned in natural gas liquids, which have the clearest seasonal storage cycle; it is steady in petroleum and concentrated in the European gas crisis of 2021–2022. Storage explains where the premium arises, but liquidity decides how much of it can be collected. Under a square-root market-impact penalty, natural gas liquids lose most of their premium at USD 100 million of capital and all of it at USD 250 million, and the premium that survives at scale is that of petroleum combined with gas and emissions.", "j")

H1("2. Introduction")
P("An investor who follows rules rather than forecasts in commodity futures faces two questions. The first is where the premia that such rules collect actually exist: in every commodity, or only in some. The second is how much of a premium measured on paper survives once the portfolio has to trade in markets of finite depth. This study answers both with one set of signals, applied in the same way across the commodity complex and then inside energy.", "j")

H2("2.1 Why Commodity Futures Pay")
P("*Two ideas explain why commodity futures might pay the people who trade them, and our signals are their practical expression.* The first is the theory of storage. When stocks are scarce, holding the physical good is valuable and nearby futures contracts trade above deferred ones; when stocks are ample, the curve slopes upwards and its shape reflects little more than the cost of storing the good{fn:fnstorage}. The curve is therefore a window onto inventories. The second is the hedging pressure hypothesis, which starts from the other side of the trade: producers and consumers buy insurance against price moves in the futures market, and the speculators who sell it expect to be paid{fn:fnhedging}.", "j")
P("Both ideas imply that returns can be forecast from the shape of the curve and from past prices, and that long and short positions built on such forecasts need not depend on whether prices rise or fall{fn:fnfactors}. Practitioners turned them into rules. Momentum follows the trend, Carry reads the slope of the curve, Carry-Momentum reads how the slope is changing, and Value bets on a return to a long-run price. A third line of work adds the distribution of returns: if investors overpay for lottery-like payoffs, products with negatively skewed returns earn a premium, which gives a fifth rule, Skewness{fn:fnskewness}.", "j")

H2("2.2 What the Literature Leaves Open")
P("*The evidence for these premia is strongest in energy, but it leaves two questions open.* Fernandez-Perez et al. (2021) study energy futures and find premia of roughly 8% and 12% a year from hedgers' net positions and roll yield, with the portfolio that weights all signals equally the most effective{fn:fnenergy}. Bogorad (2025) revisits the classical signals on a wider and more recent set of energy contracts and finds that some premia in the traditional benchmark contracts have weakened, while others persist or re-emerge in newly liquid markets{fn:fnbogorad}. Fan et al. (2026) forecast commodity returns with 81 variables and find that predictive power is spread across inventory, hedging and liquidity effects whose importance changes over time{fn:fnfan}. From the practitioner side, Bouchouev (2023, p. 86) reports that in a diversified commodity risk premia portfolio the largest part of the profit typically comes from energy futures, while the other sectors mainly provide diversification{fn:fnbook}.", "j")
P("A study of one sector cannot show whether its premia are specific to that sector or general across commodities, and a market-wide forecasting exercise pools sectors whose economics differ.", "j")
P("A premium measured before costs, or at a flat cost, does not say how much capital it can carry either. Markets within energy differ in depth by more than three orders of magnitude, so the premium that is largest on paper need not be the one that can be traded.", "j")

H2("2.3 Our Approach")
P("*We hold the method fixed and let the market vary.* The same five signals, with the same rules and equal weights, are applied to 27 futures products in three steps. First, we apply them to four classical asset classes, energy, base metals, precious metals and agriculture, to find where a premium exists, and we ask why it exists there. Second, because only energy earns one, we split energy into three buckets by the way their goods are stored and traded, Petroleum, Gas and Emissions, and natural gas liquids (NGL), and compare their performance and correlations. Third, we introduce a liquidity metric and a market-impact penalty and ask how much of each premium survives at portfolio sizes from USD 100 million to USD 1 billion. We measure performance throughout with the information ratio (IR), the annualised return divided by the annualised volatility.", "j")
P("The results come from a historical backtest of fixed rules. No parameter is estimated or optimised on the data, so the sub-periods check the stability of the results but are not an out-of-sample test. The penalty rests on assumptions about the size of market impact and about market volume that are not calibrated to commodity swap markets; we vary each of them and report only the conclusions that hold across the variants.", "j")

H2("2.4 Main Findings")
P("*The premium is concentrated, first in energy and then in the deeper energy markets.* Energy is the only classical asset class that rewards the signals, a pattern consistent with the theory of storage, and inside energy all three buckets earn a premium: Petroleum steadily, Gas and Emissions mostly in the European gas crisis of 2021–2022, and NGL the most, and the most evenly over time. Liquidity reverses part of this ranking. NGL is also the thinnest market, and once trading is priced its premium is lost by USD 250 million of capital, almost entirely through Ethane and Natural Gasoline, so that from that size Petroleum combined with Gas and Emissions is the strongest energy portfolio.", "j")
P("The study makes three contributions. First, the same signals, rules and sample are applied across four classical asset classes and three energy buckets, so that differences in the results come from the markets and not from the method. Second, the premium in each energy bucket is ranked after a liquidity penalty, which shows that the ranking changes with capital and that the limit lies with individual products rather than whole buckets. Third, a portfolio lesson follows: standard petroleum, together with gas and emissions, is the base on which a large portfolio can be built, and NGL is worth holding only at small capital.", "j")

H2("2.5 Structure of the Report")
P("The report follows the path of the question. Section 3 describes the data and the methodology. Section 4 asks where the premium is, across the four classical asset classes, and Section 5 asks why it is in energy. Section 6 tests the storage explanation inside energy by comparing the three energy buckets, and Section 7 asks how much capital each premium can carry. Section 8 concludes.", "j")

exec(compile(tail, "tail", "exec"), g)
