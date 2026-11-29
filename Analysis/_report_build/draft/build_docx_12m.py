"""Abstract and Introduction in the CQL storytelling style (voice "we", "information ratio") -> Risk_Premia_Draft_S1_S2_cql.docx.
Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_12m.py"""
D = "Analysis/_report_build/draft"
src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, doc, SRC = g["P"], g["H1"], g["H2"], g["doc"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S1_S2_cql.docx"

# the verified reference texts of the first draft of the introduction
old = open(f"{D}/build_docx_12.py", encoding="utf-8").read()
block = old[old.index("SRC.update({"):old.index("})\n", old.index("SRC.update({")) + 2]
exec(block, {"SRC": SRC})

H1("1. Abstract")
P("This study asks where commodity risk premia work, and how much capital can harvest them. We apply five rule-based signals (Momentum, Carry, Carry-Momentum, Value and Skewness) to 27 futures products from 2012 to 2026, first in four classical asset classes and then inside energy. Only energy earns a premium. Base metals, precious metals and agriculture do not, which is consistent with the theory of storage, under which the futures curve carries information where inventories are costly to hold. Splitting energy into Petroleum, Gas and Emissions, and natural gas liquids (NGL) shows that all three earn a premium, that NGL earns the most and the most evenly, and that it is only partly correlated with the others. NGL markets, however, are also the thinnest. With a liquidity metric and a square-root market-impact penalty, we find that NGL loses most of its premium at USD 100 million of capital and all of it at USD 250 million, that the loss falls on its thinnest products, and that Petroleum combined with Gas and Emissions is the portfolio that carries large capital. The premium in energy is real, but its capacity, not its existence, separates the markets.", "j")

H1("2. Introduction")
P("Economists have argued for nearly a century about why commodity futures might pay the people who trade them. Two ideas have survived the argument. We start with them, because the signals that we test are their practical expression.", "j")

H2("Two ideas about why commodity futures pay")
P("The first idea is the theory of storage. Picture a warehouse. When stocks are scarce, holding the physical good is valuable, and nearby futures contracts trade above deferred ones. When stocks are ample, the curve slopes upwards, and its shape reflects little more than the cost of storing the good{fn:fnstorage}. The curve is therefore a window onto inventories. The second idea is the hedging pressure hypothesis, which starts from the other side of the trade. Producers and consumers buy insurance against price moves in the futures market, and the speculators who sell it expect to be paid{fn:fnhedging}.", "j")
P("Both ideas imply that returns can be forecast from the shape of the curve and from past prices, and that long and short positions built on such forecasts need not depend on whether prices rise or fall{fn:fnfactors}. Practitioners turned them into rules: Momentum follows the trend, Carry reads the slope of the curve, Carry-Momentum reads how the slope is changing, and Value bets on a return to a long-run price. A third line of work adds the distribution of returns. If investors overpay for lottery-like payoffs, products with negatively skewed returns earn a premium, which gives a fifth rule, Skewness{fn:fnskewness}.", "j")

H2("What we know, and what is missing")
P("The evidence depends on where it is sought. Fernandez-Perez, Fuertes and Miffre study energy futures and find premia of roughly 8% and 12% a year from hedgers' net positions and roll yield, with the portfolio that weights all signals equally the most effective{fn:fnenergy}. Bogorad revisits the classical signals on a wider and more recent set of energy contracts and finds that some premia in the traditional benchmark contracts have weakened, while others persist or re-emerge in newly liquid markets{fn:fnbogorad}. Fan, Li, Qiao and Zhang forecast commodity returns with 81 variables and find that predictive power is spread across inventory, hedging and liquidity effects, whose importance changes over time{fn:fnfan}. From the practitioner side, Bouchouev reports that in a diversified commodity risk premia portfolio the largest part of the profit typically comes from energy futures, while the other sectors mainly provide diversification{fn:fnbook}.", "j")
P("These studies leave two questions open. A study of one sector cannot show whether its premia are specific to that sector or general across commodities, and a market-wide forecasting exercise pools sectors whose economics differ. And a premium measured before costs, or at a flat cost, does not say how much capital it can carry. Markets within energy differ in depth by orders of magnitude, so the premium that is largest on paper need not be the one that can be traded.", "j")

H2("What we do")
P("We answer both questions with one set of fixed, rule-based signals applied to 27 futures products, in three steps. First, we apply the signals to four classical asset classes, energy, base metals, precious metals and agriculture, to find where a premium exists. Second, because only energy earns one, we split energy into three buckets by market structure, Petroleum, Gas and Emissions, and natural gas liquids (NGL), and compare their performance and correlations. Third, we use a liquidity metric and a square-root market-impact penalty to ask how much of each premium survives at realistic portfolio sizes. We measure performance throughout with the information ratio, the annualised return divided by the annualised volatility.", "j")

H2("What we find")
P("The results are concentrated. Energy is the only classical asset class that rewards the signals, and the classical portfolio has an information ratio of about half that of energy alone, because the asset classes without a premium dilute it. Inside energy all three buckets earn a premium, and NGL earns the most. But NGL is also the thinnest market. Once trading is priced, NGL loses most of its premium at USD 100 million of capital and all of it at USD 250 million, and the loss falls on its thinnest products, Ethane and Natural Gasoline. At small capital the portfolio of all three buckets is the best. From USD 250 million, Petroleum combined with Gas and Emissions is the best, because it is hardly touched by the penalty.", "j")
P("The study makes three contributions. First, the same signals, rules and sample are applied across four classical asset classes and three energy buckets, so that differences come from the market and not from the method. Second, the premium in each energy bucket is ranked after a liquidity penalty, which shows that the ranking changes with capital. Third, a portfolio lesson follows: standard petroleum, together with gas and emissions, is the base on which a large portfolio can be built, and NGL is worth holding only at small capital.", "j")
P("A word on how far to trust these results. They come from a historical backtest of fixed rules. No parameter is estimated or optimised on the data, so the sub-periods check stability and are not an out-of-sample test. The penalty uses one impact coefficient and 2025 trading volumes, so it ranks portfolios under one consistent rule and does not forecast execution costs.", "j")
P("The rest of the study follows the same path as the question. Section 3 describes the data and methodology. Section 4 reports the four classical asset classes, Section 5 explains why energy differs, and Section 6 compares the three energy buckets. Section 7 introduces the liquidity metric and the penalty, and Section 8 concludes.", "j")

exec(compile(tail, "tail", "exec"), g)
