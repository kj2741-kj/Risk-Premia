"""Liquidity-penalty table for the report (0930 basis, equal weight across signals, products and buckets).
Cost layers per portfolio: (1) no cost, (2) flat 5 bps (netted at product level), (3) flat cost plus the square-root penalty above a participation threshold
P0 of a day's strip volume (liquidity_penalty.py, Y = 1), at portfolio capital C = USD 100M, 250M, 500M, 1B; plus a flat-cost sensitivity (0, 5, 10, 20 bps) and a P0 = 5% sensitivity.
The penalty is charged on the dollars each product actually holds (netted_nets_dyn, constant equal weights: C x bucket weight / n products / 5 signals per sleeve unit).
Run from the repo root:  python -I Analysis/_report_build/rb_penalty.py"""
import sys, pickle
sys.path[:0] = ["Analysis/_report_build"]
import numpy as np, pandas as pd
import rb_core as R
import liquidity_penalty as lp
from engine import combine_returns
from cross_asset_engine import combine_cross_asset
from run_regime_table import _metrics
from fd_config import STYLES

trades, sigs = pickle.load(open(R.OUT / "products_trades.pkl", "rb"))
VOL = lp.daily_notional_volume()
_T = {}
def T(tc):
    if tc not in _T:
        _T[tc] = R.TC(tc)
    return _T[tc]

GROUPS = {"Energy (classical)": ["c_energy"], "Petroleum": ["petroleum"], "Gas and Emissions": ["pen"], "NGL": ["ngl"], "Petroleum + NGL": ["petroleum", "ngl"], "Petroleum + Gas and Emissions": ["petroleum", "pen"],
          "Gas and Emissions + NGL": ["pen", "ngl"], "Energy-only portfolio": ["petroleum", "pen", "ngl"]}


def port(group, tc, model, cap, p0=0.10):
    lp.TC_BPS = tc
    lp.P0 = p0
    t = T(tc)
    ews = []
    for k in group:
        mem = R.REPORT[k][1]
        wb = 1.0 / len(group)
        unit = lambda key, idx, styles, wb=wb, n=len(mem): pd.DataFrame(cap * wb / n / len(styles), index=idx, columns=styles)
        sub = lambda d: {m: d[m] for m in mem}
        nets = lp.netted_nets_dyn(sub(t.nets), sub(trades), sub(sigs), sub(R.pos), sub(R.ph), unit, VOL, model)
        styles = {st: (combine_cross_asset([nets[m][st] for m in mem if not nets[m][st].empty]) if len(mem) > 1 else nets[mem[0]][st]) for st in STYLES}
        ews.append(combine_returns(list(styles.values()), "equal_weight"))
    if len(ews) == 1:
        return ews[0]
    al, _ = R.align_intersection(ews)
    return combine_returns(al, "equal_weight")


def met(s):
    m = _metrics(s.loc[R.REPORT_START:])
    return m["ir"], m["ret"], m["vol"], m["mdd"]


# ---- validation: no penalty at tc must equal the netted construction of rb_core ----
for tc in (0, 5):
    res = R.run(tc, keys=["c_energy", "petroleum", "pen", "ngl"])
    for g, k in (("Petroleum", "petroleum"), ("Gas and Emissions", "pen"), ("NGL", "ngl"), ("Energy (classical)", "c_energy")):
        a, b = port(GROUPS[g], tc, "none", 1.0).dropna(), res["buckets"][k]["ew"].dropna()
        j = a.index.intersection(b.index)
        d = float((a.loc[j] - b.loc[j]).abs().max())
        assert d < 1e-9, (tc, g, d)
    a = port(GROUPS["Energy-only portfolio"], tc, "none", 1.0).dropna()
    b = res["books"]["energy3: EW signals / EW buckets"].dropna() if "energy3: EW signals / EW buckets" in res["books"] else None
    if b is not None:
        j = a.index.intersection(b.index)
        assert float((a.loc[j] - b.loc[j]).abs().max()) < 1e-9
print("validation PASS: dynamic-dollar build with no penalty equals rb_core netted buckets at 0 and 5 bps")

rows = []
CAPS = (100, 250, 500, 1000)
for g, grp in GROUPS.items():
    for tc in (0, 5, 10, 20):
        ir, ret, vol, mdd = met(port(grp, tc, "none", 1.0))
        rows.append(dict(portfolio=g, case="flat cost", tc_bps=tc, capital_m=None, p0=None, ir=ir, ret=ret, vol=vol, mdd=mdd))
    for p0 in (0.10, 0.05):
        for cap in CAPS:
            ir, ret, vol, mdd = met(port(grp, 5, "sqrt", cap, p0))
            rows.append(dict(portfolio=g, case="5 bps + sqrt penalty", tc_bps=5, capital_m=cap, p0=p0, ir=ir, ret=ret, vol=vol, mdd=mdd))
    print("done", g, flush=True)
df = pd.DataFrame(rows)
df.to_csv("Analysis/_report_build/out/penalty_table.csv", index=False)

# per-product liquidity facts (Calendar 2025) and the participation of one sleeve unit in the energy-only portfolio at USD 250M
liq = pd.read_csv("Analysis/Liquidity_Cal2025_results.csv").set_index("product")
prow = []
for k in ("petroleum", "pen", "ngl"):
    mem = R.REPORT[k][1]
    for m in mem:
        unit_usd = 250e6 / 3 / len(mem) / 5
        prow.append(dict(bucket=R.REPORT[k][0], product=R.LABEL.get(m[1], m[1]), daily_volume_usd_m=VOL[m[1]] / 1e6,
                         unit_usd_m_at_250m=unit_usd / 1e6, one_unit_pct_of_volume=100 * unit_usd / VOL[m[1]], full_net_5units_pct=100 * 5 * unit_usd / VOL[m[1]]))
pdf = pd.DataFrame(prow)
pdf.to_csv("Analysis/_report_build/out/penalty_products_250m.csv", index=False)

pd.set_option("display.width", 200)
fc = df[df.case == "flat cost"].pivot(index="portfolio", columns="tc_bps", values="ir").reindex(list(GROUPS))
print("\nSharpe by flat cost (bps)"); print(fc.round(2).to_string())
for p0 in (0.10, 0.05):
    pv = df[(df.case != "flat cost") & (df.p0 == p0)].pivot(index="portfolio", columns="capital_m", values="ir").reindex(list(GROUPS))
    print(f"\nSharpe with 5 bps + sqrt penalty, threshold {p0:.0%}, capital USD m"); print(pv.round(2).to_string())
print("\nParticipation of one sleeve unit at USD 250M (energy-only portfolio)"); print(pdf.round(2).to_string(index=False))
