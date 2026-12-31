"""Equity lines of a passive LONG and a passive SHORT position in every commodity (29 products of the seven buckets, Naphtha and US Power not included, as in descriptive_stats.py),
plus the equal weight of all 29 long and of all 29 short -> Analysis/Long_Short_All_1218.html (self-contained, light and dark; template long_short_all_template.html).
Basis 1218 (prices to 2026-12-18), from 2012, zero costs; position +1 / -1 every day in the strategies' roll-adjusted front-month log-return series (as in descriptive_stats.py).
Each product on its own dates (a day without a trade keeps the level); the equal weight is cross_asset_engine.combine_cross_asset (mean daily log return on the dates all 29 trade).
Statistics per window (Full / P1 / P2 / P3 / 2026 YTD): research/run_regime_table._metrics, same as every dashboard table.
Run from the repo root:  RP_PRICES_DIR=Prices_1218 python scripts/final_dashboard/long_short_all.py"""
import os, sys, json, importlib
os.environ.setdefault("RP_PRICES_DIR", "Prices_1218")
assert os.environ["RP_PRICES_DIR"] == "Prices_1218"
sys.path[:0] = ["research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np
import pandas as pd
from engine import log_return_daily
from run_regime_table import _metrics
from cross_asset_engine import combine_cross_asset
from fd_config import BUCKETS

START = "2012-01-01"
WINDOWS = [("full", "Full", "2012-2026", START, None), ("p1", "P1", "2012-2016", "2012-01-01", "2016-12-31"), ("p2", "P2", "2017-2021", "2017-01-01", "2021-12-31"),
           ("p3", "P3", "2022-2026", "2022-01-01", None), ("y26", "2026", "YTD", "2026-01-01", None)]
NAMES = {"Aluminium": "Aluminum", "HeatingOil": "Heating Oil", "RBOB": "RBOB Gasoline", "SingaporeGasoil": "Gas Oil (ICE Low Sulphur)", "NatGas": "US Natural Gas (Henry Hub)",
         "UKGas": "UK Gas (NBP)", "EUA": "EUA carbon allowances", "LiveCattle": "Live Cattle", "NatGasoline": "Natural Gasoline"}
GROUP = {"metals": "Base Metals", "petroleum": "Petroleum", "pen": "Gas and Emissions", "ngl": "NGL", "precious": "Precious Metals", "agri": "Agriculture", "softs": "Softs"}
members = [(key, mod, p) for key, (label, mem) in BUCKETS.items() for mod, p in mem if p != "Naphtha"]
assert len(members) == 29

long_ = {}
for key, mod, p in members:
    cfg = importlib.import_module(mod)
    r = cfg.load_f1_series_logret(p)
    lp, ph = r["log_price"], r["Phase"]
    _, net = log_return_daily(pd.Series(1.0, index=lp.index), lp, 0, ph)
    long_[p] = net.loc[START:].dropna()
    print("done", p, flush=True)
ew = combine_cross_asset(list(long_.values())).dropna()


def stats(s):
    m = _metrics(s.dropna())
    return dict(ret=round(m["ret"], 2), vol=round(m["vol"], 2), ir=round(m["ir"], 3), mdd=round(m["mdd"], 2))


def win_stats(s):
    out = {}
    for k, l, y, a, b in WINDOWS:
        x = s.loc[a:b] if b else s.loc[a:]
        out[k] = dict(long=stats(x), short=stats(-x))
    return out


master = sorted(set().union(*[set(s.index) for s in long_.values()]))
master = pd.DatetimeIndex(master)
def aligned(s):
    return s.cumsum().reindex(master).ffill().fillna(0.0)
res = dict(dates=[d.strftime("%Y-%m-%d") for d in master],
           products=[dict(key=p, name=NAMES.get(p, p), group=GROUP[k]) for k, m, p in members],
           groups=list(GROUP.values()),
           cum={p: [round(float(x), 4) for x in aligned(s)] for p, s in long_.items()},
           ew_cum=[round(float(x), 4) for x in aligned(ew)], ew_days=int(len(ew)),
           windows=[dict(key=k, label=l, years=y, start=a, end=b) for k, l, y, a, b in WINDOWS],
           stats={p: win_stats(s) for p, s in long_.items()}, ew_stats=win_stats(ew))
# checks: short log returns are minus the long ones, so the short equity is exp(-cum); spot-check one product against descriptive_stats.json
ds = {r["key"]: r for r in json.load(open("outputs/descriptive_stats_1218.json"))["long"]}
for p in ("WTI", "Gold", "Cocoa"):
    a, b = res["stats"][p]["full"]["long"], ds[p]
    assert abs(a["ret"] - b["ret"]) < 0.006 and abs(a["vol"] - b["vol"]) < 0.006, (p, a, b)
print("EW all 29, Full:", res["ew_stats"]["full"], "days", len(ew))
H = open("scripts/final_dashboard/long_short_all_template.html", encoding="utf8").read()
assert H.count("__DATA__") == 1
open("Analysis/Long_Short_All_1218.html", "w", encoding="utf8").write(H.replace("__DATA__", json.dumps(res)))
print("written Analysis/Long_Short_All_1218.html")
