"""Equity lines and key statistics of a basket of passive positions (user, 2026-12-30): LONG RBOB Gasoline, Heating Oil, Gas Oil (ICE Low Sulphur), Butane, Cocoa and SHORT US Natural Gas (Henry Hub),
UK Gas, Ethane, Wheat, plus the equal weight of the nine -> Analysis/Long_Short_Basket_1218.html (self-contained, light and dark).
Basis 1218 (prices to 2026-12-18), from 2012, zero costs. Each position is the strategies' roll-adjusted front-month log-return series times +1 (long) or -1 (short) every day (as in
descriptive_stats.py); the equal weight is cross_asset_engine.combine_cross_asset (the dashboards' equal weight across products: mean of the daily log returns on the dates every member has).
Statistics: research/run_regime_table._metrics (Return = exp(mean daily log return x 252) - 1, Volatility = std of daily simple returns x sqrt(252), Max drawdown on the compounded curve),
skewness / excess kurtosis of the daily log returns, % up days; per window Full / P1 / P2 / P3 / 2026 YTD. The nine positions were picked after looking at the long-only and short-only
tables, so the basket is in-sample by construction (said on the page).
Run from the repo root:  RP_PRICES_DIR=Prices_1218 python scripts/final_dashboard/long_short_basket.py"""
import os
import sys
import json
import importlib

os.environ.setdefault("RP_PRICES_DIR", "Prices_1218")
assert os.environ["RP_PRICES_DIR"] == "Prices_1218"
sys.path[:0] = ["research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np
import pandas as pd
from engine import log_return_daily
from run_regime_table import _metrics
from cross_asset_engine import combine_cross_asset

START = "2012-01-01"
WINDOWS = [("full", "Full", "2012-2026", START, None), ("p1", "P1", "2012-2016", "2012-01-01", "2016-12-31"), ("p2", "P2", "2017-2021", "2017-01-01", "2021-12-31"),
           ("p3", "P3", "2022-2026", "2022-01-01", None), ("y26", "2026", "YTD", "2026-01-01", None)]
# (module, product key, display name, side)
POS = [("energy", "RBOB", "RBOB Gasoline", 1), ("energy", "HeatingOil", "Heating Oil", 1), ("energy", "SingaporeGasoil", "Gas Oil (ICE Low Sulphur)", 1), ("ngl", "Butane", "Butane", 1),
       ("softs", "Cocoa", "Cocoa", 1), ("energy", "NatGas", "US Natural Gas (Henry Hub)", -1), ("emissions", "UKGas", "UK Gas (NBP)", -1), ("ngl", "Ethane", "Ethane", -1), ("agri", "Wheat", "Wheat", -1)]

raw = {}
for mod, p, name, side in POS:
    cfg = importlib.import_module(mod)
    r = cfg.load_f1_series_logret(p)
    lp, ph = r["log_price"], r["Phase"]
    _, net = log_return_daily(pd.Series(float(side), index=lp.index), lp, 0, ph)
    raw[name] = net.loc[START:].dropna()
ew = combine_cross_asset(list(raw.values())).dropna()
idx = ew.index
# components on exactly the same dates as the equal weight (same alignment as combine_cross_asset: cumulate, intersect the dates, difference)
common = None
for s_ in raw.values():
    common = s_.index if common is None else common.intersection(s_.index)
common = common.sort_values()
comp = {n: s_.cumsum().reindex(common).diff().dropna() for n, s_ in raw.items()}
assert all(c.index.equals(idx) for c in comp.values()), "components and equal weight are not on the same dates"
assert np.allclose(sum(comp.values()) / len(comp), ew.values, atol=1e-12), "equal weight != mean of the components"


def stats(s):
    s = s.dropna()
    m = _metrics(s)
    return dict(ret=round(m["ret"], 2), vol=round(m["vol"], 2), ir=round(m["ir"], 3), mdd=round(m["mdd"], 2), skew=round(float(s.skew()), 3), kurt=round(float(s.kurt()), 2),
                up=round(100 * float((s > 0).mean()), 1), obs=int(len(s)))


series = {"EW": ew, **comp}
res = dict(dates=[d.strftime("%Y-%m-%d") for d in idx],
           cum={k: [round(float(x), 5) for x in v.cumsum()] for k, v in series.items()},
           side={n: side for _, _, n, side in POS},
           windows=[dict(key=k, label=l, years=y, start=a, end=b) for k, l, y, a, b in WINDOWS],
           stats={k: {w[0]: stats(v.loc[w[3]:w[4]] if w[4] else v.loc[w[3]:]) for w in WINDOWS} for k, v in series.items()})
print("EW full:", res["stats"]["EW"]["full"])
for w in WINDOWS:
    print(w[1], {k: res["stats"][k][w[0]]["ir"] for k in ("EW",)})
for _, _, n, side in POS:
    print(f"{n:30s} {'long' if side > 0 else 'short'}", res["stats"][n]["full"])

HTML = open("scripts/final_dashboard/long_short_basket_template.html", encoding="utf8").read()
assert HTML.count("__DATA__") == 1
open("Analysis/Long_Short_Basket_1218.html", "w", encoding="utf8").write(HTML.replace("__DATA__", json.dumps(res)))
json.dump(res["stats"], open("outputs/long_short_basket_1218_stats.json", "w"))
print("written Analysis/Long_Short_Basket_1218.html")
