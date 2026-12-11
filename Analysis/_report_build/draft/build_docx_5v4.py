"""Section 5, version 4 (2026-11-29): numbered subsections 5.1-5.4 and one storyline (picks up the hook of Section 4, ends with the
hook into Section 6). Text of v3 kept, with an opening and a summary added. Figure 5.1 = existing fig_5_1_contango_v3.png.
-> Risk_Premia_Draft_S5_v4.docx (v3 untouched). Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_5v4.py"""
D = "Analysis/_report_build/draft"
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, BUL, CAP, FIG, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["CAP"], g["FIG"], g["SRC"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_S5_v4.docx"
SRC.update({
    "storagefive": "Kaldor (1939), Working (1949) and Brennan (1958), cited in Section 2. Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013), “The Fundamentals of Commodity Futures Returns”, *Review of Finance* 17(1), 35–105, show that the convenience yield is a decreasing, nonlinear function of inventories and that the futures basis and past returns reflect the state of inventories.",
    "cqlstorage": "Bouchouev, I. (2026), “An Introduction to the Theory of Storage”, CQL Working Paper No. 3, Carnegie Mellon University Commodities Quant Lab, November 2026, pp. 3–4. The terms “stock-out” and “tank tops” are his.",
    "cqlshort": "Bouchouev (2026), pp. 3–4, cited above.",
    "vbmomentum": "Bouchouev, I. (2023), *Virtual Barrels: Quantitative Trading in the Oil Market*, Springer, pp. 87–88 on momentum and pp. 97–98 on carry.",
    "vbprofit": "Bouchouev (2023), p. 86; on Value (p. 83) he argues that betting on mean reversion in oil futures is not viable because of the headwind of negative carry.",
})

H1("5. Why Energy? Storage and the Information in the Curve")
P("Section 4 found a persistent premium in the oil contracts and none in Henry Hub natural gas, metals or crops, although the signals and their rules were the same everywhere. The explanation must therefore lie in the markets themselves, and the feature that most clearly separates them is the cost of storing the physical good.", "j")

H2("5.1 Storage and the Futures Curve")
P("*The signals pay where the futures curve carries information about inventories, and how much it carries depends on how costly the good is to store.* Under the theory of storage, scarce stocks make the physical good valuable to hold, so nearby contracts trade above deferred ones, a shape known as backwardation. When stocks are ample, storage and financing costs dominate and the curve slopes upwards, a shape known as contango{fn:storagefive}. The theory has names for the two extremes: a stock-out, when inventories run out and the price can rise without limit, and tank tops, when storage is full and the price can collapse{fn:cqlstorage}. Between these boundaries storage absorbs shocks and the curve says little; close to them it becomes informative. Each of our signals reads a different side of this mechanism. Carry reads the state of inventories through the slope of the curve, Carry-Momentum reads how that state is changing, and Momentum reads the price trend that follows when supply and demand are slow to adjust and an imbalance in inventories persists{fn:vbmomentum}.", "j")

H2("5.2 What the Curves Show")
P("*Storage binds more often in energy than in metals or crops.* Metals and agricultural goods are easier to store than energy products, which is why early research on storage concentrated on stock-outs, whereas in energy limited capacity in tanks, pipelines and caverns also makes inventories hard to carry when supply is excessive{fn:cqlshort}. The curves bear this out (Figure 5.1). The oil curves were in backwardation on most days of the sample and in contango on only a fifth to a third of them, the profile of a market whose stocks run short from time to time. Gold, silver and platinum were in contango on essentially every day, as expected of metals held largely as financial assets, whose curves price the cost of financing the stock rather than its scarcity. The industrial metals sit in between, closer to the precious metals than to oil.", "j")
FIG(f"{D}/fig_5_1_contango_v3.png", 5.4)
CAP("Figure 5.1", "Share of days in contango (nearest contract below the contract about a year out) by product, 2012–2026")
P("*The exceptions point the same way, with one qualification.* The energy contract whose curve looks most like a metal's is also the one energy contract without a premium, while the crops show that the shape of the curve is not enough on its own.", "j", after=3)
BUL("Henry Hub was in contango on about 70% of days, far more often than the oil contracts, and it is the only energy contract in Section 4 that earns no premium.")
BUL("Soybean and Live Cattle switched between contango and backwardation about half the time and still earn nothing. In crops, backwardation is consistent with the harvest cycle, which repairs a shortage within a season, rather than with a lasting imbalance in inventories.")

H2("5.3 Value and the Practitioners' View")
P("*Practitioners observe the same concentration in energy.* In a diversified commodity risk premia portfolio the largest part of the profit is typically generated by energy futures, and the other sectors mainly provide diversification{fn:vbprofit}. The behaviour of Value fits the same explanation. The spot price of oil may revert to a long-run level, but a futures position that bets on it has to bear the carry of the curve, and in energy Value does not perform on its own. In base metals, where the curve seldom signals scarcity and supply responds faster, the same bet on reversion is the one signal that pays.", "j")

H2("5.4 Summary")
P("*The evidence supports the storage explanation without proving it.* We do not measure inventories, so storage remains an explanation that fits the pattern of results rather than a variable that we estimate. It does, however, make a prediction that can be checked within energy. Crude oil and refined products, natural gas and carbon allowances, and natural gas liquids differ in the cost, capacity and seasonality of storage, and if storage drives the premium, their premia should differ accordingly. Section 6 tests this prediction by splitting energy into three buckets.", "j")

exec(compile(tail, "tail", "exec"), g)
