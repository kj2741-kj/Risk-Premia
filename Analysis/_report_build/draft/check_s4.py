"""Checks of the claims in the friend's Section 4 against our zero-cost 0930 data (run from the repo root: python -I Analysis/_report_build/draft/check_s4.py)."""
import sys, pickle, importlib
sys.path[:0] = ["Analysis/_report_build"]
import numpy as np, pandas as pd
import rb_core as R
from rb_core import STYLES
from engine import combine_returns
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
START = "2012-01-01"

# 1. contribution of each asset class to the cumulative log return of the four-bucket equal-weight portfolio
ews = {k: res["buckets"][k]["ew"] for k in R.CLASSICAL}
al, idx = R.align_intersection(list(ews.values()))
df = pd.concat(al, axis=1, keys=list(ews)).loc[START:]
w = 0.25
contrib = (df * w).sum()
print("contribution share of the four-bucket log return:", (contrib / contrib.sum()).round(2).to_dict())
print("vol (ann %):", {k: round(float(np.std(np.exp(df[k]) - 1, ddof=1) * np.sqrt(252) * 100), 1) for k in df}, "| book", round(float(np.std(np.exp((df*w).sum(axis=1)) - 1, ddof=1) * np.sqrt(252) * 100), 1))

# 2. product shares of the Energy bucket
e = res["buckets"]["c_energy"]
prod = pd.concat({R.LABEL.get(m[1], m[1]): res["products"][m]["ew"] for m in R.REPORT["c_energy"][1]}, axis=1).loc[START:].dropna()
cs = prod.sum()
print("energy product share of summed log return:", (cs / cs.sum()).round(2).to_dict())

# 3. correlations among Energy signals
L = pd.concat(e["ew_lines"], axis=1).loc[START:].dropna()
print("Energy signal correlations:\n", L.corr().round(2).to_string())

# 4. skewness by product and period, value sign
for m in R.REPORT["c_energy"][1]:
    s = res["products"][m]["styles"]["Skewness"]
    print(R.LABEL.get(m[1], m[1]), "Skew P1/P2/P3 mean daily x252:", [round(float(s.loc[a:b].mean() * 252), 3) for a, b in (("2012", "2016"), ("2017", "2021"), ("2022", "2026"))])

# 5. long and short legs for Henry Hub and RBOB (zero cost)
for m, st in ((("energy", "NatGas"), "Carry"), (("energy", "NatGas"), "CarryMom"), (("energy", "RBOB"), "Momentum"), (("energy", "WTI"), "Momentum")):
    r = res["products"][m]["styles"][st].loc[START:]
    pos = pd.Series(R.pos[m][st]).reindex(r.index).fillna(0.0).shift(1)    # positions earn the next day's return in the engine; sign check only
    sgn = pd.Series(R.pos[m][st]).reindex(r.index).fillna(0.0)
    print(m[1], st, "long-leg", round(float(r[sgn > 0].sum()), 2), "short-leg", round(float(r[sgn < 0].sum()), 2), "days long %", round(float((sgn > 0).mean() * 100)), "short %", round(float((sgn < 0).mean() * 100)))

# 6. contango share of days (F1 below the long-pair far tenor), 2012+
import os
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
LONG = {"precious": {"Gold": "F7", "Silver": "F6", "Platinum": "F5", "Palladium": "F5"}, "agri": {"Corn": "F6", "Wheat": "F6", "Soybean": "F7", "LiveCattle": "F7", "Sugar": "F6", "Coffee": "F6"}}
out = {}
for (a, p) in R.REPORT["c_energy"][1] + R.REPORT["c_metals"][1] + R.REPORT["c_precious"][1] + R.REPORT["c_agri"][1]:
    cfg = importlib.import_module(a)
    c = cfg.load_curve(p)
    far = "F13" if a in ("metals", "energy") else LONG[a if a != "softs" else "agri"][p]
    s = (c["F1"] - c[far]) / c["F1"]
    s = s.loc[START:].dropna()
    out[p] = round(float((s < 0).mean() * 100))
print("share of days in contango (F1 below long tenor), %:", out)

# 7. gold price move 2022 -> 2026
cfg = importlib.import_module("precious")
raw = cfg.load_f1_series_logret("Gold")
lp = raw["log_price"]
print("Gold continuous level 2022-01-03 vs 2026-09-30 (ratio):", round(float(np.exp(lp.loc["2026-09-30"] - lp.loc[:"2022-01-03"].iloc[-1])), 2))
