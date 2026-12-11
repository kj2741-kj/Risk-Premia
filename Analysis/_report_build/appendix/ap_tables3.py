"""Appendix addition (2026-12-11, Kartavya's v3 draft, mentor comment 1): A12 = Carry position, passive long position and variability of the
curve slope for the 19 classical products (shown as Table A.10 after the 2026-12-11 renumbering in assemble_report.py). Same numbers as the
table in Risk_Premia_Report_Full_v3.docx, recomputed here from our 0930 data. Adds A12 to ap_tables.json.
Run from the repo root after ap_tables.py and ap_tables2.py: python -I Analysis/_report_build/appendix/ap_tables3.py"""
import os, sys, json, pickle, importlib
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["Analysis/_report_build", "Analysis/_report_build/draft", "research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np
import rb_core as R

A = "Analysis/_report_build/appendix"
S, E = R.REPORT_START, "2026-09-30"
T = json.load(open(f"{A}/ap_tables.json", encoding="utf-8"))
pos, ph = pickle.load(open(R.OUT / "products_pos.pkl", "rb"))
LONG = {"precious": {"Gold": "F7", "Silver": "F6", "Platinum": "F5", "Palladium": "F5"},
        "agri": {"Corn": "F6", "Wheat": "F6", "Soybean": "F7", "LiveCattle": "F7"}, "softs": {"Sugar": "F6", "Coffee": "F6"}}
far = lambda a, p: ("F1", "F13") if a in ("metals", "energy") else ("F1", LONG[a][p])
lab = lambda m: R.LABEL.get(m[1], m[1]).replace("Aluminium", "Aluminum")
CL = [("c_energy", "Energy"), ("c_metals", "Base Metals"), ("c_precious", "Precious Metals"), ("c_agri", "Agriculture")]

rows = []
for k, n in CL:
    for m in R.REPORT[k][1]:
        cfg = importlib.import_module(m[0])
        r = cfg.load_f1_series_logret(m[1])["log_price"].diff().loc[S:E].dropna()
        met = R._metrics(r)
        c = cfg.load_curve(m[1]); a, b = far(*m)
        s = ((c[a] - c[b]) / c[a]).loc[S:E].dropna()
        cp = pos[m]["Carry"].loc[S:E].dropna()
        rows.append([n, lab(m), f"{a}/{b}", f"{100 * (cp > 0).mean():.0f}%", f"{met['ret']:.1f}", f"{met['ir']:.2f}", f"{100 * s.std():.1f}"])
T["A12"] = dict(title="Carry position, passive long position and variability of the curve slope, classical asset classes, 2012–2026, before costs",
                header=["Group", "Product", "Pair", "Carry long (% of days)", "Passive long: return % a year", "Passive long: IR", "Slope s.d. (%)"],
                rows=rows, widths=[1.2, 1.0, 0.65, 0.9, 1.0, 0.8, 0.8],
                note="2012 to 30 September 2026, before costs. Carry long: share of days on which the Carry signal (Section 3.3) held a long position. "
                     "Passive long: a long position held on every day in the same continuous series the signals trade; return and IR as in Section 3.4. "
                     "Slope s.d.: standard deviation of the daily slope s(t) of the long tenor pair, equation (6), in percent.")
json.dump(T, open(f"{A}/ap_tables.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
for r in rows:
    print(r)

# 2026-12-11, mentor comment 36 (anchored at "Momentum and Carry behave much like a single position"): correlation of the five signal sleeves
# of the classical Energy portfolio, shown in the text as Table 3.2 (builder Table 4.2), not in the appendix.
import pandas as pd
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
NM = {"Momentum": "Momentum", "Carry": "Carry", "CarryMom": "Carry-Momentum", "Value": "Value", "Skewness": "Skewness"}
C = pd.concat(res["buckets"]["c_energy"]["styles"], axis=1).loc[S:E].dropna().corr()
T["X1"] = dict(title="Correlation of the daily returns of the five signals, Energy, 2012–2026, before costs",
               header=[""] + [NM[c] for c in C.columns], rows=[[NM[r]] + [f"{C.loc[r, c]:.2f}" for c in C.columns] for r in C.index],
               widths=[1.3, 1.0, 1.0, 1.15, 1.0, 1.0],
               note="Each signal is the equal-weight combination of its five products (WTI, Brent, RBOB, Heating Oil, Henry Hub).")
json.dump(T, open(f"{A}/ap_tables.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(T["X1"]["rows"])
