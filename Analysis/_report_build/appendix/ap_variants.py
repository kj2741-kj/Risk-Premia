"""Appendix (2026-11-29): information ratio of every energy portfolio under every variant of the penalty (flat 5 bps + sqrt penalty).
Variants: headline (threshold 10%, Y = 1, strip volume), threshold 5%, 20%, none, Y = 0.5, held-contract volume. -> ap_variants.json
Run from the repo root: python -I Analysis/_report_build/appendix/ap_variants.py"""
import sys, json, csv
sys.path[:0] = ["Analysis/_report_build"]
src = open("Analysis/_report_build/rb_penalty.py", encoding="utf-8").read()
src = src[:src.index("# ---- validation")]
g = {"__name__": "rbp"}
exec(compile(src, "rb_penalty", "exec"), g)
R, lp, port, met = g["R"], g["lp"], g["port"], g["met"]
R.REPORT["ngl5"] = ("NGL with Naphtha", R.REPORT["ngl"][1] + [("naphtha", "Naphtha")])
PORTS = {"Petroleum": ["petroleum"], "Gas and Emissions": ["pen"], "NGL": ["ngl"], "Petroleum + Gas and Emissions": ["petroleum", "pen"],
         "Petroleum + NGL": ["petroleum", "ngl"], "Gas and Emissions + NGL": ["pen", "ngl"], "All three buckets": ["petroleum", "pen", "ngl"],
         "NGL with Naphtha": ["ngl5"], "All three buckets with Naphtha": ["petroleum", "pen", "ngl5"]}
strip = dict(g["VOL"])
held = {r["product"]: float(r["x_held"]) * 1e6 / float(r["sigma"]) for r in csv.DictReader(open("Analysis/Liquidity_Cal2025_results.csv", encoding="utf8"))}
VARS = [("Headline", 0.10, 1.0, strip), ("Threshold 5%", 0.05, 1.0, strip), ("Threshold 20%", 0.20, 1.0, strip), ("No threshold", 0.0, 1.0, strip),
        ("Y = 0.5", 0.10, 0.5, strip), ("Held-contract volume", 0.10, 1.0, held)]
out = {}
for vname, p0, y, vol in VARS:
    lp.Y = y; g["VOL"].clear(); g["VOL"].update(vol)
    for pname, grp in PORTS.items():
        out[f"{vname}|{pname}"] = [[round(x, 4) for x in met(port(grp, 5, "sqrt", c, p0=p0))] for c in (100, 250, 500, 1000)]
        print(vname, pname, [r[0] for r in out[f"{vname}|{pname}"]], flush=True)
lp.Y = 1.0; g["VOL"].clear(); g["VOL"].update(strip)
for pname, grp in PORTS.items():
    out[f"flat|{pname}"] = [[round(x, 4) for x in met(port(grp, tc, "none", 1.0))] for tc in (0, 5, 10, 20)]
    print("flat", pname, [r[0] for r in out[f"flat|{pname}"]], flush=True)
json.dump(out, open("Analysis/_report_build/appendix/ap_variants.json", "w"), indent=0)
print("done")
