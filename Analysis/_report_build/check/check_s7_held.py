"""Held-contract volume variant (participation against the volume of the contract held, not the 12-month strip) and Naphtha's own IR."""
import sys, json, csv
sys.path[:0] = ["Analysis/_report_build"]
src = open("Analysis/_report_build/rb_penalty.py", encoding="utf-8").read()
src = src[:src.index("# ---- validation")]
g = {"__name__": "rbp"}
exec(compile(src, "rb_penalty", "exec"), g)
R, port, met = g["R"], g["port"], g["met"]
held = {r["product"]: float(r["x_held"]) * 1e6 / float(r["sigma"]) for r in csv.DictReader(open("Analysis/Liquidity_Cal2025_results.csv", encoding="utf8"))}
g["VOL"].clear(); g["VOL"].update(held)
out = {}
for gname, grp in (("Energy", ["petroleum", "pen", "ngl"]), ("Pet+GE", ["petroleum", "pen"])):
    out[gname] = [round(met(port(grp, 5, "sqrt", c))[0], 2) for c in (100, 250, 500, 1000)]
    print("held", gname, out[gname], flush=True)
ew, _ = R.TC(0).product_ports(("naphtha", "Naphtha"))
out["naphtha_ir0"] = round(met(ew)[0], 2); print("naphtha IR0", out["naphtha_ir0"])
json.dump(out, open("Analysis/_report_build/check/check_s7_held.json", "w"), indent=1)
