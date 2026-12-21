import pickle, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
A = pickle.load(open(sys.argv[1], "rb")); B = pickle.load(open(sys.argv[2], "rb"))
CUT = pd.Timestamp("2026-09-30")
pd.set_option("display.width", 250)
print(f"{'product':22} {'hist':>6} {'newdays':>7} {'rolls':>5} {'NaN need (new)':28} {'max|r| new':>10} {'z':>5} {'date':>10} {'Phase new':18}")
flags = []
for k in B:
    a, b = A[k], B[k]
    # 1) history identical up to cutoff
    ra, rb = a["raw"], b["raw"].loc[:CUT]
    same = ra.index.equals(rb.index) and np.allclose(ra["log_price"].values, rb["log_price"].values, equal_nan=True) and (ra["Phase"].astype(str).values == rb["Phase"].astype(str).values).all()
    ca, cb = a["curve"], b["curve"].loc[:CUT]
    csame = ca.index.equals(cb.index) and np.allclose(ca.values.astype(float), cb.values.astype(float), equal_nan=True)
    new = b["raw"].loc[b["raw"].index > CUT]
    cn = b["curve"].loc[b["curve"].index > CUT]
    nan_need = {c: int(cn[c].isna().sum()) for c in cn.columns if cn[c].isna().sum()}
    r = new["log_price"].diff().dropna() if len(new) else pd.Series(dtype=float)
    # use full continuous series for returns incl. first new day
    lp = b["raw"]["log_price"]
    rr = lp.diff()
    hist_sd = rr.loc["2024-01-01":CUT].std()
    rn = rr.loc[rr.index > CUT]
    i = rn.abs().idxmax()
    z = abs(rn[i]) / hist_sd
    rolls_new = new.index[new["is_roll_date"].astype(bool)] if "is_roll_date" in new else []
    ph = new["Phase"].value_counts().to_dict()
    lpnan = int(new["log_price"].isna().sum())
    print(f"{k[1]:22} {'OK' if same and csame else 'DIFF':>6} {len(new):7} {len(rolls_new):5} {str(nan_need)[:28]:28} {rn[i]:10.4f} {z:5.1f} {str(i.date()):>10} {str(ph)[:40]}")
    if not (same and csame): flags.append((k, "history differs"))
    if nan_need: flags.append((k, "NaN in needed tenors", nan_need, list(cn.index[cn.isna().any(axis=1)].strftime('%m-%d'))[:12]))
    if lpnan: flags.append((k, "NaN log_price in new", lpnan))
    if z > 5: flags.append((k, "large move", str(i.date()), round(float(rn[i]), 4), round(float(z), 1)))
    b["_rolls_new"] = [str(d.date()) for d in rolls_new]
print("\nFLAGS:")
for f in flags: print(" ", f)
print("\nROLL DATES in new period:")
for k in B: print(f"  {k[1]:16}", B[k]["_rolls_new"])
# common calendar of dates across products in new period
allidx = {k[1]: B[k]["raw"].index[B[k]["raw"].index > CUT] for k in B}
bd = pd.bdate_range("2026-10-01", "2026-12-18")
print("\nweekdays missing per product (new period):")
for p, ix in allidx.items():
    miss = [d.strftime("%m-%d") for d in bd if d not in ix]
    print(f"  {p:16} {len(ix):3} days, missing {miss}")
