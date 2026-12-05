"""Assemble the full report (2026-11-29; 2026-12-05: abstract D and conclusion A from the options file, unnumbered Abstract,
Sections renumbered 1-7 at assembly, see RN below): title page, table of contents, Sections and the Appendix in ONE Word document.
Runs each section builder (S1_S2_v4, S3_v4, S4_v4, S5_v4, S6_v5, S7_v5, S8_v4, Appendix) into one shared document instead of its own file:
  * one footnote list and one equation counter for the whole report;
  * repeated citations shortened to "cited in Section 2";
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


def RN(text):
    return re.sub(rf"\b(Sections?|Figures?|Tables?) ({_NUM}(?:{_SEP}{_NUM})*)", _shift, text)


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
    "skew": "Fernandez-Perez, Frijns, Fuertes and Miffre (2018), cited in Section 2.",
    "ew": "Fernandez-Perez, Fuertes and Miffre (2021), cited in Section 2, find that the style-integrated portfolio that weights all signals equally is the most effective; Bogorad (2025), cited in Section 2, reaches the same conclusion on simple aggregation.",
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

ORDER = ["build_docx_12v5.py", "build_docx_3v4.py", "build_docx_4v4.py", "build_docx_5v4.py", "build_docx_6v5.py", "build_docx_7v5.py", "build_docx_8v5.py", "build_docx_app.py"]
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

G["FN"][:] = [RN(t) for t in G["FN"]]
exec(compile(tail, "tail", "exec"), G)
print("links:", len(LINKS), sorted(set(LINKS)))
