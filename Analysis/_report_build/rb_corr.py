"""Correlation analysis for the report (zero cost, 0930 basis): daily correlation of the risk-premia returns (five-signal equal-weight portfolio of each
product, and of each energy bucket), 2012-01-01 to 2026-09-30, pairwise on common dates. Run from the repo root: python -I Analysis/_report_build/rb_corr.py"""
import sys, pickle
sys.path[:0] = ["Analysis/_report_build"]
import pandas as pd
import rb_core as R

res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
ENERGY_BUCKETS = ["petroleum", "pen", "ngl"]
cols, grp = {}, {}
for k in ENERGY_BUCKETS:
    for m in R.REPORT[k][1]:
        nm = R.LABEL.get(m[1], m[1])
        cols[nm] = res["products"][m]["ew"].loc[R.REPORT_START:]
        grp[nm] = R.REPORT[k][0]
P = pd.concat(cols, axis=1)
C = P.corr(min_periods=250)
B = pd.concat({R.REPORT[k][0]: res["buckets"][k]["ew"].loc[R.REPORT_START:] for k in ENERGY_BUCKETS + ["c_energy", "c_metals", "c_precious", "c_agri"]}, axis=1).corr(min_periods=250)

order = list(cols)
within, across = {}, {}
for b in ("Petroleum", "Gas and Emissions", "NGL"):
    mem = [c for c in order if grp[c] == b]
    sub = C.loc[mem, mem]
    within[b] = float(sub.values[~(sub.index.values[:, None] == sub.columns.values[None, :])].mean())
for a, b in (("Petroleum", "Gas and Emissions"), ("Petroleum", "NGL"), ("Gas and Emissions", "NGL")):
    ma, mb = [c for c in order if grp[c] == a], [c for c in order if grp[c] == b]
    across[f"{a} / {b}"] = float(C.loc[ma, mb].values.mean())
print("product-level correlation of the five-signal EW portfolios (energy products)")
print(C.round(2).to_string())
print("\nmean pairwise correlation within bucket:", {k: round(v, 2) for k, v in within.items()})
print("mean pairwise correlation across buckets:", {k: round(v, 2) for k, v in across.items()})
print("\nbucket-level (EW PORT) correlation")
print(B.round(2).to_string())
with pd.ExcelWriter("Analysis/_report_build/out/correlations_tc0.xlsx") as xw:
    C.round(3).to_excel(xw, "Energy products")
    B.round(3).to_excel(xw, "Buckets")
    pd.DataFrame({"mean pairwise": {**within, **across}}).round(3).to_excel(xw, "Bucket averages")
