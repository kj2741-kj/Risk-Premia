"""Check of the claims taken from Kartavya's updated Section 5 (2026-11-29) for our Section 6 v5, on our zero-cost 0930 data.
Run from the repo root: python -I Analysis/_report_build/check/check_s6_k.py"""
import os, sys, pickle, json, importlib
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["Analysis/_report_build", "research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np, pandas as pd
import rb_core as R
from cross_asset_engine import combine_cross_asset
from engine import combine_returns
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
out = {}
S = "2012-01-01"
# ---- A. passive long portfolio, same two stages ----
lpx = {}
for k in R.ENERGY3:
    for (a, p) in R.REPORT[k][1]:
        cfg = importlib.import_module(a)
        lpx[(a, p)] = cfg.load_f1_series_logret(p)["log_price"]
pb = {k: combine_cross_asset([lpx[m].diff().dropna() for m in R.REPORT[k][1]]) for k in R.ENERGY3}
al, _ = R.align_intersection([pb[k] for k in R.ENERGY3])
pas = combine_returns(al, "equal_weight", vol_window=63).loc[S:].dropna()
strat = res["books"]["energy3: EW signals / EW buckets"].loc[S:].dropna()
def monthly(x): return x.groupby(x.index.to_period("M")).sum()
def reg(y, x):
    d = pd.concat([y, x], axis=1).dropna(); c = d.corr().iloc[0, 1]; b = np.cov(d.iloc[:, 0], d.iloc[:, 1])[0, 1] / d.iloc[:, 1].var()
    return dict(corr=round(c, 3), beta=round(b, 3), r2=round(c * c, 3))
ms, mp = monthly(strat), monthly(pas)
out["passive_energy"] = reg(ms, mp)
ir = lambda x: x.mean() / x.std() * np.sqrt(252)
out["passive_ir"] = round(ir(pas), 2); out["passive_cum_simple"] = round(np.exp(pas.sum()) - 1, 3)
for k in R.ENERGY3:
    out[f"passive_{k}"] = reg(monthly(res["buckets"][k]["ew"].loc[S:].dropna()), monthly(pb[k].loc[S:]))
d = pd.concat([ms, mp], axis=1, keys=["s", "p"]).dropna()
lo, hi = d.p.quantile(0.1), d.p.quantile(0.9)
out["tails_mean_month_%"] = dict(worst10=round(100 * d.s[d.p <= lo].mean(), 2), best10=round(100 * d.s[d.p >= hi].mean(), 2), mid=round(100 * d.s[(d.p > lo) & (d.p < hi)].mean(), 2))
EP = {"oil collapse": ("2014-07-01", "2016-02-29"), "covid": ("2020-01-01", "2020-04-30"), "rally 21-22": ("2021-01-01", "2022-06-30"), "decline 22-23": ("2022-07-01", "2023-06-30")}
out["episodes_simple"] = {e: (round(np.exp(strat.loc[a:b].sum()) - 1, 3), round(np.exp(pas.loc[a:b].sum()) - 1, 3)) for e, (a, b) in EP.items()}
# ---- B. turnover ----
pos, ph = pickle.load(open(R.OUT / "products_pos.pkl", "rb"))
tv = {}
for k in R.ENERGY3:
    for m in R.REPORT[k][1]:
        for s in ("Momentum", "Carry", "CarryMom"):
            x = pos[m][s].loc[S:]
            tv[(k, m[1], s)] = x.diff().abs().sum() / (len(x) / 252)
tv = pd.Series(tv).unstack()
tv["cm_over_max"] = tv.CarryMom / tv[["Momentum", "Carry"]].max(axis=1)
out["turnover_min_ratio"] = round(tv.cm_over_max.min(), 2)
out["turnover"] = tv.round(1).reset_index().astype(str).values.tolist()
# ---- C. breadth: product x style positive in P1, P2, P3 ----
P = met[(met.level == "product") & (met.series.isin(["Momentum", "Carry", "CarryMom", "Value", "Skewness"]))]
for k in R.ENERGY3:
    names = [R.LABEL.get(p, p) for _, p in R.REPORT[k][1]]
    q = P[P.name.isin(names) & P.window.isin(["P1 2012-16", "P2 2017-21", "P3 2022-"])].pivot_table(index=["name", "series"], columns="window", values="ir")
    out[f"breadth_{k}"] = [int((q > 0).all(axis=1).sum()), len(q)]
# ---- D. long / short legs (summed log return) ----
for (a, p) in [("emissions", "UKGas"), ("emissions", "TTF"), ("energy", "NatGas"), ("ngl", "Ethane"), ("ngl", "Butane"), ("ngl", "Propane")]:
    r = lpx[(a, p)].diff().loc[S:]
    o = {}
    for s in ("Momentum", "Carry", "CarryMom", "Value", "Skewness"):
        x = pos[(a, p)][s].reindex(r.index).fillna(0)
        o[s] = (round(float((x.clip(lower=0) * r).sum()), 2), round(float((x.clip(upper=0) * r).sum()), 2))
    out[f"legs_{p}"] = o
# ---- E. assorted IRs ----
def g(name, series, window="Full 2012-"):
    return round(float(met[(met.name == name) & (met.series == series) & (met.window == window)]["ir"].iloc[0]), 2)
W3 = ["P1 2012-16", "P2 2017-21", "P3 2022-"]
out["skew_TTF_UK_periods"] = {n: [g(n, "Skewness", w) for w in W3] for n in ("TTF", "UKGas", "UK Gas")  if not met[met.name == n].empty}
out["skew_periods_all"] = {n: [g(n, "Skewness", w) for w in W3] for n in ["WTI","Brent","RBOB","Heating Oil","Gas Oil","Henry Hub","TTF","UKGas","EUA","Ethane","Propane","Butane","Natural Gasoline"] if not met[met.name == n].empty}
out["carry_ngl"] = {n: g(n, "Carry") for n in ("Ethane", "Propane", "Butane", "Natural Gasoline")}
out["ew_products"] = {n: g(n, "EW PORT") for n in ["WTI","Brent","RBOB","Heating Oil","Gas Oil","Henry Hub","TTF","UKGas","EUA","Ethane","Propane","Butane","Natural Gasoline"] if not met[met.name == n].empty}
pet = met[(met.level == "product") & met.name.isin(["WTI","Brent","RBOB","Heating Oil","Gas Oil"]) & (met.window == "Full 2012-") & met.series.isin(["Momentum","Carry","CarryMom","Value","Skewness"])]
out["pet_best_strategy"] = pet.sort_values("ir").iloc[-1][["name", "series", "ir"]].tolist()
pe = res["buckets"]["petroleum"]["ew"].loc[S:]
yr = pe.groupby(pe.index.year).sum()
out["pet_2021_22_share"] = round(float((yr.loc[2021] + yr.loc[2022]) / yr.sum()), 3)
# ---- F. RBOB seasonality ----
cv = importlib.import_module("energy").load_curve("RBOB")
sl = (np.log(cv["F1"] / cv["F3"]) * 100).loc[S:].dropna()
out["rbob_f1f3_month"] = sl.groupby(sl.index.month).mean().round(1).tolist()
for p in ("Propane", "Butane", "Ethane"):
    cv = importlib.import_module("ngl").load_curve(p)
    sl = (np.log(cv["F2"] / cv["F4"]) * 100).loc[S:].dropna()
    out[f"{p}_f2f4_month"] = sl.groupby(sl.index.month).mean().round(1).tolist()
json.dump(out, open("Analysis/_report_build/check/check_s6_k.json", "w"), indent=1, default=str)
for k, v in out.items():
    if k != "turnover": print(k, v)
print(tv.round(1))
