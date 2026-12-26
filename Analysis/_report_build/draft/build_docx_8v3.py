"""Section 8, version 3 (manner of Sections 4-7 v3) -> Risk_Premia_Draft_S8_v3.docx.
Run from the repo root (after make_figs.py):  python -I Analysis/_report_build/draft/build_docx_8v3.py"""
import json
D = "Analysis/_report_build/draft"
T71 = json.load(open(f"{D}/table_7_1.json"))

src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, TABLE, CAP, NOTE = g["P"], g["H1"], g["TABLE"], g["CAP"], g["NOTE"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S8_v3.docx"

# best energy portfolio at each capital (layers: 2 = USD 100M, 3 = 250M, 4 = 500M), checked against the text
best = {cap: max(T71, key=lambda k: T71[k][j]) for j, cap in ((2, "USD 100 million"), (3, "USD 250 million"), (4, "USD 500 million"))}
assert best == {"USD 100 million": "All three buckets", "USD 250 million": "Petroleum + Gas and Emissions", "USD 500 million": "Petroleum + Gas and Emissions"}

H1("8. Conclusion")
P("*Commodity risk premia are not a general feature of commodity futures; in our sample they are an energy phenomenon.* Five fixed signals applied to 27 futures products from 2012 to 2026 earn a persistent premium in energy and little or nothing in base metals, precious metals and agriculture. The classical four-asset-class portfolio therefore earns, in effect, an energy premium diluted by the other three, with an information ratio about half that of energy alone. The pattern is consistent with the theory of storage: where holding the physical good is costly and inventories persist, the futures curve and the price trend carry information that Carry, Carry-Momentum and Momentum can exploit, whereas the curves of metals and crops say less about scarcity.", "j")
P("*Within energy, the premium differs with the structure of each market.* Petroleum earns the steadiest premium, Gas and Emissions the most uneven, concentrated in European gas and in 2017 to 2021, and NGL the largest and the most evenly earned across years. Because the three buckets are only partly correlated, the portfolio that holds all three has the highest information ratio before costs.", "j")
P("*Capacity, not existence, separates the energy markets.* Once trading is priced with a square-root market-impact penalty, NGL loses most of its premium at USD 100 million of capital and all of it at USD 250 million, while Petroleum and Gas and Emissions are hardly affected. The loss is concentrated in Ethane and Natural Gasoline, the two thinnest markets, whereas Propane and Butane remain tradable at far larger sizes. Naphtha, thinner still, is excluded from the study. As a result, the best energy portfolio depends on the capital it has to carry (Table 8.1).", "j")
CAP("Table 8.1", "Best energy portfolio by capital, after the flat cost and the market-impact penalty")
rows = [["Capital", "Best portfolio", "Information ratio"]]
for j, cap in ((2, "USD 100 million"), (3, "USD 250 million"), (4, "USD 500 million")):
    rows.append([cap, best[cap], f"{T71[best[cap]][j]:.2f}"])
TABLE(rows, [1.8, 3.2, 1.5], aligns=["l", "l", "c"], size=9)
NOTE("Notes: from Table 7.1; equal weight across signals, products and buckets; penalty above 10% of a day's volume; capital is that of the portfolio itself.")
P("*The practical implication depends on the size of the portfolio.* At small capital, NGL improves an energy portfolio and is worth holding. At larger capital, standard petroleum together with gas and emissions is the base on which a portfolio can be built, and NGL no longer pays for its illiquidity. Because the capacity limit lies with individual products rather than with the bucket, a portfolio that holds only the deeper NGL products might carry more capital, a possibility that we have not tested.", "j")
P("*Three simplifications qualify these conclusions.* First, the penalty uses a single impact coefficient that is neither calibrated to commodity swap markets nor varied, assumes that each trade is completed within a day, and applies 2025 trading volumes to the whole sample; it ranks portfolios under one consistent rule but does not forecast execution costs, and the capital at which NGL stops paying could move. Second, the exclusion of Naphtha relies on current liquidity in a backtest that begins in 2012. Third, the link to storage is an explanation that fits the results rather than a test, since inventories are not measured. More generally, the results come from a historical backtest of fixed rules in which no parameter is estimated or optimised, so the sub-periods check the stability of the results but are not an out-of-sample test.", "j")
P("*Each simplification points to further work.* The impact coefficient can be calibrated and varied, trades can be spread over several days, liquidity can be allowed to change through time, capacity can be set product by product, and the storage explanation can be tested directly with inventory data. The premium in energy is real; what these extensions would refine is how much of it a portfolio of a given size can keep.", "j")

exec(compile(tail, "tail", "exec"), g)
