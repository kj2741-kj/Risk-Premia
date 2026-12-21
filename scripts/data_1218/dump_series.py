"""Dump continuous series + needed curve tenors for every product, for the folder in RP_PRICES_DIR.
Run from repo root: RP_PRICES_DIR=<folder> python -I dump_series.py <out.pkl>"""
import os, sys, pickle, warnings, importlib
warnings.filterwarnings("ignore")
sys.path[:0] = [os.path.join(os.getcwd(), d) for d in ("scripts", "research/configs", "research")]
import pandas as pd

LONG = {"precious": {"Gold": "F7", "Silver": "F6", "Platinum": "F5", "Palladium": "F5"},
        "agri": {"Corn": "F6", "Wheat": "F6", "Soybean": "F7", "LiveCattle": "F7"},
        "softs": {"Sugar": "F6", "Cocoa": "F6", "Coffee": "F6", "Cotton": "F6"}}
PRODUCTS = {"metals": ["Copper", "Aluminium", "Lead", "Zinc"], "energy": ["WTI", "Brent", "RBOB", "HeatingOil", "NatGas", "SingaporeGasoil"],
            "emissions": ["EUA", "TTF", "UKGas"], "ngl": ["Ethane", "Propane", "Butane"], "naphtha": ["Naphtha"], "mmb": ["NatGasoline"],
            "precious": list(LONG["precious"]), "agri": list(LONG["agri"]), "softs": list(LONG["softs"])}
cfgs = {a: importlib.import_module(a) for a in PRODUCTS}
import rolling_continuous as rc


def pairs_for(a, p):
    if a in ("metals", "energy"):
        return [("F1", "F3"), ("F1", "F13")]
    if a in ("emissions", "naphtha", "mmb"):
        return cfgs[a].carry_pairs(p)
    if a == "ngl":
        return [("F2", "F4"), ("F2", "F14")]
    return [("F1", "F2"), ("F1", LONG[a][p])]


out = {}
for a, prods in PRODUCTS.items():
    cfg = cfgs[a]
    for p in prods:
        curve = cfg.load_curve(p)
        raw = cfg.load_f1_series_logret(p)
        need = sorted({t for pr in pairs_for(a, p) for t in pr} | {cfg.VALUE_CONTRACT})
        out[(a, p)] = dict(curve=curve[[c for c in need if c in curve.columns]].copy(), need=need, missing_cols=[c for c in need if c not in curve.columns],
                           raw=raw[[c for c in ("log_price", "Phase", "F1_raw", "is_roll_date") if c in raw.columns]].copy(), raw_cols=list(raw.columns),
                           value=cfg.VALUE_CONTRACT, pairs=pairs_for(a, p))
        print(a, p, raw.index.max().date(), flush=True)
pickle.dump(out, open(sys.argv[1], "wb"))
print("fallbacks", rc.ROLL_FALLBACK_COUNT["n"])
