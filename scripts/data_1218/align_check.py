"""(1) Generic F-label switch vs calendar LTD in the new period: on the first day after each LTD the whole curve should shift by one tenor,
so mean |ln F_k(t) - ln F_{k+1}(t-1)| (shift) should be far below mean |ln F_k(t) - ln F_k(t-1)| (no shift) on that day, and the reverse on other days.
(2) Big-move days: move of every tenor and of the LME 3M series.
Run from repo root with RP_PRICES_DIR=Prices_1218: python -I align_check.py <new_calendar.xlsx>"""
import os, sys, warnings, importlib
warnings.filterwarnings("ignore")
sys.path[:0] = [os.path.join(os.getcwd(), d) for d in ("scripts", "research/configs", "research")]
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, pandas as pd

cal = pd.read_excel(sys.argv[1], sheet_name=None)
P = {"metals": {"Copper": "LP", "Aluminium": "LA", "Lead": "LL", "Zinc": "LX"},
     "energy": {"WTI": "CL", "Brent": "CO", "RBOB": "XB", "HeatingOil": "HO", "NatGas": "NG", "SingaporeGasoil": "QS"},
     "emissions": {"EUA": "MO", "TTF": "TZT", "UKGas": "FN"}, "ngl": {"Ethane": "CAP", "Propane": "BAP", "Butane": "DAE"},
     "naphtha": {"Naphtha": "KI"}, "mmb": {"NatGasoline": "MMB"},
     "precious": {"Gold": "GC", "Silver": "SI", "Platinum": "PL", "Palladium": "PA"},
     "agri": {"Corn": "C", "Wheat": "W", "Soybean": "S", "LiveCattle": "LC"}, "softs": {"Sugar": "SB", "Cocoa": "CC", "Coffee": "KC", "Cotton": "CT"}}
W0, W1 = pd.Timestamp("2026-09-30"), pd.Timestamp("2026-12-18")
bad = []
for a, prods in P.items():
    cfg = importlib.import_module(a)
    for p, root in prods.items():
        cv = cfg.load_curve(p)
        cols = [c for c in cv.columns if str(c).startswith("F")][:8]
        L = np.log(cv[cols].astype(float))
        L = L.loc["2026-08-01":]
        sh = pd.concat([(L[cols[k]] - L[cols[k + 1]].shift(1)).abs() for k in range(len(cols) - 1)], axis=1).mean(axis=1)
        ns = pd.concat([(L[c] - L[c].shift(1)).abs() for c in cols[:-1]], axis=1).mean(axis=1)
        sn = next(s for s in cal if s.split(" ")[0] == root)
        ltd = pd.to_datetime(cal[sn]["LAST_TRADEABLE_DT"]).dropna()
        ltd = ltd[(ltd >= W0) & (ltd < W1)]
        res = []
        for d in ltd:
            nxt = L.index[L.index > d]
            if not len(nxt):
                continue
            t = nxt[0]
            ok = sh[t] < ns[t]
            res.append(f"{d.strftime('%m-%d')}->{t.strftime('%m-%d')} shift {sh[t]:.4f} vs noshift {ns[t]:.4f} {'OK' if ok else 'XX'}")
            if not ok:
                bad.append((p, str(d.date())))
        # any other day in window where shift << noshift (unexpected label switch)?
        other = [d for d in L.loc[W0 + pd.Timedelta(days=1):].index if sh[d] < 0.5 * ns[d] and not any(abs((d - x).days) <= 4 for x in ltd)]
        print(f"{p:16} {root:4} {'; '.join(res) or 'no LTD in window'}{'  UNEXPECTED SHIFT DAYS ' + str([x.strftime('%m-%d') for x in other]) if other else ''}")
print("\nmisaligned:", bad)

print("\nBig-move days, log change of each tenor:")
for a, p, d in [("metals", "Aluminium", "2026-11-24"), ("ngl", "Propane", "2026-11-04"), ("ngl", "Butane", "2026-11-04"), ("energy", "WTI", "2026-11-04")]:
    cv = importlib.import_module(a).load_curve(p)
    cols = [c for c in cv.columns if str(c).startswith("F")][:14]
    ch = np.log(cv[cols].astype(float)).diff().loc[d]
    prev = cv.index[cv.index.get_loc(pd.Timestamp(d)) - 1]
    print(f"  {p} {d} (prev {prev.date()}):", " ".join(f"{c}:{v:+.3f}" for c, v in ch.items()))
lme = pd.read_excel(os.path.join("data", os.environ["RP_PRICES_DIR"], "Metals_Cash_3M_Updated.xlsx"), sheet_name="LME Cash and 3M", header=None)
hdr = lme.index[lme[0].astype(str).str.strip() == "Date"][0]
lme.columns = lme.iloc[hdr]; lme = lme.iloc[hdr + 1:].set_index("Date"); lme.index = pd.to_datetime(lme.index)
alu = [c for c in lme.columns if "ALU" in str(c).upper() or "LMAH" in str(c).upper()]
print("  LME aluminium cash/3M around 11-24:\n", lme[alu].loc["2026-11-19":"2026-11-27"].to_string())
