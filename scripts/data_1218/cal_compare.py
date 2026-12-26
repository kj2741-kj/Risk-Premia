"""Compare the calendars the 0930 pipeline uses with the new full calendar.
Run from repo root: RP_PRICES_DIR=Prices_0930 python -I <this> <new_calendar.xlsx>"""
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = [os.path.join(os.getcwd(), "scripts")]
sys.stdout.reconfigure(encoding="utf-8")
import pandas as pd
import rolling_continuous as rc

NEW = sys.argv[1]
newx = pd.read_excel(NEW, sheet_name=None)

# (label, calendar file, config dict, code)
items = []
for code in ["LP", "LA", "LX", "LL"]:
    items.append((code, rc.METALS_CALENDAR_FILE, rc.METALS_CONFIG, code))
for code in ["CL", "CO", "XB", "HO", "NG", "QS"]:
    items.append((code, rc.ENERGY_CALENDAR_FILE, rc.ENERGY_CONFIG, code))
for code in ["GC", "SI", "PL", "PA"]:
    items.append((code, rc.PRECIOUS_CALENDAR_FILE, rc.PRECIOUS_CONFIG, code))
for code in ["CAP", "BAP", "DAE"]:
    items.append((code, rc.NGL_CALENDAR_FILE, rc.NGL_CONFIG, code))
for code in ["MO", "TZT", "FN"]:
    items.append((code, rc.EMISSIONS_CALENDAR_FILE, rc.EMISSIONS_CONFIG, code))
items.append(("KI", rc.NAPHTHA_CALENDAR_FILE, rc.NAPHTHA_CONFIG, "KI"))
items.append(("MMB", rc.MMB_CALENDAR_FILE, rc.MMB_CONFIG, "MMB"))
for code in ["C", "W", "S", "LC", "SB", "CC", "KC", "CT"]:
    items.append((code, rc.AGRI1110_CALENDAR_FILE, rc.AGRI1110_CONFIG, code))


def new_sheet(code):
    for sn, df in newx.items():
        if sn.split(" ")[0] == code:
            return sn, df
    return None, None


W0, W1 = pd.Timestamp("2026-09-01"), pd.Timestamp("2028-12-31")
print(f"{'code':5} {'old file':38} {'oldN':>4} {'newN':>4} {'common':>6} {'LTDdiff':>7} {'old_last':>10} {'new_in_window_missing_in_old'}")
for label, f, cfg, code in items:
    if code not in cfg:
        print(code, "NOT IN CONFIG"); continue
    sheet = cfg[code]["calendar_sheet"]
    try:
        old = pd.read_excel(f, sheet_name=sheet)
    except Exception as e:
        print(code, "OLD READ FAIL", sheet, e); continue
    sn, new = new_sheet(code)
    if new is None:
        print(code, "NO NEW SHEET"); continue
    if sn.strip() != sheet.strip():
        print(f"   note {code}: sheet name new={sn!r} old={sheet!r}")
    old = old.rename(columns=str.strip)
    o = old.dropna(subset=["Contract"]).set_index("Contract")["LAST_TRADEABLE_DT"].map(pd.Timestamp)
    n = new.dropna(subset=["Contract"]).set_index("Contract")["LAST_TRADEABLE_DT"].map(pd.Timestamp)
    common = o.index.intersection(n.index)
    diff = [(c, o[c].date(), n[c].date()) for c in common if o[c] != n[c]]
    miss = [c for c in n.index if c not in o.index and W0 <= n[c] <= W1]
    extra_old = [c for c in o.index if c not in n.index and W0 <= o[c] <= W1]
    print(f"{code:5} {os.path.relpath(f, rc.DATA_DIR)[:38]:38} {len(o):4} {len(n):4} {len(common):6} {len(diff):7} {str(o.max().date()):>10} {miss[:8]}{'...' if len(miss)>8 else ''} ({len(miss)})")
    if diff:
        print("      LTD differs:", diff[:10])
    if extra_old:
        print("      in OLD window but NOT in new:", extra_old[:10])
    # columns of new vs what loader needs
    need = {"Contract", "LAST_TRADEABLE_DT"}
    if not need <= set(new.columns):
        print("      NEW MISSING COLUMNS", need - set(new.columns))
