"""Build data/Prices_1218 = Prices_0930 + rows after 2026-09-30 from the 18-Dec Bloomberg drop.
Checks per sheet: header (Date, F1..) equal, the 2026-09-30 overlap row equal, dates ascending.
usage (repo root): python -I merge_1218.py <new_drop_dir>"""
import sys, shutil, datetime as dt, json
from pathlib import Path
import openpyxl
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path.cwd()
OLD = ROOT / "data" / "Prices_0930"
NEW = Path(sys.argv[1])
DST = ROOT / "data" / "Prices_1218"
CUT = pd.Timestamp("2026-09-30")
assert not DST.exists(), f"{DST} exists already"

PRICE_FILES = ["Energy_Futures_Updated.xlsx", "Metals_Futures_Curve_Updated.xlsx", "Metals_Cash_3M_Updated.xlsx",
               "Precious_Metals_Futures_Updated.xlsx", "NGL_Futures_Updated_labels_corrected.xlsx", "Emissions_Futures_Updated.xlsx",
               "Naphtha_Futures_Updated.xlsx", "NGL_MMB_Futures.xlsx", "Agri_Softs_Futures_1110.xlsx", "Agriculture_Futures_Updated.xlsx"]


def rows(ws):
    return list(ws.iter_rows(values_only=True))


def header_idx(rs):
    for i, r in enumerate(rs[:5]):
        if r and str(r[0]).strip() == "Date":
            return i
    raise ValueError("no Date header")


def is_date(x):
    return isinstance(x, (dt.datetime, dt.date))


DST.mkdir(parents=True)
for f in OLD.iterdir():
    shutil.copy2(f, DST / f.name)

report = {}
for fname in PRICE_FILES:
    nf = NEW / fname
    if not nf.exists():
        report[fname] = "NOT IN NEW DROP (left as 0930)"
        continue
    wb = openpyxl.load_workbook(DST / fname)
    nwb = openpyxl.load_workbook(nf, read_only=True)
    rep = {}
    for ns in nwb.worksheets:
        nr = rows(ns)
        if ns.title not in wb.sheetnames:
            rep[ns.title] = "sheet not in 0930 file: skipped"
            continue
        ws = wb[ns.title]
        orows = rows(ws)
        oh, nh = header_idx(orows), header_idx(nr)
        ohead = [c for c in orows[oh] if c is not None]
        nhead = [c for c in nr[nh] if c is not None]
        msgs = []
        if ohead != nhead:
            msgs.append(f"HEADER DIFF old {len(ohead)} cols / new {len(nhead)} cols; new-only {[c for c in nhead if c not in ohead]}, old-only {[c for c in ohead if c not in nhead]}")
        colmap = {c: ohead.index(c) for c in nhead if c in ohead}
        odata = [r for r in orows[oh + 1:] if r and is_date(r[0])]
        ndata = [r for r in nr[nh + 1:] if r and is_date(r[0])]
        last_old = pd.Timestamp(odata[-1][0])
        # overlap check on every common date
        olddict = {pd.Timestamp(r[0]): r for r in odata if pd.Timestamp(r[0]) >= CUT - pd.Timedelta(days=7)}
        ov_bad, ov_n = [], 0
        for r in ndata:
            d = pd.Timestamp(r[0])
            if d in olddict:
                ov_n += 1
                o = olddict[d]
                for j, c in enumerate(nhead):
                    if c == "Date" or c not in colmap:
                        continue
                    a, b = o[colmap[c]] if colmap[c] < len(o) else None, r[j] if j < len(r) else None
                    if (a is None) != (b is None) or (a is not None and abs(float(a) - float(b)) > 1e-9 * max(1, abs(float(a)))):
                        ov_bad.append((str(d.date()), c, a, b))
        add = [r for r in ndata if pd.Timestamp(r[0]) > last_old]
        dates = [pd.Timestamp(r[0]) for r in add]
        assert dates == sorted(dates) and len(set(dates)) == len(dates), f"{ns.title}: new dates not ascending/unique"
        for r in add:
            out = [None] * len(ohead)
            for j, c in enumerate(nhead):
                if c in colmap and j < len(r):
                    out[colmap[c]] = r[j]
            ws.append(out)
        rep[ns.title] = dict(old_last=str(last_old.date()), overlap_rows=ov_n, overlap_mismatch=len(ov_bad), mismatch_sample=ov_bad[:5],
                             appended=len(add), first=str(dates[0].date()) if dates else None, last=str(dates[-1].date()) if dates else None, notes=msgs)
    nwb.close()
    for s in wb.sheetnames:
        if s not in rep and s != "README":
            rep[s] = "NOT IN NEW DROP (left as 0930)"
    wb.save(DST / fname)
    report[fname] = rep

json.dump(report, open(DST / "_merge_report_1218.json", "w", encoding="utf-8"), indent=1, default=str)
for f, r in report.items():
    print("##", f)
    if isinstance(r, str):
        print("  ", r); continue
    for s, v in r.items():
        print("   ", s[:34].ljust(34), v if isinstance(v, str) else {k: v[k] for k in ("old_last", "overlap_rows", "overlap_mismatch", "appended", "first", "last")}, *(v.get("notes", []) if isinstance(v, dict) else []), *(["MISMATCH " + str(v["mismatch_sample"])] if isinstance(v, dict) and v["overlap_mismatch"] else []))
