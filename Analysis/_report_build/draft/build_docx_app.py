"""Appendix (2026-11-29): Appendix A (Sections 4-5), B (Section 6), C (Section 7), D (US Power). Every caption carries a Word bookmark
(AppTabA1, AppFigB1, ...) so that the body can link to it at assembly (see appendix_crossrefs.md). Data: Analysis/_report_build/appendix/ap_tables.json
(ap_tables.py) and ap_variants.json (ap_variants.py), all regenerated from our zero-cost 0930 data.
-> Risk_Premia_Draft_Appendix.docx. Run from the repo root:  python -I Analysis/_report_build/draft/build_docx_app.py"""
import json
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_ORIENT

D = "Analysis/_report_build/draft"
A = "Analysis/_report_build/appendix"
T = json.load(open(f"{A}/ap_tables.json", encoding="utf-8"))
V = json.load(open(f"{A}/ap_variants.json", encoding="utf-8"))
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1, H2, TABLE, CAP, NOTE, FIG = g["P"], g["H1"], g["H2"], g["TABLE"], g["CAP"], g["NOTE"], g["FIG"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_Appendix.docx"
BM_ID = [100]


def bookmark(par, name):
    BM_ID[0] += 1
    s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(BM_ID[0])); s.set(qn("w:name"), name)
    e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(BM_ID[0]))
    par._p.insert(0, s); par._p.append(e)


def TAB(tid, label=None, size=None):
    t = T[tid]
    lab = label or f"Table {tid[0]}.{tid[1:]}"
    bookmark(CAP(lab, t["title"]), f"AppTab{tid}")
    TABLE([t["header"]] + t["rows"], t["widths"], aligns=["l"] + ["c"] * (len(t["header"]) - 1), size=size or t.get("size", 8.5))
    if t.get("note"):
        NOTE("Notes: " + t["note"])


def FIGB(fid, path, width, title):
    FIG(path, width)
    bookmark(CAP(f"Figure {fid[0]}.{fid[1:]}", title), f"AppFig{fid}")


fmt = lambda x: f"{x:.2f}"
PORTS = ["Petroleum", "Gas and Emissions", "NGL", "Petroleum + Gas and Emissions", "Petroleum + NGL", "Gas and Emissions + NGL", "All three buckets", "NGL with Naphtha", "All three buckets with Naphtha"]

H1("Appendix")
P("The appendix gives the detail behind Sections 4 to 7 and the results for US Power, which is not part of any portfolio in the report. All results cover 1 January 2012 to 30 September 2026 (US Power from 2017) and are before transaction costs unless stated. IR is the information ratio, the annualised return divided by the annualised volatility (Section 3.4); the sub-periods are 2012–2016, 2017–2021 and 2022 to 30 September 2026. Unlike the body of the report, the appendix shows negative values as they are.", "j")

# ---------------- A ----------------
H2("Appendix A. Classical Asset Classes (Sections 4 and 5)")
TAB("A1"); TAB("A2")
FIGB("A1", f"{A}/fig_A2_signals_classical.png", 6.3, "Value of USD 100 invested in each signal and in the five-signal portfolio, by classical asset class, before costs (log scale)")
TAB("A3"); TAB("A4")
FIGB("A2", f"{A}/fig_A1_products_classical.png", 6.3, "Value of USD 100 invested in each product's five-signal portfolio, classical asset classes, before costs (log scale)")
TAB("A5"); TAB("A6"); TAB("A7"); TAB("A8"); TAB("A9"); TAB("A10"); TAB("A11")

# ---------------- B ----------------
H2("Appendix B. Energy Buckets (Section 6)")
TAB("B1"); TAB("B2")
FIGB("B1", f"{A}/fig_B2_signals_energy.png", 6.0, "Value of USD 100 invested in each signal and in the five-signal portfolio, by energy bucket, before costs (log scale)")
TAB("B3"); TAB("B4")
FIGB("B2", f"{A}/fig_B1_products_energy.png", 6.0, "Value of USD 100 invested in each product's five-signal portfolio, energy buckets, before costs (log scale)")
for _t in ("B5", "B6", "B7", "B8", "B9", "B10", "B11", "B12", "B13", "B14", "B15", "B16", "B17", "B18"):
    TAB(_t)

# ---------------- C ----------------
H2("Appendix C. Liquidity, Transaction Costs and Capacity (Section 7)")
TAB("C1"); TAB("C2")
bookmark(CAP("Table C.3", "Information ratio under flat transaction costs, 2012–2026"), "AppTabC3")
rows = [["Portfolio", "0 bps", "5 bps", "10 bps", "20 bps"]] + [[p] + [fmt(r[0]) for r in V[f"flat|{p}"]] for p in PORTS]
TABLE(rows, [2.6, 0.9, 0.9, 0.9, 0.9], aligns=["l", "c", "c", "c", "c"], size=8.5)
NOTE("Notes: round-trip cost, charged on each product's net trade across its five signals.")
bookmark(CAP("Table C.4", "Headline penalty: return, volatility, drawdown and information ratio by portfolio size, 2012–2026"), "AppTabC4")
rows = [["Portfolio", "Capital", "Return % a year", "Volatility % a year", "Max. drawdown %", "IR"]]
for p in PORTS:
    for c, r in zip(("USD 100M", "USD 250M", "USD 500M", "USD 1B"), V[f"Headline|{p}"]):
        rows.append([p, c, f"{r[1]:.1f}", f"{r[2]:.1f}", f"{abs(r[3]):.1f}", fmt(r[0])])
TABLE(rows, [2.4, 0.8, 0.8, 0.85, 0.85, 0.6], aligns=["l", "c", "c", "c", "c", "c"], size=8)
NOTE("Notes: flat cost of 5 basis points plus the market-impact penalty with a 10% threshold, Y = 1 and 12-month strip volume; capital is that of the portfolio shown. Maximum drawdown is shown as a positive percentage loss.")
bookmark(CAP("Table C.5", "Information ratio of every energy portfolio under each variant of the penalty, 2012–2026"), "AppTabC5")
rows = [["Variant", "Portfolio", "USD 100M", "USD 250M", "USD 500M", "USD 1B"]]
for vname in ("Headline", "Threshold 5%", "Threshold 20%", "No threshold", "Y = 0.5", "Held-contract volume"):
    for p in PORTS:
        rows.append([vname, p] + [fmt(r[0]) for r in V[f"{vname}|{p}"]])
TABLE(rows, [1.35, 2.35, 0.7, 0.7, 0.7, 0.7], aligns=["l", "l", "c", "c", "c", "c"], size=7.5)
NOTE("Notes: flat cost of 5 basis points plus the penalty. Headline: threshold 10%, Y = 1, participation measured against the 12-month strip. No threshold: the square-root law charged on the whole participation. Held-contract volume: participation measured against the volume of the contract the signals hold. Naphtha enters a five-product NGL bucket.")

PP = json.load(open(f"{A}/ap_penalty_products.json", encoding="utf-8"))
bookmark(CAP("Table C.6", "Annual cost of the penalty by product in the portfolio of all three buckets, per cent of the portfolio's capital, 2012–2026"), "AppTabC6")
caps = ("100", "250", "500", "1000")
rows = [["Product", "USD 100M", "USD 250M", "USD 500M", "USD 1B"]]
for prod in PP["All three buckets"]["100"]:
    rows.append([prod.replace("UKGas", "UK Gas")] + [f"{PP['All three buckets'][c][prod]:.2f}" for c in caps])
TABLE(rows, [2.2, 1.0, 1.0, 1.0, 1.0], aligns=["l", "c", "c", "c", "c"], size=8.5)
NOTE("Notes: flat cost of 5 basis points plus the penalty with a 10% threshold and Y = 1. The same calculation for the NGL portfolio on its own reproduces Table 7.5.")

# ---------------- D ----------------
H2("Appendix D. US Power")
TAB("D1"); TAB("D2")

exec(compile(tail, "tail", "exec"), g)
