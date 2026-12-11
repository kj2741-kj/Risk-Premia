"""Assemble the full report (2026-11-29; 2026-12-05: abstract D and conclusion A from the options file, unnumbered Abstract,
Sections renumbered 1-7 at assembly, see RN below): title page, table of contents, Sections and the Appendix in ONE Word document.
Runs each section builder (S1_S2_v4, S3_v4, S4_v4, S5_v4, S6_v5, S7_v5, S8_v4, Appendix) into one shared document instead of its own file:
  * one footnote list and one equation counter for the whole report;
  * footnotes cite Author (Year); full references in a References section after the Conclusion (REFLIST, CITE, build_docx_refs.py; 2026-12-10);
  * every body claim backed by the appendix gets a clickable link "(Appendix Table X.n)" to the bookmark on that caption (appendix_crossrefs.md);
  * each numbered section starts on a new page.
The section builders themselves are not changed. -> Risk_Premia_Report_Full.docx (TOC filled by update_toc.ps1 via Word).
Run from the repo root:  python -I Analysis/_report_build/draft/assemble_report.py"""
import re, os
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

D = "Analysis/_report_build/draft"
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
G = {}
exec(compile(head, "head", "exec"), G)
doc = G["doc"]
G["OUTFILE"] = f"{D}/Risk_Premia_Report_Full.docx"

# ---------------- appendix links inside running text: [[ap:Bookmark|Shown text]] ----------------
_orig_add_runs = G["add_runs"]
LINKS = []


def add_runs(par, text, size=None, bold=False):
    parts = re.split(r"(\[\[ap:[A-Za-z0-9]+\|[^\]]+\]\])", text)
    for part in parts:
        if not part:
            continue
        m = re.fullmatch(r"\[\[ap:([A-Za-z0-9]+)\|([^\]]+)\]\]", part)
        if not m:
            _orig_add_runs(par, part, size, bold)
            continue
        h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), m.group(1)); h.set(qn("w:history"), "1")
        r = OxmlElement("w:r"); rp = OxmlElement("w:rPr")
        c = OxmlElement("w:color"); c.set(qn("w:val"), "1F4E79"); rp.append(c)
        u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rp.append(u)
        if size:
            sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rp.append(sz)
        r.append(rp); t = OxmlElement("w:t"); t.text = m.group(2); t.set(qn("xml:space"), "preserve"); r.append(t)
        h.append(r); par._p.append(h)
        LINKS.append(m.group(1))


# ---------------- section numbering (2026-12-05): the Abstract is unnumbered, so the builders' Sections 2-8 become 1-7 ----------------
# Applied to every piece of text on its way into the document (running text, table cells, captions, notes, headings, footnotes),
# so the section builders keep their own numbering. Only numbers that follow "Section(s)", "Figure(s)" or "Table(s)" are touched;
# appendix labels (Table A.1, Figure B.2) start with a letter and are left alone; equation numbers run through the report and do not change.
_NUM = r"\d(?:\.\d+)?(?!\d)"
_SEP = r"(?:,\s*|\s+and\s+|\s+to\s+|\s+or\s+|–|-)"


def _shift(m):
    word, nums = m.group(1), m.group(2)
    if word.startswith(("Figure", "Table")) and not re.fullmatch(rf"\d\.\d+(?:{_SEP}\d\.\d+)*", nums):
        return m.group(0)
    return word + " " + re.sub(_NUM, lambda t: str(int(t.group(0)[0]) - 1) + t.group(0)[1:], nums)


# ---------------- US spelling and product names (2026-12-10, mentor comments 13 and 51), applied with the renumbering ----------------
US = [(r"\b([Aa])nnualis", r"\1nnualiz"), (r"\b([Oo])ptimis", r"\1ptimiz"), (r"\b([Ii])nitialis", r"\1nitializ"), (r"\b([Ss])tandardis", r"\1tandardiz"),
      (r"\b([Nn])ormalis", r"\1ormaliz"), (r"\b([Mm])inimis", r"\1inimiz"), (r"\b([Mm])aximis", r"\1aximiz"), (r"\b([Bb])ehaviour", r"\1ehavior"),
      (r"\b([Cc])olour", r"\1olor"), (r"\b([Ff])avour", r"\1avor"), (r"\b([Cc])entre", r"\1enter"), (r"\bGas Oil\b", "Gasoil")]


def USP(text):
    for a, b in US:
        text = re.sub(a, b, text)
    return text


def RN(text):
    text = INL(text)
    CITED.update(sh for sh, rx in _CITE_RX if re.search(rx, text))
    return USP(re.sub(rf"\b(Sections?|Figures?|Tables?) ({_NUM}(?:{_SEP}{_NUM})*)", _shift, text))


# ---------------- reference list (2026-12-10, mentor comment 4): full citations leave the footnotes for a list at the end ----------------
# (short form, full reference as written in the builders' footnotes). CITE() turns every full citation in a footnote into its short form and
# drops the "cited in Section n" / "cited above" tags; build_docx_refs.py prints REFLIST as the References section.
REFLIST = [
    ("Asness et al. (2013)", "Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), “Value and Momentum Everywhere”, *Journal of Finance* 68(3), 929–985"),
    ("Almgren et al. (2005)", "Almgren, R., Thum, C., Hauptmann, E. and Li, H. (2005), “Direct Estimation of Equity Market Impact”, *Risk* 18(7), 57–62"),
    ("Bogorad (2025)", "Bogorad, M. (2025), “Risk Premia in Diversified Energy Portfolios”, unpublished M.S. paper, New York University, December 2025"),
    ("Bogorad (n.d.)", "Bogorad, M. (n.d.), “Evaluating Trading Real Optionality Between NGLs and Petrochemicals”, unpublished M.S. paper, New York University"),
    ("Bouchaud et al. (2018)", "Bouchaud, J.-P., Bonart, J., Donier, J. and Gould, M. (2018), *Trades, Quotes and Prices: Financial Markets Under the Microscope*, Cambridge University Press"),
    ("Bouchouev (2023)", "Bouchouev, I. (2023), *Virtual Barrels: Quantitative Trading in the Oil Market*, Springer"),
    ("Bouchouev (2026)", "Bouchouev, I. (2026), “An Introduction to the Theory of Storage”, CQL Working Paper No. 3, Carnegie Mellon University Commodities Quant Lab, November 2026"),
    ("Brennan (1958)", "Brennan, M. J. (1958), “The Supply of Storage”, *American Economic Review* 48(1), 50–72"),
    ("Bucci et al. (2019)", "Bucci, F., Benzaquen, M., Lillo, F. and Bouchaud, J.-P. (2019), “Crossover from Linear to Square-Root Market Impact”, *Physical Review Letters* 122, 108302"),
    ("Cootner (1960)", "Cootner, P. H. (1960), “Returns to Speculators: Telser versus Keynes”, *Journal of Political Economy* 68(4), 396–404"),
    ("Erb and Harvey (2006)", "Erb, C. B. and Harvey, C. R. (2006), “The Strategic and Tactical Value of Commodity Futures”, *Financial Analysts Journal* 62(2), 69–97"),
    ("Fan et al. (2026)", "Fan, J. H., Li, X., Qiao, X. and Zhang, T. (2026), “Call the Zookeeper: A Unified Framework for Commodity Risk Premiums”, working paper, April 2026"),
    ("Fernandez-Perez et al. (2018)", "Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. and Miffre, J. (2018), “The Skewness of Commodity Futures Returns”, *Journal of Banking & Finance* 86, 143–158"),
    ("Fernandez-Perez et al. (2021)", "Fernandez-Perez, A., Fuertes, A.-M. and Miffre, J. (2021), “The Risk Premia of Energy Futures”, *Energy Economics* 102, 105460"),
    ("Gorton and Rouwenhorst (2006)", "Gorton, G. and Rouwenhorst, K. G. (2006), “Facts and Fantasies about Commodity Futures”, *Financial Analysts Journal* 62(2), 47–68"),
    ("Gorton et al. (2013)", "Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013), “The Fundamentals of Commodity Futures Returns”, *Review of Finance* 17(1), 35–105"),
    ("Grinold and Kahn (2000)", "Grinold, R. C. and Kahn, R. N. (2000), *Active Portfolio Management*, 2nd ed., McGraw-Hill"),
    ("Hirshleifer (1988)", "Hirshleifer, D. (1988), “Residual Risk, Trading Costs, and Commodity Futures Risk Premia”, *Review of Financial Studies* 1(2), 173–193"),
    ("Hirshleifer (1990)", "Hirshleifer, D. (1990), “Hedging Pressure and Futures Price Movements in a General Equilibrium Model”, *Econometrica* 58(2), 411–428"),
    ("Kaldor (1939)", "Kaldor, N. (1939), “Speculation and Economic Stability”, *Review of Economic Studies* 7(1), 1–27"),
    ("Keynes (1930)", "Keynes, J. M. (1930), *A Treatise on Money*, Macmillan"),
    ("Koijen et al. (2018)", "Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018), “Carry”, *Journal of Financial Economics* 127(2), 197–225"),
    ("Loeb (1983)", "Loeb, T. F. (1983), “Trading Cost: The Critical Link Between Investment Information and Results”, *Financial Analysts Journal* 39, 39–44"),
    ("Miffre and Rallis (2007)", "Miffre, J. and Rallis, G. (2007), “Momentum Strategies in Commodity Futures Markets”, *Journal of Banking & Finance* 31(6), 1863–1886"),
    ("Sato and Kanazawa (2025)", "Sato, Y. and Kanazawa, K. (2025), “Strict Universality of the Square-Root Law in Price Impact across Stocks: A Complete Survey of the Tokyo Stock Exchange”, *Physical Review Letters* 135, 257401"),
    ("Tóth et al. (2011)", "Tóth, B., Lempérière, Y., Deremble, C., de Lataillade, J., Kockelkoren, J. and Bouchaud, J.-P. (2011), “Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets”, *Physical Review X* 1(2), 021006"),
    ("Working (1949)", "Working, H. (1949), “The Theory of Price of Storage”, *American Economic Review* 39(6), 1254–1262"),
]
REFLIST.sort(key=lambda r: (r[1].split(",")[0].replace("Tó", "To"), (re.search(r"\((\d{4})\)", r[1]) or [None, "9999"])[1]))
CITE_USED = set()
CITED = set()
_CITE_RX = []


def CITE(text):
    for short, full in REFLIST:
        if full in text:
            CITE_USED.add(short)
            text = text.replace(full, short)
    text = text.replace("Asness, Moskowitz and Pedersen (2013)", "Asness et al. (2013)")
    text = re.sub(r",? cited (?:in Section \d+|above)", "", text)
    text = re.sub(r"(\((?:\d{4}|n\.d\.)\)), (show|estimate|derive|find|reaches)\b", r"\1 \2", text)
    text = text.replace("(n.d.), which describes", "(n.d.) describes")
    return text


G["REFLIST"] = REFLIST

# ---------------- in-text citations (2026-12-11, style of the CQL capstone papers): a footnote that only cites becomes (Author, Year) in the
# text; a footnote with commentary stays (two keep their commentary under a new key). Applied in RN, so Word and LaTeX get the same text.
INLINE = {
    "fnstorage": " (Kaldor, 1939; Working, 1949; Brennan, 1958)",
    "fnhedging": " (Keynes, 1930; Cootner, 1960; Hirshleifer, 1988, 1990)",
    "fnfactors": " (Gorton and Rouwenhorst, 2006; Erb and Harvey, 2006; Miffre and Rallis, 2007; Asness et al., 2013; Gorton et al., 2013; Koijen et al., 2018)",
    "fnskewness": " (Fernandez-Perez et al., 2018)",
    "fnenergy": "", "fnbogorad": "", "fnfan": "", "fnbook": "",
    "storage": " (Kaldor, 1939; Working, 1949; Brennan, 1958)",
    "momentum": " (Miffre and Rallis, 2007; Asness et al., 2013)",
    "carry": " (Koijen et al., 2018; Gorton et al., 2013)",
    "cm": " (Bouchouev, 2023, pp. 101–102)",
    "value": " (Asness et al., 2013)",
    "skew": " (Fernandez-Perez et al., 2018)",
    "storagefive": " (Kaldor, 1939; Working, 1949; Brennan, 1958){fn:gortonfive}",
    "vbmomentum": " (Bouchouev, 2023, pp. 87–88 and 97–98)",
    "cqlshort": " (Bouchouev, 2026, pp. 3–4)",
    "impact": " (Loeb, 1983; Grinold and Kahn, 2000; Bouchaud et al., 2018){fn:almgren}",
    "bucci": " (Bucci et al., 2019)",
}
G["SRC"]["gortonfive"] = "Gorton et al. (2013) show that the convenience yield is a decreasing, nonlinear function of inventories and that the futures basis and past returns reflect the state of inventories."
G["SRC"]["almgren"] = "Almgren et al. (2005) estimate an exponent of 3/5 for equities."


def INL(text):
    return re.sub(r"\{fn:([a-z]+)\}", lambda m: INLINE.get(m.group(1), m.group(0)), text)


def _cite_rx(short):                   # "Gorton et al. (2013)" -> matches "Gorton et al. (2013)", "Gorton et al., 2013", "Hirshleifer, 1988, 1990"
    m = re.fullmatch(r"(.*) \((\d{4}|n\.d\.)\)", short)
    return re.escape(m.group(1)) + r"(?:,? \(?(?:\d{4}|n\.d\.)\)?)*,? \(?" + re.escape(m.group(2))


def REFSTYLE(full):                    # "A, B. (2013), “Title”, *J* 1(2), 3–4" -> "A, B. (2013). Title. *J* 1(2), 3–4."
    m = re.fullmatch(r"(.*?\((?:\d{4}|n\.d\.)\)), (“[^”]+”|\*[^*]+\*), ?(.*)", full)
    au, ti, rest = m.groups()
    ti = ti[1:-1] if ti.startswith("“") else ti
    rest = rest[:1].upper() + rest[1:]
    return f"{au}. {ti}. {rest}." if rest else f"{au}. {ti}."


_CITE_RX[:] = [(sh, _cite_rx(sh)) for sh, _ in REFLIST]
G["REFSTYLE"] = REFSTYLE

def RN_HEAD(t):
    return re.sub(r"^(\d)(?=\.)", lambda d: str(int(d.group(1)) - 1), RN(t))


def add_runs_rn(par, text, size=None, bold=False):
    return add_runs(par, RN(text), size, bold)


G["add_runs"] = add_runs_rn

_orig_CAP = G["CAP"]
G["CAP"] = lambda label, text: _orig_CAP(RN(label), text)

# ---------------- every numbered section on a new page ----------------
_orig_H1, _orig_H2 = G["H1"], G["H2"]
FIRST = [True]


def H1(t):
    if not FIRST[0]:
        doc.add_page_break()
    FIRST[0] = False
    return _orig_H1(RN_HEAD(t))


G["H1"] = H1
G["H2"] = lambda t: _orig_H2(RN_HEAD(t))

# ---------------- title page and table of contents ----------------
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(160)
r = p.add_run("Risk Premia in Commodity Futures"); r.bold = True; r.font.size = Pt(22)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Where They Work and How Much Capital They Can Carry"); r.font.size = Pt(15)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(30)
r = p.add_run("Draft, 5 December 2026"); r.italic = True; r.font.size = Pt(11)
doc.add_page_break()
p = doc.add_paragraph(); r = p.add_run("Contents"); r.bold = True; r.font.size = Pt(14)
p = doc.add_paragraph()
for kind, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), ("text", "Right-click and choose Update Field to build the table of contents."), ("end", None)):
    run = p.add_run()
    if kind in ("begin", "separate", "end"):
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); run._r.append(fc)
    elif kind == "text":
        run.text = txt
    else:
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; run._r.append(it)
doc.add_page_break()

# ---------------- shortened repeated citations ----------------
SHORT = {
    "cm": "Bouchouev (2023), cited in Section 2, pp. 101–102, where momentum is applied to carry.",
    "skew": "Fernandez-Perez et al. (2018), cited in Section 2.",
    "ew": "Fernandez-Perez et al. (2021), cited in Section 2, find that the style-integrated portfolio that weights all signals equally is the most effective; Bogorad (2025), cited in Section 2, reaches the same conclusion on simple aggregation.",
}

# ---------------- appendix references inserted into the body (file, exact text, replacement) ----------------
L = lambda b, t: "[[ap:" + b + "|" + t + "]]"
REFS = {
    "build_docx_3v4.py": [
        ("so that signals trading in opposite directions offset each other.", "so that signals trading in opposite directions offset each other. Table 3.3 lists the symbols."),
        ("These results are reported in the appendix and do not change the conclusions.", f"These results are reported in the appendix ({L('AppTabA1', 'Appendix Table A.1')} and {L('AppTabB1', 'Table B.1')}) and do not change the conclusions."),
    ],
    "build_docx_4v4.py": [
        ("and energy leads in each of them.", f"and energy leads in each of them ({L('AppTabA1', 'Appendix Table A.1')})."),
        ("and each remains profitable when its best calendar year is excluded.", f"and each remains profitable when its best calendar year is excluded ({L('AppTabA4', 'Appendix Table A.4')})."),
        ("and the contract adds no premium.", f"and the contract adds no premium ({L('AppTabB5', 'Appendix Table B.5')})."),
        ("over the full sample, but only after 2016.", f"over the full sample, but only after 2016 ({L('AppTabA7', 'Appendix Table A.7')})."),
        ("Value is profitable in all four metals.", f"Value is profitable in all four metals ({L('AppTabA8', 'Appendix Table A.8')})."),
        ("and Lead offsets most of its contribution.", f"and Lead offsets most of its contribution ({L('AppTabA4', 'Appendix Table A.4')})."),
        ("a result that reflects a single rally rather than a premium.", f"a result that reflects a single rally rather than a premium ({L('AppFigA2', 'Appendix Figure A.2')})."),
        ("with negative performance in every sub-period.", f"with negative performance in every sub-period ({L('AppTabA10', 'Appendix Table A.10')})."),
        ("Because the four portfolios are nearly uncorrelated,", f"Because the four portfolios are nearly uncorrelated ({L('AppTabA5', 'Appendix Table A.5')}),"),
        ("Energy accounts for about 127% of the combined portfolio's cumulative return,", f"Energy accounts for about 127% of the combined portfolio's cumulative return ({L('AppTabA6', 'Appendix Table A.6')}),"),
    ],
    "build_docx_5v4.py": [
        ("The industrial metals sit in between, closer to the precious metals than to oil.", f"The industrial metals sit in between, closer to the precious metals than to oil ({L('AppTabA11', 'Appendix Table A.11')})."),
        ("Bouchouev, I. (2023), *Virtual Barrels: Quantitative Trading in the Oil Market*, Springer, pp. 87–88", "Bouchouev (2023), cited in Section 2, pp. 87–88"),
    ],
    "build_docx_6v5.py": [
        ("and Value earns little or nothing (Figure 6.2).", f"and Value earns little or nothing (Figure 6.2 and {L('AppFigB1', 'Appendix Figure B.1')})."),
        ("and remains profitable without its best year, 2020.", f"and remains profitable without its best year, 2020 ({L('AppTabB10', 'Appendix Table B.10')})."),
        ("each supplying between a seventh and a quarter of the bucket's return,", f"each supplying between a seventh and a quarter of the bucket's return ({L('AppTabB4', 'Appendix Table B.4')}),"),
        ("earns its premium in backwardation instead.", f"earns its premium in backwardation instead ({L('AppTabB6', 'Appendix Table B.6')})."),
        ("and WTI Carry-Momentum is its strongest single strategy.", f"and WTI Carry-Momentum is its strongest single strategy ({L('AppTabB15', 'Appendix Table B.15')})."),
        ("in crude oil they earn on both sides of the market.", f"in crude oil they earn on both sides of the market ({L('AppTabB5', 'Appendix Table B.5')})."),
        ("while the crude curves show little seasonal pattern.", f"while the crude curves show little seasonal pattern ({L('AppTabB7', 'Appendix Table B.7')})."),
        ("account for 59% of the cumulative return,", f"account for 59% of the cumulative return ({L('AppTabB10', 'Appendix Table B.10')}),"),
        ("like every signal in UK Gas, make money only on short positions.", f"like every signal in UK Gas, make money only on short positions ({L('AppTabB5', 'Appendix Table B.5')})."),
        ("in which Skewness is profitable in every sub-period.", f"in which Skewness is profitable in every sub-period ({L('AppTabB16', 'Appendix Table B.16')})."),
        ("UK Gas tracked it until 2022 and has faded since.", f"UK Gas tracked it until 2022 and has faded since ({L('AppFigB2', 'Appendix Figure B.2')} and {L('AppTabB4', 'Table B.4')})."),
        ("which is the pattern the theory of storage predicts.", f"which is the pattern the theory of storage predicts ({L('AppTabB17', 'Appendix Table B.17')})."),
        ("make money only on short positions, as in Henry Hub;", f"make money only on short positions, as in Henry Hub ({L('AppTabB5', 'Appendix Table B.5')});"),
        ("whereas the Ethane curve stayed in contango on about 60% of days.", f"whereas the Ethane curve stayed in contango on about 60% of days ({L('AppTabB18', 'Appendix Table B.18')})."),
        ("while Ethane is almost independent of oil.", f"while Ethane is almost independent of oil ({L('AppTabB9', 'Appendix Table B.9')})."),
        ("a quarter from Gas and Emissions and two fifths from NGL,", f"a quarter from Gas and Emissions and two fifths from NGL ({L('AppTabB14', 'Appendix Table B.14')}),"),
        ("gives almost the same result (Appendix).", f"gives almost the same result ({L('AppTabB1', 'Appendix Table B.1')})."),
        ("against about three expected by chance in each bucket.", f"against about three expected by chance in each bucket ({L('AppTabB13', 'Appendix Table B.13')})."),
        ("the same holds for each bucket on its own.", f"the same holds for each bucket on its own ({L('AppTabB11', 'Appendix Table B.11')})."),
        ("and it captured about a third of the rally of 2021–2022.", f"and it captured about a third of the rally of 2021–2022 ({L('AppTabB12', 'Appendix Table B.12')})."),
        ("as often as Momentum or Carry.", f"as often as Momentum or Carry ({L('AppTabB8', 'Appendix Table B.8')})."),
    ],
    "build_docx_7v5.py": [
        ("The inputs for every product are in the Appendix.", f"The inputs for every product are in {L('AppTabC1', 'Appendix Table C.1')}."),
        ("and do not change the ranking (Appendix).", f"and do not change the ranking ({L('AppTabC3', 'Appendix Table C.3')})."),
        ("Results of every variant for all portfolios are in the Appendix.", f"Results of every variant for all portfolios are in {L('AppTabC5', 'Appendix Table C.5')}."),
        ("almost entirely through UK Gas, its thinnest market.", f"almost entirely through UK Gas, its thinnest market ({L('AppTabC4', 'Appendix Table C.4')})."),
        ("in the energy portfolio at any size we test.", f"in the energy portfolio at any size we test ({L('AppTabC6', 'Appendix Table C.6')})."),
        ("the thinnest products that remain.", f"the thinnest products that remain ({L('AppTabC2', 'Appendix Table C.2')})."),
        ("at every size and under every variant we test.", f"at every size and under every variant we test ({L('AppTabC5', 'Appendix Table C.5')})."),
    ],
}

ORDER = ["build_docx_12v5.py", "build_docx_3v4.py", "build_docx_4v4.py", "build_docx_5v4.py", "build_docx_6v5.py", "build_docx_7v5.py", "build_docx_8v5.py", "build_docx_refs.py", "build_docx_app.py"]
for fn in ORDER:
    s = open(f"{D}/{fn}", encoding="utf-8").read()
    for old, new in REFS.get(fn, []):
        assert s.count(old) == 1, (fn, old, s.count(old))
        s = s.replace(old, new)
    s = s.replace('g = {}\nexec(compile(head, "head", "exec"), g)', "g = __G__")
    s = s.replace('exec(compile(tail, "tail", "exec"), g)', "pass")
    s = re.sub(r'g\["OUTFILE"\] = .*\n', "", s)
    s = s.replace('g["EQN"][0] = 12', "pass")
    assert "g = __G__" in s, fn
    env = {"__name__": "section", "__G__": G}
    if fn == "build_docx_3v4.py":
        G["SRC"].update(SHORT)
    exec(compile(s, fn, "exec"), env)
    if fn == "build_docx_3v4.py":
        G["SRC"].update(SHORT)
    print("added", fn, "footnotes so far", len(G["FN"]), "equations", G["EQN"][0], flush=True)

G["FN"][:] = [CITE(RN(t)) for t in G["FN"]]
missing = {r[0] for r in REFLIST} - CITE_USED - CITED
assert not missing, ("in the reference list but never cited", missing)
exec(compile(tail, "tail", "exec"), G)
print("links:", len(LINKS), sorted(set(LINKS)))
