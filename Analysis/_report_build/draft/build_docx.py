"""Draft of Sections 3 and 7 -> Risk_Premia_Draft_S3_S7.docx (python-docx, real Word footnotes).
Run from the repo root after make_figs.py:  python -I Analysis/_report_build/draft/build_docx.py"""
import json, re
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part

D = "Analysis/_report_build/draft"
OUTFILE = f"{D}/Risk_Premia_Draft_S3_S7.docx"
EX = json.load(open(f"{D}/propane_example.json"))
T71 = json.load(open(f"{D}/table_7_1.json"))
FONT = "Times New Roman"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(1)
st = doc.styles["Normal"]
st.font.name = FONT; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for name, size in (("Heading 1", 14), ("Heading 2", 12)):
    h = doc.styles[name]
    h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
    rf = h.element.rPr.rFonts
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    rf.set(qn("w:ascii"), FONT); rf.set(qn("w:hAnsi"), FONT)
    h.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10); h.paragraph_format.space_after = Pt(6); h.paragraph_format.keep_with_next = True

# ------------------------------------------------------------------ footnotes
FN = []                      # footnote texts in order of use
SRC = {
    "storage": "Kaldor, N. (1939), “Speculation and Economic Stability”, *Review of Economic Studies* 7(1), 1–27; Working, H. (1949), “The Theory of Price of Storage”, *American Economic Review* 39(6), 1254–1262; Brennan, M. J. (1958), “The Supply of Storage”, *American Economic Review* 48(1), 50–72.",
    "momentum": "Miffre, J. and Rallis, G. (2007), “Momentum Strategies in Commodity Futures Markets”, *Journal of Banking & Finance* 31(6), 1863–1886; Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), “Value and Momentum Everywhere”, *Journal of Finance* 68(3), 929–985.",
    "carry": "Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018), “Carry”, *Journal of Financial Economics* 127(2), 197–225; Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013), “The Fundamentals of Commodity Futures Returns”, *Review of Finance* 17(1), 35–105.",
    "cm": "Bouchouev, I. (2023), *Virtual Barrels: Quantitative Trading in the Oil Market*, Springer, pp. 101–102, where momentum is applied to carry.",
    "value": "Asness, Moskowitz and Pedersen (2013), cited above.",
    "skew": "Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. and Miffre, J. (2018), “The Skewness of Commodity Futures Returns”, *Journal of Banking & Finance* 86, 143–158.",
    "ew": "Fernandez-Perez, A., Fuertes, A.-M. and Miffre, J. (2021), “The Risk Premia of Energy Futures”, *Energy Economics* 102, 105460, find that the style-integrated portfolio that weights all signals equally is the most effective; Bogorad, M. (2025), “Risk Premia in Diversified Energy Portfolios”, unpublished M.S. paper, New York University, reaches the same conclusion on simple aggregation.",
    "impact": "Loeb, T. F. (1983), \u201cTrading Cost: The Critical Link Between Investment Information and Results\u201d, *Financial Analysts Journal* 39, 39\u201344; Grinold, R. C. and Kahn, R. N. (2000), *Active Portfolio Management*, 2nd ed., McGraw-Hill; T\u00f3th, B., Lemp\u00e9ri\u00e8re, Y., Deremble, C., de Lataillade, J., Kockelkoren, J. and Bouchaud, J.-P. (2011), \u201cAnomalous Price Impact and the Critical Nature of Liquidity in Financial Markets\u201d, *Physical Review X* 1(2), 021006; Bouchaud, J.-P., Bonart, J., Donier, J. and Gould, M. (2018), *Trades, Quotes and Prices: Financial Markets Under the Microscope*, Cambridge University Press. Almgren, R., Thum, C., Hauptmann, E. and Li, H. (2005), \u201cDirect Estimation of Equity Market Impact\u201d, *Risk* 18(7), 57\u201362, estimate an exponent of 3/5 for equities; the square root is used here as the simplest widely used form, not as an estimate for commodity swaps.",
}
SEEN = set()

def add_runs(par, text, size=None, bold=False):
    """text with *italic* markers and {fn:key} footnote markers"""
    for part in re.split(r"(\{fn:[a-z]+\}|\*[^*]+\*|_\{[^}]+\})", text):
        if not part:
            continue
        if part.startswith("_{"):                      # subscript markup, e.g. P_{V}(t), MA_{5y}(t)
            r = par.add_run(part[2:-1]); r.font.subscript = True
            if size: r.font.size = Pt(size)
            r.bold = bold
        elif part.startswith("{fn:"):
            key = part[4:-1]
            FN.append(SRC[key]); fid = len(FN)
            r = par.add_run()
            va = OxmlElement("w:vertAlign"); va.set(qn("w:val"), "superscript"); r._r.get_or_add_rPr().append(va)
            ref = OxmlElement("w:footnoteReference"); ref.set(qn("w:id"), str(fid)); r._r.append(ref)
        elif part.startswith("*"):
            r = par.add_run(part[1:-1]); r.italic = True
            if size: r.font.size = Pt(size)
            r.bold = bold
        else:
            r = par.add_run(part)
            if size: r.font.size = Pt(size)
            r.bold = bold

def P(text, align=None, after=None, keep=False):
    p = doc.add_paragraph()
    add_runs(p, text)
    if align == "j":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if keep:
        p.paragraph_format.keep_with_next = True
    return p

def H1(t): return doc.add_heading(t, level=1)
def H2(t): return doc.add_heading(t, level=2)

def BUL(text):
    p = doc.add_paragraph(style="List Bullet")
    add_runs(p, text)
    p.paragraph_format.space_after = Pt(3)
    return p

EQN = [0]
def EQ(text, label=True):
    p = doc.add_paragraph()
    p.paragraph_format.tab_stops.add_tab_stop(Inches(3.25), WD_TAB_ALIGNMENT.CENTER)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
    p.paragraph_format.space_after = Pt(6); p.paragraph_format.space_before = Pt(2)
    for part in re.split(r"(_\{[^}]*\})", "\t" + text):
        if not part:
            continue
        sub = part.startswith("_{")
        r = p.add_run(part[2:-1] if sub else part); r.font.name = "Cambria Math"; r.font.size = Pt(11)
        r.font.subscript = sub
        r._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Cambria Math")
    if label:
        EQN[0] += 1
        p.add_run(f"\t({EQN[0]})")
    return p

def set_borders(tbl):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge, val in (("top", "single"), ("bottom", "single"), ("left", "nil"), ("right", "nil"), ("insideH", "nil"), ("insideV", "nil")):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), val)
        if val == "single":
            e.set(qn("w:sz"), "8"); e.set(qn("w:color"), "000000")
        b.append(e)
    tblPr.append(b)

def cell_bottom(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders"); e = OxmlElement("w:bottom"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); e.set(qn("w:color"), "000000"); b.append(e); tcPr.append(b)

def TABLE(rows, widths, aligns=None, size=9.5, header=True, bold_first_col=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_borders(t)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Inches(widths[j])
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2); p.paragraph_format.line_spacing = 1.0
            add_runs(p, str(val), size=size, bold=(header and i == 0) or (bold_first_col and j == 0 and i > 0))
            if aligns and aligns[j] == "c":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif aligns and aligns[j] == "r":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if header and i == 0:
                cell_bottom(c)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def CAP(label, text):
    p = doc.add_paragraph()
    r = p.add_run(label + ". "); r.bold = True; r.font.size = Pt(10)
    add_runs(p, text, size=10)
    p.paragraph_format.space_after = Pt(3); p.paragraph_format.keep_with_next = True
    return p

def NOTE(text):
    p = doc.add_paragraph()
    add_runs(p, text, size=9)
    p.paragraph_format.space_after = Pt(8)
    return p

def FIG(path, width=6.3):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True

# ------------------------------------------------------------------ title block
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Risk Premia in Commodity Futures: Where They Work and How Much Capital They Can Carry"); r.bold = True; r.font.size = Pt(15)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Working draft, Sections 3 and 7 only. Section numbers follow the agreed outline; equations are numbered continuously across sections."); r.italic = True; r.font.size = Pt(10)

# ================================================================== SECTION 3
H1("3. Data and Methodology")
P("Five rule-based signals are applied to 27 futures products, grouped in two ways: into four classical asset classes (Energy, Base Metals, Precious Metals and Agriculture) and into three energy buckets (Petroleum, Gas and Emissions, and Natural Gas Liquids, NGL). Each signal produces a position of +1 (long), 0 (flat) or −1 (short) in each product. Returns are aggregated from products to signals, from signals to a portfolio, and from buckets to multi-bucket portfolios, always with equal weights. No parameter is estimated or optimised on the data. Costs are zero in Sections 4 to 6 and enter in Section 7.", "j")

H2("3.1 Data and universe")
P("Daily prices are Bloomberg generic futures series. For each product F1 denotes the nearest contract, F2 the next, and so on up to the longest tenor a signal requires. Table 3.1 lists the products and their exchanges. Henry Hub belongs to both the classical Energy asset class and the Gas and Emissions bucket; the other energy products of the classical asset class also form the core of Petroleum, which adds Gas Oil. Naphtha is not used, because its market is too thin (Section 7).", "j")
CAP("Table 3.1", "Asset classes, energy buckets and products")
TABLE([
    ["Group", "Products", "Exchange"],
    ["Energy (5)", "WTI, Brent, RBOB Gasoline, Heating Oil, Henry Hub", "NYMEX; ICE (Brent)"],
    ["Base Metals (4)", "Copper, Aluminium, Lead, Zinc", "LME"],
    ["Precious Metals (4)", "Gold, Silver, Platinum, Palladium", "COMEX (Gold, Silver); NYMEX (Platinum, Palladium)"],
    ["Agriculture (6)", "Corn, Wheat (SRW), Soybean, Live Cattle, Sugar No.11, Coffee C", "CBOT (Corn, Wheat, Soybean); CME (Live Cattle); ICE US (Sugar, Coffee)"],
    ["Petroleum (5)", "WTI, Brent, RBOB Gasoline, Heating Oil, Gas Oil (ICE Low Sulphur)", "NYMEX; ICE"],
    ["Gas and Emissions (4)", "Henry Hub, TTF, UK Gas (NBP), EUA carbon allowances", "NYMEX; ICE Endex (TTF, EUA); ICE Futures Europe (UK Gas)"],
    ["NGL (4)", "Ethane, Propane, Butane, Natural Gasoline", "CME Mont Belvieu swaps"],
], [1.45, 2.9, 2.15], size=9)
NOTE("Notes: all series end on 30 September 2026. The first four rows form the classical portfolio; the last three rows are the energy buckets.")
P("Results are reported from 1 January 2012 to 30 September 2026. Earlier history is used only to initialise signals with long look-backs; signals are computed on the full history of each product and the resulting returns are then cut to the reporting window. Sub-period results for 2012 to 2016, 2017 to 2021 and 2022 to 2026 are given in the appendix.", "j")

H2("3.2 Contract rolls and the continuous price series")
P("A position earns the return of the contract it actually holds, so each product needs a continuous price series that follows the held contract through its rolls. Each contract is rolled on the fifth trading day of the month in which its last trade date falls. Let F1(t) and F2(t) be the settlement prices on day t of the nearest and the second generic contracts, and P(t) the level of the continuous series. Before the roll day the nearest contract is held; from the roll day to the last trade date the second contract is held; on the first day after the last trade date the position moves to the contract that was second the day before:", "j")
EQ("P(t) = P(t−1) × F1(t) / F1(t−1)        before the roll day")
EQ("P(t) = P(t−1) × F2(t) / F2(t−1)        from the roll day to the last trade date")
EQ("P(t) = P(t−1) × F1(t) / F2(t−1)        on the first day after the last trade date")
P("The multiplicative construction keeps the series positive and preserves percentage moves across rolls. For the NGL swaps the first generic series is an average-price contract that does not reflect where a position would be traded, so the second and third generic contracts take the roles of the nearest and the second contract.", "j")

H2("3.3 Signals")
P("A signal computed from data to the close of day t is implemented at the close of day t+1 and earns the return of day t+2, so that no signal uses information it could not have had. Writing π(t) for the position held over day t,", "j")
EQ("π(t) = signal(t − 2),")
P("with the position flat until the first signal exists. The same lag is applied to every signal and product. Each signal is the empirical counterpart of a commodity risk premium: Momentum, Carry and Carry-Momentum capture how prices and the futures curve reflect scarce or ample inventories (the theory of storage){fn:storage}, Value captures mean reversion towards long-run levels, and Skewness captures the pricing of lottery-like returns.", "j")
P("*Momentum.* Let MA(n) be the n-day simple moving average of the nearest-contract price. A crossover of a fast window m and a slow window n gives the signal sign(MA(m) − MA(n)). Three crossovers, (m, n) = (1, 20), (5, 60) and (20, 250), cover short, medium and long horizons, and the composite signal is the sign of their average, which is a majority vote{fn:momentum}:", "j")
EQ("Mom(t) = sign( ⅓ × Σ_{k} sign( MA(m_{k}) − MA(n_{k}) ) ),   k = 1, 2, 3")
P("*Carry.* For a pair of tenors (near a, far b) the carry slope is the relative difference between the two prices, positive when the curve is backwardated and negative when it is in contango:", "j")
EQ("s(t) = ( F_{near}(t) − F_{far}(t) ) / F_{near}(t)")
P("For each pair, z(t) is the z-score of s(t) against the pair's own trailing 252 observations. Each product has a short and a long tenor pair (Table 3.2), and the Carry signal is the sign of the sum of the two z-scores{fn:carry}:", "j")
EQ("Carry(t) = sign( z_{short}(t) + z_{long}(t) )")
P("A long position is held when the curve is more backwardated than is usual for the product, and a short position when it is less backwardated. If a z-score is missing the last signal is kept.", "j")
P("*Carry-Momentum.* Whereas Carry measures the level of the slope, Carry-Momentum measures its direction{fn:cm}. With Δs(t) = s(t) − s(t−20) the change of the slope over 20 observations for each pair,", "j")
EQ("CM(t) = sign( Δs_{short}(t) + Δs_{long}(t) )")
P("so that a long position is held when the curve is becoming more backwardated.", "j")
P("*Value.* The Value contract is the third generic contract (F3), or the second (F2) for Precious Metals and Agriculture, whose contract cycles are sparse. Let P(V,t) be its price and MA(1260) its 1,260-observation (about five-year) simple average, for which at least 504 observations are required{fn:value}. The deviation is", "j")
EQ("d(t) = ( P_{V}(t) − MA_{1260}(t) ) / MA_{1260}(t),")
P("and the signal is +1 if d(t) < −10%, −1 if d(t) > +10%, and 0 otherwise.", "j")
P("*Skewness.* Investors who prefer lottery-like payoffs overpay for positively skewed products, so negatively skewed products earn a premium{fn:skew}. A time-series version is used. With SK(t) the skewness of the daily log returns of the continuous series over the past 252 observations,", "j")
EQ("Skew(t) = − sign( SK(t) ),")
P("so that a product is held long after crash-prone returns and short after spike-prone returns.", "j")
CAP("Table 3.2", "Tenor pairs used by Carry and Carry-Momentum")
TABLE([
    ["Group", "Short pair", "Long pair"],
    ["Energy, Petroleum, Base Metals (incl. Henry Hub, Gas Oil)", "F1–F3", "F1–F13"],
    ["TTF, UK Gas", "F1–F2", "F1–F13"],
    ["EUA (quarterly contracts)", "F1–F2", "F1–F5"],
    ["NGL (Ethane, Propane, Butane, Natural Gasoline)", "F2–F4", "F2–F14"],
    ["Precious Metals", "F1–F2", "F1–F7 (Gold), F1–F6 (Silver), F1–F5 (Platinum, Palladium)"],
    ["Agriculture", "F1–F2", "F1–F6 (Corn, Wheat, Sugar, Coffee), F1–F7 (Soybean, Live Cattle)"],
], [3.0, 1.0, 2.5], size=9)

H2("3.4 Returns and performance measures")
P("The daily log return of a position is its position times the change in the log of the continuous price, less the cost of trading (zero in Sections 4 to 6):", "j")
EQ("r(t) = π(t) × [ ln P(t) − ln P(t−1) ] − cost(t)")
P("Positions are unfunded: no collateral interest, financing cost or leverage is included, and each product carries one unit of notional exposure. The annualised return is (exp(252 × mean of r) − 1) × 100, the annualised volatility is the standard deviation of the simple daily returns times √252, and the Sharpe ratio is their ratio. No risk-free rate is deducted because the positions are unfunded. The maximum drawdown is the largest peak-to-trough loss of cumulative value.", "j")

H2("3.5 Portfolio construction")
P("Portfolios are built in stages, always with equal weights. Within a bucket, the products are first equal-weighted into one sleeve for each signal on the dates common to all products. The five sleeves are then averaged into the bucket portfolio, and multi-bucket portfolios average their buckets on common dates. Equal weighting needs no estimation and is the simplest integration of the signals; it has been found to be the most effective integration of signals in energy futures{fn:ew}. A volatility-weighted alternative, in which sleeve i has weight", "j")
EQ("w(i,t) = [ 1 / σ(i,t) ] / Σⱼ [ 1 / σ(j,t) ]")
P("with σ(i,t) the standard deviation of the sleeve's daily returns over the 63 observations ending on day t−1, is reported in the appendix and does not change the conclusions.", "j")

H2("3.6 Transaction costs and liquidity")
P("Sections 4 to 6 report returns before costs, so that the premium of each market is measured on its own. Section 7 adds a flat cost of 5 basis points per round trip and a market-impact penalty that depends on trade size relative to market volume.", "j")

CAP("Table 3.3", "Symbols used in Section 3")
TABLE([
    ["Symbol", "Meaning"],
    ["t", "Trading day"],
    ["F1(t), F2(t)", "Settlement price of the nearest and second generic futures contract on day t"],
    ["F(near,t), F(far,t)", "Prices of the near and far contract of a tenor pair"],
    ["P(t)", "Level of the continuous (roll-adjusted) price series"],
    ["π(t)", "Position held over day t: +1 long, 0 flat, −1 short"],
    ["MA(n)", "n-day simple moving average of the nearest-contract price"],
    ["(mₖ, nₖ)", "Fast and slow window of crossover k: (1, 20), (5, 60), (20, 250)"],
    ["s(t)", "Carry slope of a tenor pair, relative price difference between near and far contract"],
    ["z(t)", "z-score of s(t) over its trailing 252 observations"],
    ["Δs(t)", "Change of the carry slope over 20 observations, s(t) − s(t−20)"],
    ["P(V,t), d(t)", "Price of the Value contract and its relative deviation from its five-year average"],
    ["MA(1260)", "1,260-observation simple moving average"],
    ["SK(t)", "Skewness of daily log returns over the past 252 observations"],
    ["r(t)", "Daily log return of a position"],
    ["w(i,t), σ(i,t)", "Weight of sleeve i and its trailing 63-day volatility (appendix)"],
], [1.5, 5.0], size=9, aligns=["l", "l"])

# ================================================================== SECTION 7
doc.add_page_break()
H1("7. Liquidity, Transaction Costs and the Market-Impact Penalty")
P("Sections 4 to 6 measured each premium at zero cost, and NGL came out strongest. NGL is also the thinnest of the three energy markets. This section asks how much of each premium survives once trading is priced, and which portfolio can carry the most capital. Three cost layers are applied in turn: no cost, a flat cost of 5 basis points per round trip, and the flat cost plus a market-impact penalty that grows with the size of each trade relative to the market.", "j")

H2("7.1 The liquidity metric")
P(f"The liquidity of a product is the notional value its 12-month strip trades on an average day in Calendar 2025. With ADV the average daily number of contracts traded across the strip, m the contract multiplier (units per contract) and p the price in USD per unit,", "j")
EQ("V = ADV × m × p")
P("is the daily traded notional in USD. For NGL, volume from CME and ICE is combined. The 2025 value is applied to every year of the sample, which is a simplification. Figure 7.1 shows that the energy markets differ by orders of magnitude. WTI and Brent trade tens of billions of dollars a day; Ethane and Natural Gasoline trade about USD 50 million, and Propane, the deepest NGL market, about USD 600 million.", "j")
FIG(f"{D}/fig_7_1_volume.png", 6.0)
CAP("Figure 7.1", "Daily traded notional of the 12-month strip by product, Calendar 2025 (USD million, log scale)")

H2("7.2 Costs and the square-root penalty")
P("A portfolio of capital C allocates a share wᵢ of its capital to product i (equal shares across buckets, equal shares across the products of a bucket). The allocation is split equally across the five signals, so that one unit of a signal's position corresponds to a notional of", "j")
EQ("Nᵢ = C × wᵢ / 5")
P("On day t the five signals of a product hold a net position Sᵢ(t), the sum of their positions in units. Signals that trade in opposite directions offset each other, and only the net trade is charged. The number of units traded is uᵢ(t) = |Sᵢ(t) − Sᵢ(t−1)|, plus the net position that is rolled on a roll day. The traded value and the participation in the market are", "j")
EQ("Qᵢ(t) = uᵢ(t) × Nᵢ")
EQ("Φᵢ(t) = min( Qᵢ(t) / Vᵢ , 1 )")
P("where Φᵢ(t) is the share of one day's strip volume that the trade represents (capped at 100%). A trade below a threshold Φ₀ of 10% of a day's volume is assumed to be executed at the flat cost alone; above it, an extra cost is charged on the excess share Eᵢ(t) = max(Φᵢ(t) − Φ₀, 0). The 10% level is the conventional capacity limit of the liquidity metric used in this study, and 5% is reported as a sensitivity. The penalty in USD is", "j")
EQ("Iᵢ(t) = Qᵢ(t) × Y × σᵢ(t) × √Eᵢ(t)")
P("where σᵢ(t) is the standard deviation of the product's daily log returns over the 63 days ending on day t−1 and Y = 1 is the impact coefficient. The square-root form is the standard practitioner model of market impact and has since been given a theoretical basis: the price impact of a large order grows with the square root of its size relative to daily volume and in proportion to volatility{fn:impact}. The flat cost is a fixed fraction k of the traded value, k = 2.5 basis points (half of 5 basis points per round trip). The net return of a portfolio on day t is therefore", "j")
EQ("r_{p}(t) = r_{p,gross}(t) − (1/C) × Σ_{i} [ k × Q_{i}(t) + I_{i}(t) ]")
P("The penalty has three properties that matter below: it is zero for small trades, it grows with capital because larger capital means larger trades, and it falls as market volume rises. It is deliberately simple. Each trade is executed within one day, Y is not calibrated to commodity swap markets, and 2025 volume is used throughout; the results should be read as a comparison of portfolios under one consistent rule, not as a forecast of execution costs.", "j")

H2("7.3 A worked example: Propane")
c5, c1 = EX["cases"]["500"], EX["cases"]["100"]
P("*A simple case first.* Suppose a market trades USD 100 of a good a day, the good moves 2% a day, and an investor buys USD 5. That is 5% of the day's volume, below the 10% threshold, so there is no penalty. If the investor buys USD 20, the participation is 20%, the excess is 10 percentage points, its square root is 0.32, and the extra cost is 20 × 1 × 0.02 × 0.32 = USD 0.13, against a flat cost of 20 × 0.00025 = USD 0.005. Quadrupling the trade raises the extra cost from zero to about 25 times the flat cost. Propane works the same way, at a larger scale.", "j")
P(f"*Propane.* The 12-month strip traded on average {EX['adv']:,.0f} contracts a day in 2025, each of {EX['mult']:,.0f} gallons at USD {EX['price']:.2f} a gallon, so V = {EX['adv']:,.0f} × {EX['mult']:,.0f} × {EX['price']:.4f} ≈ USD {EX['V']/1e6:,.0f} million a day. Take an NGL portfolio of USD 500 million with four products in equal shares. Propane receives USD 125 million, so one unit of one signal is N = USD {c5['unit']/1e6:.0f} million. On 8 November 2024 the net position of the five Propane signals moved from {EX['S_prev']:.0f} to +{EX['S_now']:.0f} units, because Carry and Carry-Momentum both flipped from short to long. The investor therefore trades u = {c5['u']:.0f} units, a value of Q = USD {c5['Q']/1e6:.0f} million.", "j")
BUL(f"Participation: Φ = {c5['Q']/1e6:.0f} / {EX['V']/1e6:,.0f} = {c5['P']*100:.1f}% of a day's volume, above the 10% threshold.")
BUL(f"Excess: E = {c5['P']*100:.1f}% − 10% = {c5['E']*100:.1f}%, and √E = {c5['sqrtE']:.3f}.")
BUL(f"Rate: with a trailing daily volatility of {EX['sigma']*100:.2f}% and Y = 1, the extra cost is {EX['sigma']*100:.2f}% × {c5['sqrtE']:.3f} = {c5['rate']*100:.2f}% of the traded value.")
BUL(f"Cost: the penalty is USD {c5['Q']/1e6:.0f} million × {c5['rate']*100:.2f}% = USD {c5['pen']/1e3:,.0f} thousand, against a flat cost of USD {c5['flat']/1e3:,.0f} thousand. As a share of the portfolio this single day costs {c5['pen_bps_of_C']:.1f} basis points, against {c5['flat_bps_of_C']:.1f} basis points for the flat cost.")
P(f"The same trade in an NGL portfolio of USD 100 million has units of USD {c1['unit']/1e6:.0f} million, a value of USD {c1['Q']/1e6:.0f} million and a participation of {c1['P']*100:.1f}%, below the threshold, so that only the flat cost applies. The penalty therefore separates portfolios by size, not by signal, and it is concentrated in the days on which several signals change together.", "j")

H2("7.4 Results")
P("Table 7.1 gives the Sharpe ratio of each energy bucket and of the three pairs and the combined portfolio under the three cost layers, and Figure 7.2 shows the same results. A portfolio with a Sharpe ratio below zero no longer earns a premium and is marked “neg.”.", "j")
CAP("Table 7.1", "Sharpe ratio of the energy portfolios by cost layer, 2012–2026")
hdr = ["Portfolio", "No cost", "5 bps", "Penalty, USD 100M", "Penalty, USD 250M", "Penalty, USD 500M"]
rows = [hdr]
for k, v in T71.items():
    rows.append([k] + [("neg." if x <= 0 else f"{x:.2f}") for x in v])
TABLE(rows, [2.0, 0.8, 0.7, 1.0, 1.0, 1.0], aligns=["l", "c", "c", "c", "c", "c"], size=9)
NOTE("Notes: equal weight across signals, products and buckets. The penalty columns include the flat cost of 5 basis points and use a participation threshold of 10%; capital is that of the portfolio itself. “neg.”: Sharpe ratio below zero.")
FIG(f"{D}/fig_7_2_sharpe.png", 6.4)
CAP("Figure 7.2", "Sharpe ratio of the energy portfolios under the three cost layers (bars below zero are shown as “neg.”)")
BUL("*The flat cost trims every premium and changes no ranking.* The 5 basis points lower the Sharpe ratio of each portfolio by less than 0.1, and the order of the buckets is the one found at zero cost.")
BUL("*Petroleum and Gas and Emissions are unaffected by the penalty at these sizes.* Their markets are large enough that even the largest trades stay below the threshold. Petroleum is untouched at every size tested; Gas and Emissions starts to be affected only at USD 1 billion, where its thinnest market, UK Gas, begins to trade above the threshold.")
BUL("*NGL loses most of its premium by USD 100 million and all of it by USD 250 million.* Ethane and Natural Gasoline are hit first because they trade about USD 50 million a day, and Butane follows. Propane holds up best of the four.")
BUL("*Adding NGL helps only at small capital.* At USD 100 million the portfolio of all three buckets is the best, with a Sharpe ratio of 1.24. From USD 250 million, Petroleum combined with Gas and Emissions, which never meets the penalty, is the best, at 1.03, while the three-bucket portfolio falls to 0.94 and the two pairs that contain NGL fall faster.")
P("Two checks leave this unchanged. Lowering the participation threshold to 5% makes the penalty harsher but keeps the same ranking, and with flat costs of 10 and 20 basis points every energy portfolio keeps a premium (the lowest Sharpe ratio, for Gas and Emissions at 20 basis points, is 0.50). Both checks are in the appendix.", "j")

H2("7.5 What the penalty tells us")
P("NGL is the strongest energy premium on paper, but it is the least tradable. Its advantage is real at small capital and disappears as capital grows, because the same signals that earn the premium trade in markets that cannot absorb them. Petroleum, together with Gas and Emissions, is the portfolio whose performance does not depend on the size of the capital. This leads to the conclusion in Section 8: energy is where risk premia work, NGL is where they work best on paper, and standard petroleum is the base on which a large portfolio can be built.", "j")

CAP("Table 7.2", "Symbols used in Section 7")
TABLE([
    ["Symbol", "Meaning"],
    ["V", "Daily traded notional of a product's 12-month strip in Calendar 2025 (USD)"],
    ["ADV, m, p", "Average daily volume in contracts, contract multiplier, price per unit (USD)"],
    ["C", "Capital of the portfolio (USD)"],
    ["wᵢ", "Share of capital allocated to product i"],
    ["Nᵢ", "Notional of one unit of one signal's position in product i, C × wᵢ / 5"],
    ["Sᵢ(t), uᵢ(t)", "Net position of the five signals in product i (units) and units traded on day t"],
    ["Qᵢ(t)", "Value traded in product i on day t (USD)"],
    ["Φᵢ(t), Φ₀", "Participation (share of daily volume, capped at 1) and the threshold, 10%"],
    ["Eᵢ(t)", "Excess participation above the threshold, max(Φᵢ(t) − Φ₀, 0)"],
    ["σᵢ(t)", "Standard deviation of daily log returns over the 63 days to t−1"],
    ["Y", "Impact coefficient, set to 1"],
    ["Iᵢ(t)", "Market-impact penalty (USD)"],
    ["k", "Flat cost per unit of value traded, 2.5 basis points"],
    ["rₚ(t)", "Net daily log return of portfolio p"],
], [1.5, 5.0], size=9, aligns=["l", "l"])

# ------------------------------------------------------------------ write footnotes part
def fn_runs(text):
    out = []
    for part in re.split(r"(\*[^*]+\*)", text):
        if not part:
            continue
        it = part.startswith("*")
        t = part[1:-1] if it else part
        out.append(f'<w:r><w:rPr>{"<w:i/>" if it else ""}<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}"/><w:sz w:val="18"/></w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
    return "".join(out)

NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
body = [
    '<w:footnote w:type="separator" w:id="-1"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:separator/></w:r></w:p></w:footnote>',
    '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>',
]
for i, txt in enumerate(FN, start=1):
    body.append(f'<w:footnote w:id="{i}"><w:p><w:pPr><w:spacing w:after="40" w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:rPr><w:vertAlign w:val="superscript"/><w:sz w:val="18"/></w:rPr><w:footnoteRef/></w:r>{fn_runs(" " + txt)}</w:p></w:footnote>')
xml = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:footnotes {NS}>' + "".join(body) + "</w:footnotes>"
part = Part(PackURI("/word/footnotes.xml"), "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml", xml.encode("utf-8"), doc.part.package)
doc.part.relate_to(part, RT.FOOTNOTES)

# page numbers in the footer
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if tag:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)

doc.save(OUTFILE)
print("saved", OUTFILE, "footnotes:", len(FN), "equations:", EQN[0])
