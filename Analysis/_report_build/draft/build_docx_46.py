"""Draft of Sections 4 and 6 -> Risk_Premia_Draft_S4_S6.docx. Reuses the helpers and footnote writer of build_docx.py (same formatting as Sections 3 and 7).
Run from the repo root after make_figs46.py:  python -I Analysis/_report_build/draft/build_docx_46.py"""
import json
src = open("Analysis/_report_build/draft/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head = src[:src.index(HEAD_END)]
tail = src[src.index(TAIL_START):]
ns = {}
exec(compile(head, "head", "exec"), ns)
g = ns
P, H1, H2, BUL, TABLE, CAP, NOTE, FIG, doc, SRC = g["P"], g["H1"], g["H2"], g["BUL"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"], g["doc"], g["SRC"]
_TABLE = TABLE
def TABLE(*a, **k):
    t = _TABLE(*a, **k)
    for row in t.rows[:-1]:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
    return t
g["OUTFILE"] = "Analysis/_report_build/draft/Risk_Premia_Draft_S4_S6.docx"
D = "Analysis/_report_build/draft"
SRC["bogoradngl"] = "Bogorad, M. (n.d.), “Evaluating Trading Real Optionality Between NGLs and Petrochemicals”, unpublished M.S. paper, New York University, which describes NGLs as both energy sources and feedstocks for petrochemical production through fractionation, steam cracking and propane dehydrogenation."
T61 = json.load(open(f"{D}/table_6_1.json"))
HD = json.load(open(f"{D}/heads_46.json"))

from docx.enum.text import WD_ALIGN_PARAGRAPH
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Risk Premia in Commodity Futures: Where They Work and How Much Capital They Can Carry"); r.bold = True; r.font.size = g["Pt"](15)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Working draft, Sections 4 and 6 only. All results are before transaction costs, equal weighted, 2012 to September 2026."); r.italic = True; r.font.size = g["Pt"](10)

# ================================================================== SECTION 4
H1("4. The Classical Portfolio: Four Asset Classes")
P("The classical portfolio covers the four asset classes of a traditional commodity allocation: Energy, Base Metals, Precious Metals and Agriculture. Each is built as described in Section 3, from the five signals with equal weights and before costs. Figure 4.1 shows how USD 100 invested in each would have grown since 2012.", "j")
FIG(f"{D}/fig_4_1_classes.png", 6.2)
CAP("Figure 4.1", "Value of USD 100 invested in each classical asset class, five-signal equal-weight portfolios, before costs")
P(f"*Energy is the only asset class that earns a premium.* Its portfolio has a Sharpe ratio of {HD['energy']['Energy']:.2f} and roughly quadrupled the initial investment, while the other three finished close to where they started: Base Metals slightly above, Precious Metals and Agriculture below. Energy was positive in each of the three sub-periods (2012 to 2016, 2017 to 2021 and 2022 to 2026) and strongest in 2017 to 2021. The gains came in bursts, mainly in 2020 to 2022 and again in 2026, with flat years in between.", "j")
P("The premium comes from the signals that read the futures curve and the price trend (Figure 4.2):", "j", after=3)
BUL("Carry-Momentum is the strongest signal, followed by Momentum and Carry.")
BUL("Skewness adds a smaller premium.")
BUL("Value does not perform on its own. It moves against Momentum and Carry, however, and the five-signal portfolio does better with it than without it.")
FIG(f"{D}/fig_4_2_energy_signals.png", 5.2)
CAP("Figure 4.2", "Energy: Sharpe ratio by signal and for the five-signal portfolio, before costs (“neg.”: below zero)")
P("By product, WTI is the strongest, followed by Brent and Heating Oil, and RBOB earns its premium mainly from 2017 onwards. Henry Hub earns no premium and is the weak link of the class: its curve signals work, but its Skewness signal loses, and the two cancel.", "j")
P("*Base Metals show almost no premium.* Only Value works, in Lead and Zinc, and Momentum has negative performance in Copper and Lead. Aluminium has some trend and carry, but its result is not stable: it is positive in the first and last sub-periods and negative in between.", "j")
P("*Precious Metals show no premium.* Momentum and Carry-Momentum have negative performance and Value is flat; Skewness is the only signal with a small positive result. Palladium is the weakest of the four, with negative performance in Momentum, Carry and Carry-Momentum; Silver and Platinum are close to flat, and Gold's result changes sign from one sub-period to the next.", "j")
P("*Agriculture shows no premium and is the weakest class.* Only Skewness earns something, in Corn, Soybean and Wheat. Live Cattle has negative performance in every sub-period, Corn and Wheat are negative overall, and Coffee and Sugar are flat.", "j")
CAP("Table 4.1", "Where the signals work, by asset class")
TABLE([
    ["Asset class", "Premium?", "What works", "What does not"],
    ["Energy", "Yes", "Carry-Momentum, Momentum, Carry; Skewness (smaller)", "Value on its own; Henry Hub"],
    ["Base Metals", "Almost none", "Value (Lead, Zinc)", "Momentum (Copper, Lead); no stable result in the other signals"],
    ["Precious Metals", "No", "Skewness (small)", "Momentum and Carry-Momentum; Palladium weakest"],
    ["Agriculture", "No", "Skewness (Corn, Soybean, Wheat)", "Carry, Carry-Momentum, Value; Live Cattle in every sub-period"],
], [1.2, 0.9, 2.2, 2.2], size=9)
P(f"Combining the four asset classes with equal weights gives a Sharpe ratio of {HD['classical']:.2f}, about half that of Energy alone. Volatility falls, but the three asset classes without a premium dilute the return, so diversification does not make up for what they lack. The performance of the classical portfolio is the performance of its Energy component. Why Energy should differ from the other three is the subject of Section 5.", "j")

# ================================================================== SECTION 6
doc.add_page_break()
H1("6. Three Energy Buckets")
P("Energy is not one market. Its futures differ in what is stored, where they are priced and how deeply they trade, so the classical Energy portfolio is split into three buckets by market structure: Petroleum (crude oil and refined products), Gas and Emissions (US, European and UK natural gas and carbon allowances), and NGL (ethane, propane, butane and natural gasoline). Petroleum adds Gas Oil to the four oil products of the classical portfolio, and Henry Hub moves to Gas and Emissions. Naphtha is not used, because its market is too thin. Each bucket is built as in Section 3. Figure 6.3 shows the result by product, and the three subsections describe the buckets.", "j")

H2("6.1 Petroleum")
P(f"Petroleum earns a Sharpe ratio of {HD['energy']['Petroleum']:.2f} and is the steadiest of the three buckets: positive in every sub-period and strongest in 2017 to 2021. Carry-Momentum is again the strongest signal, followed by Momentum and Carry, and Skewness adds a smaller premium. Value does not perform on its own but improves the portfolio, as in the classical Energy portfolio.", "j")
BUL("*Gas Oil* is the strongest product and the strongest after 2022.")
BUL("*WTI and Heating Oil* are positive in every sub-period.")
BUL("*RBOB* earns its premium from 2017 onwards.")
BUL("*Brent* has weakened since 2022.")

H2("6.2 Gas and Emissions")
P(f"Gas and Emissions earns a Sharpe ratio of {HD['energy']['Gas and Emissions']:.2f} and is the most uneven bucket. The premium comes from European gas and was earned mostly in 2017 to 2021. Carry is the strongest signal, followed by Carry-Momentum, Skewness and Momentum. Skewness matters here: without it the bucket would be clearly weaker. Value has negative performance and reduces the performance of the portfolio, unlike in Petroleum and NGL.", "j")
BUL("*TTF* is the strongest product, followed by *UK Gas*, which has faded since 2022. The two move together and are largely one bet.")
BUL("*Henry Hub* earns no premium.")
BUL("*EUA* has negative performance; only Carry-Momentum has some value.")

H2("6.3 NGL")
P(f"NGL earns the highest Sharpe ratio of the three buckets, {HD['energy']['NGL']:.2f}, and is positive in every sub-period, again strongest in 2017 to 2021. NGLs are both energy sources and feedstocks for petrochemical production{{fn:bogoradngl}}. Momentum, Carry-Momentum and Carry all work well; Skewness and Value add little, although the portfolio is stronger with Value than without it.", "j")
BUL("*Butane* is the strongest product of the study, and *Propane* is close behind and the most consistent across sub-periods.")
BUL("*Ethane* earns a moderate premium, driven by Momentum.")
BUL("*Natural Gasoline* works through Carry-Momentum and earns its premium only from 2017 onwards.")
FIG(f"{D}/fig_6_3_products.png", 6.3)
CAP("Figure 6.3", "Sharpe ratio of the five-signal portfolio of each energy product, before costs (“neg.”: below zero)")

H2("6.4 Correlations")
P("The three buckets are far from identical, and the correlations show why (Figure 6.2). Petroleum products move together, with WTI and Brent the closest pair, so a Petroleum portfolio holds one large oil premium and not five independent ones. Gas and Emissions is the least connected: TTF and UK Gas move together, but Henry Hub and EUA are almost unrelated to everything else. NGL lies in between: Propane and Butane move together, Natural Gasoline follows crude oil, and Ethane is almost independent of oil.", "j")
FIG(f"{D}/fig_6_2_corr.png", 6.0)
CAP("Figure 6.2", "Correlation of the daily returns of the five-signal portfolios of the 13 energy products, 2012 to 2026, before costs")
P("Across buckets, the correlation is moderate between Petroleum and NGL and low between Gas and Emissions and either of the others. The premium in energy is also close to unrelated to the premia in Base Metals, Precious Metals and Agriculture, which supports treating energy as a separate source of return and not as a general commodity effect.", "j")

H2("6.5 Combining the buckets")
P("Because the buckets are only partly correlated, combining them should help. Table 6.1 and Figure 6.1 show each bucket, the three pairs and the portfolio of all three, with equal weights across buckets.", "j")
CAP("Table 6.1", "Energy buckets and their combinations, before costs, 2012 to 2026")
rows = [["Portfolio", "Sharpe ratio", "Return, % a year", "Volatility, % a year"]]
for k, v in T61.items():
    rows.append([k, f"{v[0]:.2f}", f"{v[1]:.1f}", f"{v[2]:.1f}"])
TABLE(rows, [2.6, 1.2, 1.4, 1.4], aligns=["l", "c", "c", "c"], size=9)
NOTE("Notes: equal weight across signals, products and buckets; annualised as in Section 3.")
FIG(f"{D}/fig_6_1_buckets.png", 6.2)
CAP("Figure 6.1", "Value of USD 100 invested in each energy bucket and in the portfolio of all three, before costs")
P(f"The portfolio of all three buckets has the highest Sharpe ratio of all, {T61['All three buckets'][0]:.2f}, and the lowest volatility. Petroleum with NGL comes next. Adding NGL lifts every combination, and the pair without NGL, Petroleum with Gas and Emissions, is the weakest of the pairs. Adding Gas and Emissions to NGL lowers the Sharpe ratio slightly but also lowers the volatility. NGL is therefore the bucket that adds the most to a combined portfolio.", "j")

H2("6.6 Summary")
P("Before costs, all three energy buckets earn a premium, NGL earns the most, and the best portfolio is the one that includes it. This is only half of the picture. NGL markets trade a small fraction of the volume of Petroleum markets, and a premium that cannot be traded at size is worth less than one that can. Section 7 measures that difference and prices it.", "j")

exec(compile(tail.replace("doc.save(OUTFILE)", "doc.save(OUTFILE)"), "tail", "exec"), g)
