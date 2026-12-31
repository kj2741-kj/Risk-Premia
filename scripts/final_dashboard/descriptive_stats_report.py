"""Word report of the descriptive statistics (long-only and short-only, 1218 basis, from 2012) -> Analysis/Descriptive_Statistics_Long_Short_1218.docx
Reads outputs/descriptive_stats_1218.json (descriptive_stats.py). Standalone document, to be merged into the report later; table style as in the report (rules on top, under the header and at the
bottom, no vertical lines; Times New Roman; caption above, notes below; Max drawdown shown as a positive percentage, as in the report's performance table).
Run from the repo root after descriptive_stats.py."""
import json
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches

D = json.load(open("outputs/descriptive_stats_1218.json"))
GROUPS = [("metals", "Base Metals"), ("petroleum", "Petroleum"), ("pen", "Gas and Emissions"), ("ngl", "NGL"), ("precious", "Precious Metals"), ("agri", "Agriculture"), ("softs", "Softs")]
COLS = [("Product", 1.5, "l"), ("Exchange", 1.12, "l"), ("Return % a year", 0.55, "r"), ("Volatility % a year", 0.62, "r"), ("Return / Vol", 0.5, "r"), ("Max. drawdown %", 0.62, "r"),
        ("Skewness", 0.55, "r"), ("Excess kurtosis", 0.58, "r"), ("% up days", 0.46, "r")]

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(1)
st = doc.styles["Normal"]
st.font.name = "Times New Roman"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(6)


def para(text="", bold=False, italic=False, size=None, align=None, keep_next=False, space_after=None):
    p = doc.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align is not None: p.alignment = align
    p.paragraph_format.keep_with_next = keep_next
    if space_after is not None: p.paragraph_format.space_after = Pt(space_after)
    return p


def set_border(cell_or_tbl_pr, **edges):
    b = OxmlElement("w:tblBorders") if cell_or_tbl_pr.tag.endswith("tblPr") else OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if cell_or_tbl_pr.tag.endswith("tcPr") and edge.startswith("inside"):
            continue
        e = OxmlElement(f"w:{edge}")
        if edge in edges:
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(edges[edge])); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000")
        else:
            e.set(qn("w:val"), "nil")
        b.append(e)
    cell_or_tbl_pr.append(b)


def cell_text(cell, text, bold=False, italic=False, align="l", size=8):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
    p.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "r": WD_ALIGN_PARAGRAPH.RIGHT, "c": WD_ALIGN_PARAGRAPH.CENTER}[align]
    r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)


def fmt(x, nd):
    s = f"{x:.{nd}f}"
    return "0." + "0" * nd if float(s) == 0 else s      # no "-0.0"


def stat_table(side, caption, new_page=False):
    rows = D[side]
    cp = para(caption, bold=True, keep_next=True, space_after=3)
    cp.paragraph_format.page_break_before = new_page
    n_all = len(rows)
    t = doc.add_table(rows=1, cols=len(COLS))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_border(t._tbl.tblPr, top=8, bottom=8)
    mar = OxmlElement("w:tblCellMar")
    for side_ in ("left", "right"):
        e = OxmlElement(f"w:{side_}"); e.set(qn("w:w"), "50"); e.set(qn("w:type"), "dxa"); mar.append(e)
    t._tbl.tblPr.append(mar)
    for j, (h, w, a) in enumerate(COLS):
        c = t.rows[0].cells[j]; c.width = Inches(w)
        cell_text(c, h, bold=True, align="l" if a == "l" else "r")
        set_border(c._tc.get_or_add_tcPr(), bottom=4)
    trPr = t.rows[0]._tr.get_or_add_trPr(); h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trPr.append(h)
    for key, label in GROUPS:
        g = [r for r in rows if r["bucket_key"] == key]
        assert g, key
        gr = t.add_row()
        m = gr.cells[0].merge(gr.cells[-1])
        cell_text(m, f"{label} ({len(g)})", bold=True, italic=True)
        for r in g:
            row = t.add_row()
            vals = [r["product"], r["exchange"], fmt(r["ret"], 1), fmt(r["vol"], 1), fmt(r["ir"], 2), fmt(abs(r["mdd"]), 1), fmt(r["skew"], 2), fmt(r["exkurt"], 1), fmt(r["up"], 1)]
            for j, v in enumerate(vals):
                row.cells[j].width = Inches(COLS[j][1])
                cell_text(row.cells[j], v, align=COLS[j][2])
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
    return n_all


L, S = D["long"], D["short"]
obs = sorted({r["obs"] for r in L})
start = sorted({r["stats_start"] for r in L})
assert len(L) == len(S) == 29 and start == ["2012-01-02", "2012-01-03"], (len(L), start)

para("Descriptive statistics of the commodity universe", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para("Passive long and short positions in the front-month futures, 2012 to 18 December 2026", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
para("Tables 1 and 2 describe the 29 commodities of the study (seven groups) by the return of holding the front-month future every day, without any signal: Table 1 always long, Table 2 always short. "
     "The series are the roll-adjusted front-month series that the strategies trade, with the same roll rule, so the tables show the passive position against which every strategy is measured. "
     "Prices run through 18 December 2026 and the statistics start with the first trading days of January 2012, the reporting start of the performance tables. "
     "Naphtha is not included (thin liquidity) and neither is US Power (no prices after 2 November 2026).")
stat_table("long", "Table 1. Long-only position, January 2012 to 18 December 2026, before costs")
NOTES = ("Notes: Position: long one unit of the roll-adjusted front-month future every day, no transaction costs. Return: annualised compounded return (the exponential of the average daily log return times 252, minus one). "
         "Volatility: standard deviation of the daily returns times the square root of 252. Return / Vol: the ratio of the two. Max. drawdown: largest fall of the compounded value from its previous high, shown as a positive percentage. "
         "Skewness and excess kurtosis: of the daily log returns (a normal distribution has zero of both). % up days: share of days with a positive return. "
         f"Each series has {obs[0]:,} to {obs[-1]:,} daily observations from the first trading day of 2012. Exchanges: NYMEX, COMEX and CBOT are CME Group exchanges; ICE US is ICE Futures US; the NGL products are CME swaps on Mont Belvieu prices.")
p = para(NOTES, size=8.5, space_after=6)
stat_table("short", "Table 2. Short-only position, January 2012 to 18 December 2026, before costs", new_page=True)
NOTES2 = ("Notes: Position: short one unit of the same series, so each daily log return is minus that of Table 1: skewness changes sign, excess kurtosis is identical, and the share of up days is the share of down days of Table 1. "
          "Return, volatility and maximum drawdown are measured as in Table 1 on the compounded short position, so they are not exact mirror images of Table 1: the compounded return of a short is not minus that of a long, "
          "and the drawdown of a short comes from rises in price, not falls. No transaction costs, financing or collateral return.")
para(NOTES2, size=8.5)
out = "Analysis/Descriptive_Statistics_Long_Short_1218.docx"
doc.save(out)
print("written", out)
