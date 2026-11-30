"""Check of Kartavya's Section 6 (= our Section 7) penalty variants and Naphtha results on our pipeline (2026-11-29).
Run from the repo root: python -I Analysis/_report_build/check/check_s7_k.py"""
import sys, json, io, contextlib
sys.path[:0] = ["Analysis/_report_build"]
src = open("Analysis/_report_build/rb_penalty.py", encoding="utf-8").read()
src = src[:src.index("# ---- validation")]          # functions only
g = {"__name__": "rbp"}
exec(compile(src, "rb_penalty", "exec"), g)
R, lp, port, met = g["R"], g["lp"], g["port"], g["met"]
print([k for k in lp.daily_notional_volume() if "aphtha" in str(k)] or "no naphtha volume key")
R.REPORT["ngl5"] = ("NGL with Naphtha", R.REPORT["ngl"][1] + [("naphtha", "Naphtha")])
G = {"Energy": ["petroleum", "pen", "ngl"], "Pet+GE": ["petroleum", "pen"]}
out = {}
for name, p0, y in (("headline", 0.10, 1.0), ("T5", 0.05, 1.0), ("T20", 0.20, 1.0), ("none", 0.0, 1.0), ("Y0.5", 0.10, 0.5)):
    lp.Y = y
    for gname, grp in G.items():
        out[f"{name}|{gname}"] = [round(met(port(grp, 5, "sqrt", c, p0=p0))[0], 2) for c in (100, 250, 500, 1000)]
        print(name, gname, out[f"{name}|{gname}"], flush=True)
lp.Y = 1.0
for gname, grp in (("NGL", ["ngl"]), ("NGL+Naphtha", ["ngl5"]), ("Energy", ["petroleum", "pen", "ngl"]), ("Energy+Naphtha", ["petroleum", "pen", "ngl5"])):
    row = [round(met(port(grp, 0, "none", 1.0))[0], 2), round(met(port(grp, 5, "none", 1.0))[0], 2)]
    row += [round(met(port(grp, 5, "sqrt", c))[0], 2) for c in (100, 250, 500, 1000)]
    out[f"naphtha|{gname}"] = row
    print(gname, row, flush=True)
json.dump(out, open("Analysis/_report_build/check/check_s7_k.json", "w"), indent=1)
