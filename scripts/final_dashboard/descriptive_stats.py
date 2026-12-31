"""Descriptive statistics of the commodity universe on a passive LONG-ONLY and a passive SHORT-ONLY position (user, 2026-12-30; prof's request: "describe commodities, statistical
table ... return on long only position, return, volatility and basic statistical data, exchange"; also comment #53, each product's passive long return in the data section).
Basis 1218 (data/Prices_1218, prices to 2026-12-18), statistics from 2012-01-01 (the reporting start of every dashboard), zero costs.
Series: the roll-adjusted front-month (F1) log-return series of the strategies (rolling_continuous, 5th-trading-day roll), position +1 (long) or -1 (short) every day, so the table is
exactly what the strategies are measured against. Return, Volatility, Max drawdown and Return/Vol are research/run_regime_table._metrics (the same function as every dashboard table):
Return = exp(mean daily log return x 252) - 1, Volatility = std of the daily simple returns x sqrt(252), Max drawdown on the compounded curve, Return/Vol = Return / Volatility.
Skewness and excess kurtosis: sample skewness and excess kurtosis (pandas, bias-corrected) of the daily log returns. % up days = share of days with a positive daily return.
Universe: the 29 products of the seven buckets of the 1218 page without Naphtha (dropped from NGL, thin liquidity); US Power is not in it (no prices after 2026-11-02).
Run from the repo root:  RP_PRICES_DIR=Prices_1218 python scripts/final_dashboard/descriptive_stats.py
Writes Analysis/Descriptive_Stats_1218.xlsx (both tables) and outputs/descriptive_stats_1218.json (the numbers the report script reads)."""
import os
import sys
import json
import importlib
from pathlib import Path

os.environ.setdefault("RP_PRICES_DIR", "Prices_1218")
assert os.environ["RP_PRICES_DIR"] == "Prices_1218", "descriptive_stats.py is on the 1218 basis"
sys.path[:0] = ["research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np
import pandas as pd
from engine import log_return_daily
from run_regime_table import _metrics
from fd_config import BUCKETS, TAGS

START = "2012-01-01"
CUTOFF = pd.Timestamp(TAGS["1218"]["cutoff"])
NAMES = {"Aluminium": "Aluminum", "HeatingOil": "Heating Oil", "RBOB": "RBOB Gasoline", "SingaporeGasoil": "Gas Oil (ICE Low Sulphur)", "NatGas": "US Natural Gas (Henry Hub)",
         "UKGas": "UK Gas (NBP)", "EUA": "EUA carbon allowances", "LiveCattle": "Live Cattle", "NatGasoline": "Natural Gasoline"}
# exchanges as in the report's data table (Section 2) and the research pages' Notes tab
EXCH = {"WTI": "NYMEX", "Brent": "ICE Futures Europe", "RBOB": "NYMEX", "HeatingOil": "NYMEX", "SingaporeGasoil": "ICE Futures Europe", "NatGas": "NYMEX",
        "TTF": "ICE Endex", "UKGas": "ICE Futures Europe", "EUA": "ICE Endex", "Copper": "LME", "Aluminium": "LME", "Lead": "LME", "Zinc": "LME",
        "Ethane": "CME (swap)", "Propane": "CME (swap)", "Butane": "CME (swap)", "NatGasoline": "CME (swap)",
        "Gold": "COMEX", "Silver": "COMEX", "Platinum": "NYMEX", "Palladium": "NYMEX", "Corn": "CBOT", "Wheat": "CBOT", "Soybean": "CBOT", "LiveCattle": "CME",
        "Sugar": "ICE US", "Cocoa": "ICE US", "Coffee": "ICE US", "Cotton": "ICE US"}

members = [(key, label, mod, p) for key, (label, mem) in BUCKETS.items() for mod, p in mem if p != "Naphtha"]
assert len(members) == 29 and set(EXCH) == {m[3] for m in members}, (len(members), set(EXCH) ^ {m[3] for m in members})

rows = {"long": [], "short": []}
for key, label, mod, p in members:
    cfg = importlib.import_module(mod)
    raw = cfg.load_f1_series_logret(p)
    lp, ph = raw["log_price"], raw["Phase"]
    assert raw["F1_raw"].index.max() <= CUTOFF, (p, raw["F1_raw"].index.max())
    first = raw["F1_raw"].index.min()
    gross = {}
    for side, sgn in (("long", 1.0), ("short", -1.0)):
        pos = pd.Series(sgn, index=lp.index)
        gp, net = log_return_daily(pos, lp, 0, ph)
        assert np.allclose(gp.fillna(0), net.fillna(0)), "zero cost: net must equal gross"
        gross[side] = net
    assert np.allclose(gross["long"].fillna(0).values, -gross["short"].fillna(0).values)
    for side in ("long", "short"):
        s = gross[side].loc[START:].dropna()
        m = _metrics(s)
        rows[side].append(dict(bucket=label, bucket_key=key, product=NAMES.get(p, p), key=p, exchange=EXCH[p], data_start=str(first.date()), stats_start=str(s.index.min().date()),
                               obs=int(len(s)), ret=m["ret"], vol=m["vol"], ir=m["ir"], mdd=m["mdd"], skew=float(s.skew()), exkurt=float(s.kurt()), up=100 * float((s > 0).mean())))
    print("done", p, flush=True)

df = {k: pd.DataFrame(v) for k, v in rows.items()}
# checks: long and short are mirror images where they should be
L, S = df["long"], df["short"]
assert np.allclose(L["skew"], -S["skew"]) and np.allclose(L.exkurt, S.exkurt) and (L.obs == S.obs).all()      # log returns: the short series is exactly minus the long one
# Volatility is measured on SIMPLE returns (as in every dashboard table), exp(-r)-1 is not minus (exp(r)-1), so long and short volatility differ slightly (not identical)
print("max relative difference of long and short volatility:", float((abs(L.vol / S.vol - 1)).max()))
assert (abs(L.vol / S.vol - 1) < 0.15).all()
assert (L.stats_start == S.stats_start).all()
print(L[["product", "stats_start", "obs", "ret", "vol", "ir", "mdd", "skew", "exkurt", "up"]].round(2).to_string())
print(S[["product", "ret", "vol", "ir", "mdd", "skew", "exkurt", "up"]].round(2).to_string())

Path("outputs").mkdir(exist_ok=True)
json.dump({k: v.to_dict("records") for k, v in df.items()}, open("outputs/descriptive_stats_1218.json", "w"))
with pd.ExcelWriter("Analysis/Descriptive_Stats_1218.xlsx") as xw:
    for k, v in df.items():
        v.rename(columns=dict(bucket="Group", product="Product", exchange="Exchange", data_start="Data start", stats_start="Statistics start", obs="Obs", ret="Return % a year",
                              vol="Volatility % a year", ir="Return/Vol", mdd="Max drawdown %", skew="Skewness", exkurt="Excess kurtosis", up="% up days")).drop(columns=["bucket_key", "key"]).to_excel(xw, sheet_name=k.capitalize() + " only", index=False)
print("written Analysis/Descriptive_Stats_1218.xlsx")
