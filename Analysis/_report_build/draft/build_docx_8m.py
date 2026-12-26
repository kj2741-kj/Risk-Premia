"""Section 8 in the CQL storytelling style (voice "we", "information ratio") -> Risk_Premia_Draft_S8_cql.docx.
Run from the repo root (after make_figs.py):  python -I Analysis/_report_build/draft/build_docx_8m.py"""
import json
D = "Analysis/_report_build/draft"
T71 = json.load(open(f"{D}/table_7_1.json"))
HD = json.load(open(f"{D}/heads_46.json"))

src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, TABLE, CAP, NOTE, doc = g["P"], g["H1"], g["H2"], g["BUL"], g["TABLE"], g["CAP"], g["NOTE"], g["doc"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S8_cql.docx"

# best portfolio at each capital (layers: 0 none, 1 flat, 2 = 100M, 3 = 250M, 4 = 500M)
best = {}
for j, cap in ((2, "USD 100 million"), (3, "USD 250 million"), (4, "USD 500 million")):
    name = max(T71, key=lambda k: T71[k][j])
    best[cap] = (name, T71[name][j])
assert best["USD 100 million"][0] == "All three buckets" and best["USD 250 million"][0] == "Petroleum + Gas and Emissions" and best["USD 500 million"][0] == "Petroleum + Gas and Emissions"

H1("8. Conclusion: Energy Works, but Size Decides Where")
P("We began with a simple question: where do commodity risk premia work, and how much capital can harvest them? Five fixed signals, applied to 27 futures products with the same rules throughout, gave us three answers. This section collects them, says what we would do with them, and is plain about what we have not shown.", "j")

H2("Where the premium is")
P(f"Of the four classical asset classes, only energy rewards the signals. Base metals, precious metals and agriculture earn little or nothing, so the classical portfolio is, in effect, its energy component diluted by the rest: its information ratio is about half that of energy alone. We found a plausible reason in the warehouse. Where holding the physical good is costly and inventories persist, the futures curve and the price trend carry information, and the signals that read them are rewarded. Where storage is cheap or crops are reset every harvest, the curve has less to say. The pattern fits the theory of storage, though we did not measure inventories and so have not tested it.", "j")

H2("How the premium differs inside energy")
P("Petroleum, Gas and Emissions, and NGL all earn a premium, and they earn it differently. Petroleum is the steadiest. Gas and Emissions is the most uneven and depends on European gas. NGL earns the most, and it earns it most evenly across the years. The buckets are only partly correlated, so before costs the best portfolio is the one that holds all three.", "j")

H2("What can be traded")
P("A premium that cannot be traded is worth less than one that can. NGL markets trade a small fraction of the volume of the oil markets, and once we priced trading with a square-root market-impact penalty, the ranking changed with the size of the portfolio. NGL loses most of its premium at USD 100 million of capital and all of it at USD 250 million, while Petroleum and Gas and Emissions are hardly affected. The loss is concentrated in the thinnest NGL products, Ethane and Natural Gasoline. Propane and Butane are far more tradable, so the capacity limit seems to belong to products and not to buckets. Naphtha, which is thinner still, is excluded. Table 8.1 gives the answer to the question that Section 7 left open: which portfolio would we hold, and at what size?", "j")
CAP("Table 8.1", "The best energy portfolio by size of capital, after the flat cost and the penalty")
rows = [["Capital", "Best portfolio", "Information ratio"]]
for cap, (name, v) in best.items():
    rows.append([cap, name, f"{v:.2f}"])
TABLE(rows, [1.8, 3.2, 1.5], aligns=["l", "l", "c"], size=9)
NOTE("Notes: from Table 7.1; equal weight across signals, products and buckets; penalty above 10% of a day's volume; capital is that of the portfolio itself.")
P("At small capital, NGL improves an energy portfolio and is worth holding. At larger capital, standard petroleum together with gas and emissions is the base on which a portfolio can be built, and NGL no longer pays for its illiquidity.", "j")

H2("What we have not shown")
P("These conclusions come from a historical backtest of fixed rules, and three limits sit beside them.", "j", after=3)
BUL("*The penalty is deliberately simple.* It uses one impact coefficient that we did not calibrate to commodity swaps or vary, assumes that each trade is completed within a day, and applies 2025 trading volumes to the whole sample. It ranks portfolios under one consistent rule. It does not forecast execution costs, and the capital at which NGL stops paying could move.")
BUL("*The exclusion of Naphtha uses today's liquidity.* We apply it to a backtest that starts in 2012.")
BUL("*The storage link is an explanation, not a test.* We did not measure inventories, and the crops showed that the shape of the curve alone is not enough.")
P("No parameter was estimated or optimised on the data, so the sub-periods check stability. They are not an out-of-sample test.", "j")

H2("Where next")
P("Each limit points to a next step. The impact coefficient can be calibrated and varied, trades can be spread over several days, liquidity can be allowed to change through time, and capacity can be set product by product, so that Propane and Butane are not held back by Ethane. The storage explanation can be tested directly with inventory data. Each of these would sharpen the answer, and we have not shown that any of them leaves the main finding unchanged.", "j")
P("The premium in energy is real, but it is capacity, not existence, that separates its markets. The signals that earn the largest premium in NGL are the ones its markets can least absorb. The oil and gas markets that can carry large capital earn a smaller premium that holds up as capital grows.", "j")

exec(compile(tail, "tail", "exec"), g)
