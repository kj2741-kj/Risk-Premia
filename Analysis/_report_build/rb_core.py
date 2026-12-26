"""Report build (2026-11-28): zero-cost / flat-cost results for the final report, on the 0930 basis, from the 0930 pipeline files.
gross sleeve = products_nets.pkl (5 bps) + the engine sleeve cost at 5 bps (verified against a direct tc=0 engine run, t_gross.py, max diff 4e-19);
a run at tc bps = gross - sleeve cost at tc, then product-level netting at tc (research/netting.py), same construction as scripts/final_dashboard/analyze_v3.py.
Run from the repo root with  python -I Analysis/_report_build/rb_core.py"""
import os, sys, pickle, json
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np, pandas as pd
from netting import sleeve_costs, netted, inverse_vol_weights, combine_with_weights
from engine import combine_returns
from cross_asset_engine import combine_cross_asset
from run_regime_table import _metrics
from fd_config import BUCKETS, STYLES, out_dir

OUT = out_dir("0930")
ROOT_OUT = "Analysis/_report_build/out"
os.makedirs(ROOT_OUT, exist_ok=True)
REPORT_START = "2012-01-01"
WINDOWS = [("Full 2012-", "2012-01-01", None), ("P1 2012-16", "2012-01-01", "2016-12-31"), ("P2 2017-21", "2017-01-01", "2021-12-31"),
           ("P3 2022-", "2022-01-01", "2026-12-31")]
LABEL = {"SingaporeGasoil": "Gas Oil", "NatGas": "Henry Hub", "HeatingOil": "Heating Oil", "LiveCattle": "Live Cattle", "NatGasoline": "Natural Gasoline"}

mod = {p: m for _, (_, ms) in BUCKETS.items() for m, p in ms}
mk = lambda ps: [(mod[p], p) for p in ps]
REPORT = {
    "c_energy": ("Energy", mk(["WTI", "Brent", "RBOB", "HeatingOil", "NatGas"])),
    "c_metals": ("Base Metals", BUCKETS["metals"][1]),
    "c_precious": ("Precious Metals", BUCKETS["precious"][1]),
    "c_agri": ("Agriculture", mk(["Corn", "Wheat", "Soybean", "Coffee", "LiveCattle", "Sugar"])),
    "petroleum": ("Petroleum", BUCKETS["petroleum"][1]),
    "pen": ("Gas and Emissions", BUCKETS["pen"][1]),
    "ngl": ("NGL", mk(["Ethane", "Propane", "Butane", "NatGasoline"])),
}
CLASSICAL = ["c_energy", "c_metals", "c_precious", "c_agri"]
ENERGY3 = ["petroleum", "pen", "ngl"]

nets5, meta = pickle.load(open(OUT / "products_nets.pkl", "rb"))
pos, ph = pickle.load(open(OUT / "products_pos.pkl", "rb"))
assert set(pos) == set(nets5)
GROSS = {}
for m, v in nets5.items():
    GROSS[m] = {}
    for s in STYLES:
        n = v[s]
        if n.empty:
            GROSS[m][s] = n
            continue
        GROSS[m][s] = n + sleeve_costs({s: pos[m][s]}, ph[m], 5, n.index)[s]


class TC:
    """Portfolio construction at a flat cost of tc bps (round trip), product-level netting, five styles."""
    def __init__(self, tc):
        self.tc = tc
        self.nets = {}
        for m, v in GROSS.items():
            self.nets[m] = {s: (x if x.empty else x - sleeve_costs({s: pos[m][s]}, ph[m], tc, x.index)[s]) for s, x in v.items()}
        self.meta = meta

    def adj(self, m, a=None):
        return netted(self.nets[m], pos[m], ph[m], self.tc, a)

    def style_lines(self, members, sleeves_of):
        out = {}
        for st in STYLES:
            ser = [sleeves_of(m)[st] for m in members if not self.nets[m][st].empty]
            out[st] = combine_cross_asset(ser) if len(ser) > 1 else ser[0]
        return out

    def bucket(self, members):
        styles = self.style_lines(members, lambda m: self.nets[m])
        ew_lines = self.style_lines(members, lambda m: self.adj(m))
        ew = combine_returns(list(ew_lines.values()), "equal_weight")
        w = inverse_vol_weights(list(styles.values()), 63)
        iv_lines = self.style_lines(members, lambda m: self.adj(m, w.set_axis(list(styles), axis=1)))
        iv = combine_with_weights(list(iv_lines.values()), w)
        return dict(styles=styles, ew=ew, iv=iv, ew_lines=ew_lines, w=w)

    def product_ports(self, m):
        lst = [self.nets[m][s] for s in STYLES]
        ew = combine_returns(list(self.adj(m).values()), "equal_weight")
        w = inverse_vol_weights(lst, 63)
        iv_s = self.adj(m, w.set_axis(list(STYLES), axis=1))
        return ew, combine_with_weights([iv_s[s] for s in STYLES], w)


def align_intersection(lst):
    cum = [x.cumsum() for x in lst]
    idx = cum[0].index
    for c in cum[1:]:
        idx = idx.intersection(c.index)
    idx = idx.sort_values()
    return [c.reindex(idx).diff() for c in cum], idx


def metrics_of(s):
    return {w: _metrics(s.loc[a:e] if e else s.loc[a:]) for w, a, e in WINDOWS}


def run(tc, keys=None):
    T = TC(tc)
    keys = keys or list(REPORT)
    res = dict(tc=tc, buckets={}, products={}, books={})
    for k in keys:
        res["buckets"][k] = T.bucket(REPORT[k][1])
        for m in REPORT[k][1]:
            if m not in res["products"]:
                ew, iv = T.product_ports(m)
                res["products"][m] = dict(styles=T.nets[m], ew=ew, iv=iv)
    for gname, g in (("classical", CLASSICAL), ("energy3", ENERGY3)):
        g = [k for k in g if k in res["buckets"]]
        if not g:
            continue
        for m1, t1 in (("ew", "EW"), ("iv", "IV")):
            al, idx = align_intersection([res["buckets"][k][m1] for k in g])
            for m2, t2 in (("equal_weight", "EW"), ("inverse_vol", "IV")):
                res["books"][f"{gname}: {t1} signals / {t2} buckets"] = combine_returns(al, m2, vol_window=63)
    return res


def flat(res):
    rows = []
    for k, b in res["buckets"].items():
        series = dict(b["styles"]); series["EW PORT"] = b["ew"]; series["Inverse Vol"] = b["iv"]
        for nm, s in series.items():
            for w, m in metrics_of(s).items():
                rows.append(dict(level="bucket", name=REPORT[k][0], series=nm, window=w, **m))
    for p, d in res["products"].items():
        series = dict(d["styles"]); series["EW PORT"] = d["ew"]; series["Inverse Vol"] = d["iv"]
        for nm, s in series.items():
            if s.empty:
                continue
            for w, m in metrics_of(s).items():
                rows.append(dict(level="product", name=LABEL.get(p[1], p[1]), series=nm, window=w, **m))
    for nm, s in res["books"].items():
        for w, m in metrics_of(s).items():
            rows.append(dict(level="book", name=nm, series="book", window=w, **m))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    # check: at 5 bps, with the repo buckets, reproduce final_v3.json (published, netted) for Metals, Petroleum and Gas and Emissions
    ref = json.load(open(OUT / "final_v3.json"))      # rebuilt 2026-11-29 on the netted construction (TTF / UK Gas Carry F1-F3)
    T5 = TC(5)
    close = lambda a, b: (a is None and (b is None or np.isnan(b))) or (a is not None and abs(a - b) <= 0.0006)
    n = 0
    for k in ("metals", "petroleum", "pen", "ngl", "precious", "agri", "softs"):
        b = T5.bucket(BUCKETS[k][1])
        rows = dict(b["styles"]); rows["EW PORT"] = b["ew"]; rows["Inverse Vol"] = b["iv"]
        for w, a, e in (("full", "2012-01-01", None), ("p1", "2012-01-01", "2016-12-31"), ("p2", "2017-01-01", "2021-12-31"), ("p3", "2022-01-01", "2026-12-31")):
            for r in ref["tabs"][k]["windows"][w]:
                m = _metrics(rows[r["name"]].loc[a:e] if e else rows[r["name"]].loc[a:])
                for f in ("ir", "ret", "vol", "mdd"):
                    assert close(r[f], m[f]), (k, w, r["name"], f, r[f], m[f])
                    n += 1
    print(f"check PASS: {n} published numbers reproduced at 5 bps with the repo buckets")
    for tc in (0, 5):
        res = run(tc)
        pickle.dump(res, open(f"{ROOT_OUT}/res_tc{tc}.pkl", "wb"))
        df = flat(res)
        df.to_csv(f"{ROOT_OUT}/metrics_tc{tc}.csv", index=False)
        f = df[(df.window == "Full 2012-") & (df.level != "product")]
        print(f"--- tc={tc} bps, Full 2012-: ir / ret / vol / mdd")
        print(f[["level", "name", "series", "ir", "ret", "vol", "mdd"]].round(2).to_string(index=False))
