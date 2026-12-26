"""Check the 18-Dec Volume/OI download against older volume sources on overlapping dates, and audit coverage.
Run from data/: python -I vol_check.py"""
import sys, warnings
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, pandas as pd

NEWV = "VolOI_20260930_20261218_20261221_135704-20261221T193307Z-1-001/VolOI_20260930_20261218_20261221_135704/Volume_OI_FullCurve.xlsx"
DROPV = "Prices_20260930_20261218_20261221_135040-20261221T190704Z-1-001/Prices_20260930_20261218_20261221_135040/Volume_OI_FullCurve.xlsx"


def parse(df):
    df = df.dropna(how="all")
    h = df.index[df.iloc[:, 0].astype(str).str.strip() == "Date"]
    if not len(h):
        return None
    i = df.index.get_loc(h[0])
    cols = [str(c).strip() for c in df.iloc[i]]
    d = df.iloc[i + 1:].copy(); d.columns = cols
    d = d[pd.to_datetime(d["Date"], errors="coerce").notna()]
    d.index = pd.to_datetime(d.pop("Date")); d = d.loc[:, [c for c in d.columns if c.startswith("F")]].apply(pd.to_numeric, errors="coerce")
    return d


def load(path):
    return {k: parse(v) for k, v in pd.read_excel(path, sheet_name=None, header=None).items()}


N = load(NEWV)
D = load(DROPV)
same = [k for k in N if k in D and ((N[k] is None and D[k] is None) or (N[k] is not None and D[k] is not None and N[k].equals(D[k])))]
print(f"VolOI file vs Volume file in the price drop: {len(same)}/{len(N)} sheets identical; differing: {[k for k in N if k not in same]}")

old_full = load("Prices_1029_merged/Volume_OI_FullCurve_20240102_20261029.xlsx")
gpe = load("Emissions_1029/Gas_Power_Emissions_Futures.xlsx")
npx = pd.read_excel("Prices_1103/New_Products_Futures_2006_to_date.xlsx", sheet_name=None, header=None)
newp = {k: parse(v) for k, v in npx.items()}
mmbx = load("Prices_1029_merged/NGL_MMB_Futures.xlsx")
print("New_Products sheets:", list(newp)); print("MMB sheets:", list(mmbx)); print("GPE sheets:", list(gpe))


def pick(dct, *keys):
    for k in keys:
        for s in dct:
            if s.strip().upper() == k.upper():
                return dct[s]
    return None


ref = {}
for k in N:
    if k in old_full:
        ref[k] = ("1029 full curve", old_full[k])
ref.update({"TZT_Vol": ("GPE TTF_VOL", pick(gpe, "TTF_VOL")), "TZT_OI": ("GPE TTF_OI", pick(gpe, "TTF_OI")),
            "MO_Vol": ("GPE EUA_VOL", pick(gpe, "EUA_VOL")), "MO_OI": ("GPE EUA_OI", pick(gpe, "EUA_OI")),
            "MMB_Vol": ("MMB VOL", pick(mmbx, "MMB VOL")), "MMB_OI": ("MMB OI", pick(mmbx, "MMB OI"))})
if "NG_Vol" not in old_full:
    ref.update({"NG_Vol": ("GPE HH_VOL", pick(gpe, "HH_VOL")), "NG_OI": ("GPE HH_OI", pick(gpe, "HH_OI"))})
for s, df in newp.items():
    u = s.upper()
    if df is None:
        continue
    if "UK" in u or "NBP" in u or u.startswith("FN"):
        if "VOL" in u: ref["FN_Vol"] = ("NewProducts " + s, df)
        if "OI" in u or "OPEN" in u: ref["FN_OI"] = ("NewProducts " + s, df)
    if "NAPH" in u or u.startswith("KI"):
        if "VOL" in u: ref["KI_Vol"] = ("NewProducts " + s, df)
        if "OI" in u or "OPEN" in u: ref["KI_OI"] = ("NewProducts " + s, df)

print(f"\n{'sheet':9} {'reference':28} {'overlap days':>12} {'cells':>6} {'equal':>6} {'max rel diff':>12}  first diffs")
for k, n in N.items():
    if n is None:
        continue
    if k not in ref or ref[k][1] is None:
        print(f"{k:9} {'(no older source)':28}"); continue
    name, o = ref[k]
    dates = n.index.intersection(o.index)
    cols = [c for c in n.columns if c in o.columns]
    a, b = n.loc[dates, cols], o.loc[dates, cols]
    both = a.notna() & b.notna()
    eq = (np.isclose(a.fillna(0), b.fillna(0), rtol=1e-9) & both)
    nb = int(both.values.sum())
    rel = ((a - b).abs() / b.abs().replace(0, np.nan)).where(both).max().max()
    diffs = [(str(d.date()), c, a.at[d, c], b.at[d, c]) for d in dates for c in cols if both.at[d, c] and not eq.at[d, c]][:3]
    nan_mis = int((a.isna() ^ b.isna()).values.sum())
    print(f"{k:9} {name[:28]:28} {len(dates):12} {nb:6} {int(eq.values.sum()):6} {rel if rel == rel else 0:12.4f}  {diffs} {'NaN-mismatch cells ' + str(nan_mis) if nan_mis else ''}")

print("\nCoverage of the 12-month strip (F1..F12) in the new period, volume sheets of report products:")
REP = ["LP", "LA", "LX", "LL", "GC", "SI", "PL", "PA", "CL", "CO", "XB", "HO", "QS", "NG", "TZT", "FN", "MO", "CAP", "BAP", "DAE", "MMB", "KI", "C", "W", "S", "LC", "SB", "CC", "KC", "CT"]
bd = pd.bdate_range("2026-10-01", "2026-12-18")
for r in REP:
    v = N.get(f"{r}_Vol"); oi = N.get(f"{r}_OI")
    v = v.loc["2026-10-01":]; oi = oi.loc["2026-10-01":]
    strip = [f"F{i}" for i in range(1, 13) if f"F{i}" in v.columns]
    sv = v[strip].sum(axis=1, min_count=1)
    missing_days = [d.strftime("%m-%d") for d in bd if d not in v.index]
    zero_days = int((sv.fillna(0) == 0).sum())
    tenor_nan = {c: int(v[c].isna().sum()) for c in strip if v[c].isna().sum() > 0}
    print(f"  {r:4} days {len(v):2} (OI {len(oi):2}) missing wkdays {missing_days} | strip ADV {sv.mean():12,.0f} | zero-volume days {zero_days:2} | NaN cells by tenor {tenor_nan}")
