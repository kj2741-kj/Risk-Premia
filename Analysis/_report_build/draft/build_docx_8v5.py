"""Section 8 (Conclusion), version 5 (2026-12-05): option A of Risk_Premia_Abstract_Conclusion_Options.docx (user choice):
three findings and one paragraph on limits, no subsections and no Table 8.1. Section numbers are shifted at assembly.
-> Risk_Premia_Draft_S8_v5.docx (v4 untouched). Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_8v5.py"""
D = "Analysis/_report_build/draft"
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1 = g["P"], g["H1"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S8_v5.docx"

H1("8. Conclusion")
P("We asked where commodity risk premia pay, why they pay there, and how much capital they can carry. The five signals and their rules were held fixed across 27 futures products from 2012 to 2026, so that differences in the results come from the markets rather than from the method. Three findings stand out.", "j")
P("*First, commodity risk premia are an energy phenomenon.* Energy is the only one of the four classical asset classes in which the signals earn a persistent premium, and the four-asset-class portfolio earns, in effect, an energy premium diluted by three classes without one. The pattern is consistent with the theory of storage: the signals pay where inventories are costly to hold and the futures curve reports their state, and not where the curve mainly prices the cost of financing a stock.", "j")
P("*Second, the energy premium differs with the storage economics of each market.* It is steady in petroleum, concentrated in European gas during the crisis of 2021 and 2022, and largest and most evenly earned in natural gas liquids, whose seasonal storage cycle is the clearest. The three buckets are only partly correlated, and their combination is not a disguised long position in energy: it is weakly related to a passive portfolio of the same contracts and gained in all three large price declines of the sample.", "j")
P("*Third, liquidity, not the signals, sets the size of the premium that can be collected.* Under a square-root market-impact penalty, natural gas liquids lose most of their premium at USD 100 million of capital and all of it at USD 250 million, while petroleum is untouched at every size. The best energy portfolio therefore depends on capital: all three buckets at small size, petroleum combined with gas and emissions from USD 250 million. The limit lies with individual products, Ethane and Natural Gasoline, rather than with the bucket as a whole.", "j")
P("These conclusions rest on a historical backtest of fixed rules, on a penalty whose parameters are not calibrated to commodity swap markets, and on a storage explanation that fits the results without measuring inventories. The capital at which natural gas liquids stop paying depends on the penalty's assumptions, but the direction of the result holds under every variant we test. Calibrating the penalty to execution data, allowing liquidity to change through time, sizing positions product by product and testing the storage link with inventory data would sharpen these estimates.", "j")

exec(compile(tail, "tail", "exec"), g)
