"""Test (2026-11-29, user request): Carry and Carry-Momentum for TTF and UK Gas with the short pair F1-F3 instead of F1-F2 (long pair F1-F13 unchanged).
Nothing in research/configs is changed; the two sleeves are recomputed here exactly as compute_products_v3.py does, then substituted into the
zero-cost and 5 bps constructions of rb_core and into the penalty construction of rb_penalty. Step 0 rebuilds the CURRENT F1-F2 sleeves with the
same code and checks they equal the pipeline's, so the comparison is like for like.
Run from the repo root:  python -I Analysis/_report_build/test_ttf_ukgas_f1f3.py"""
import os, sys, pickle, json
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["Analysis/_report_build", "research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np, pandas as pd
import rb_core as R
import liquidity_penalty as lp
import emissions as cfg
from engine import exec_shift, log_return_daily, log_return_transaction_cost, combine_returns
from carry_zsum import carry_z, carry_slope_change, summed_signal
from cross_asset_engine import combine_cross_asset
from run_regime_table import _metrics
from netting import sleeve_costs

OUT = "Analysis/_report_build/out"
S = "2012-01-01"
WIN = [("Full", "2012-01-01", None), ("2012-16", "2012-01-01", "2016-12-31"), ("2017-21", "2017-01-01", "2021-12-31"), ("2022-26", "2022-01-01", None)]

def ir(s, a=S, e=None):
    s = s.loc[a:e] if e else s.loc[a:]
    return round(_metrics(s.dropna())["ir"], 2)

def sleeves(p, short):
    """Carry and Carry-Momentum for product p with pairs [short, F1-F13]: (gross net-of-zero-cost returns, positions, trade units)."""
    curve = cfg.load_curve(p)
    raw = cfg.load_f1_series_logret(p)
    lp_, ph = raw["log_price"], raw["Phase"]
    pr = [short, ("F1", "F13")]
    out = {}
    pos_c = exec_shift(summed_signal([carry_z(curve, n, f, cfg.CARRY_ZSCORE_WINDOW) for n, f in pr], lp_.index), cfg.CARRY_SHIFT_N).fillna(0)
    pos_m = exec_shift(summed_signal([carry_slope_change(curve, n, f, cfg.CARRY_MOMENTUM_HORIZON) for n, f in pr], lp_.index), cfg.CARRY_MOMENTUM_SHIFT_N).fillna(0)
    for st, pos in (("Carry", pos_c), ("CarryMom", pos_m)):
        out[st] = dict(gross=log_return_daily(pos, lp_, 0, ph)[1],
                       pos=pos.reindex(lp_.index).fillna(0.0),
                       units=log_return_transaction_cost(pos.reindex(lp_.index).fillna(0.0), 20000, ph))
    return out

# ---------- step 0: rebuild the current F1-F2 sleeves and check them against the pipeline ----------
KEYS = {"TTF": ("emissions", "TTF"), "UKGas": ("emissions", "UKGas")}
for p, key in KEYS.items():
    cur = sleeves(p, ("F1", "F2"))
    for st in ("Carry", "CarryMom"):
        a, b = cur[st]["gross"].dropna(), R.GROSS[key][st].dropna()
        j = a.index.intersection(b.index)
        d = float((a.loc[j] - b.loc[j]).abs().max())
        assert d < 1e-12 and len(j) > 0.99 * len(b), (p, st, d, len(j), len(b))
        assert (cur[st]["pos"].reindex(R.pos[key][st].index).fillna(0) == R.pos[key][st]).all(), (p, st, "positions")
print("step 0 PASS: the F1-F2 sleeves rebuilt here equal the pipeline's (returns to 1e-12, positions identical)")

# ---------- step 1: the F1-F3 sleeves ----------
NEW = {p: sleeves(p, ("F1", "F3")) for p in KEYS}

# keep copies of the current state
G0 = {k: dict(v) for k, v in R.GROSS.items()}
P0 = {k: dict(v) for k, v in R.pos.items()}
trades, sigs = pickle.load(open(R.OUT / "products_trades.pkl", "rb"))
T0 = {k: dict(v) for k, v in trades.items()}

def use(variant):
    """variant 'current' = F1-F2 as in the pipeline, 'f1f3' = TTF and UK Gas with F1-F3"""
    for k in R.GROSS:
        R.GROSS[k] = dict(G0[k]); R.pos[k] = dict(P0[k]); trades[k] = dict(T0[k])
    if variant == "f1f3":
        for p, key in KEYS.items():
            for st in ("Carry", "CarryMom"):
                idx = G0[key][st].index
                R.GROSS[key][st] = NEW[p][st]["gross"].reindex(idx)
                R.pos[key][st] = NEW[p][st]["pos"].reindex(P0[key][st].index).fillna(0.0)
                trades[key][st] = NEW[p][st]["units"].reindex(T0[key][st].index).fillna(0.0)

VOL = lp.daily_notional_volume()
def port(group, tc, model, cap, p0=0.10):
    lp.TC_BPS = tc; lp.P0 = p0
    t = R.TC(tc)
    ews = []
    for k in group:
        mem = R.REPORT[k][1]; wb = 1.0 / len(group)
        unit = lambda key, idx, styles, wb=wb, n=len(mem): pd.DataFrame(cap * wb / n / len(styles), index=idx, columns=styles)
        sub = lambda d: {m: d[m] for m in mem}
        nets = lp.netted_nets_dyn(sub(t.nets), sub(trades), sub(sigs), sub(R.pos), sub(R.ph), unit, VOL, model)
        styles = {st: combine_cross_asset([nets[m][st] for m in mem if not nets[m][st].empty]) for st in R.STYLES}
        ews.append(combine_returns(list(styles.values()), "equal_weight"))
    if len(ews) == 1:
        return ews[0]
    al, _ = R.align_intersection(ews)
    return combine_returns(al, "equal_weight")

GROUPS = {"Gas and Emissions": ["pen"], "Petroleum + Gas and Emissions": ["petroleum", "pen"], "Gas and Emissions + NGL": ["pen", "ngl"], "All three buckets": ["petroleum", "pen", "ngl"]}
report = {}
for variant in ("current", "f1f3"):
    use(variant)
    r0 = R.run(0, keys=["petroleum", "pen", "ngl"])
    rep = {}
    # products
    for p, key in KEYS.items():
        for st in ("Carry", "CarryMom"):
            rep[f"{p} {st}"] = [ir(r0['products'][key]['styles'][st], a, e) for _, a, e in WIN]
        rep[f"{p} five-signal"] = [ir(r0['products'][key]['ew'], a, e) for _, a, e in WIN]
    # bucket
    b = r0["buckets"]["pen"]
    for st in ("Carry", "CarryMom"):
        rep[f"G&E {st}"] = [ir(b['styles'][st], a, e) for _, a, e in WIN]
    rep["G&E five-signal (EW)"] = [ir(b["ew"], a, e) for _, a, e in WIN]
    rep["G&E inverse vol"] = [ir(b["iv"], a, e) for _, a, e in WIN]
    s = b["ew"].loc[S:].dropna(); yr = s.groupby(s.index.year).sum(); best = int(yr.idxmax())
    rep["G&E 2021+22 share %"] = round(float((yr[2021] + yr[2022]) / yr.sum()) * 100)
    rep["G&E IR without best year"] = (best, ir(s[s.index.year != best]))
    rep["All three, zero cost"] = [ir(r0["books"]["energy3: EW signals / EW buckets"], a, e) for _, a, e in WIN]
    # cost layers
    for g, grp in GROUPS.items():
        rep[f"{g}: 0 / 5 bps / pen 100M / 250M / 500M / 1B"] = [ir(port(grp, 0, "none", 1.0)), ir(port(grp, 5, "none", 1.0))] + [ir(port(grp, 5, "sqrt", c * 1.0)) for c in (100, 250, 500, 1000)]
    report[variant] = rep
    print("done", variant, flush=True)

json.dump(report, open(f"{OUT}/test_ttf_ukgas_f1f3.json", "w"), indent=1)
pd.set_option("display.width", 220)
print("\nrows: [Full, 2012-16, 2017-21, 2022-26] for IR rows")
for k in report["current"]:
    print(f"{k:55s} current {str(report['current'][k]):40s} F1-F3 {report['f1f3'][k]}")
