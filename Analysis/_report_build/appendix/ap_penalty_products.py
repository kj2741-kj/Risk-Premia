"""Appendix (2026-11-29): annual penalty cost by product (per cent of the portfolio's capital) in the portfolio of all three energy buckets,
and, as a check, in the NGL-only portfolio (must reproduce Table 7.5 of Section 7: Ethane 5.9 / 11.3 / 14.9 ...).
Cost of product m = 252 x mean over days of sum over its five sleeves of (sleeve return without penalty - with penalty), times the sleeve's weight
in the portfolio, 1 / (5 x products in its bucket x buckets). Same construction as rb_penalty.port (netted_nets_dyn, 5 bps flat in both runs).
-> ap_penalty_products.json. Run from the repo root: python -I Analysis/_report_build/appendix/ap_penalty_products.py"""
import sys, json
sys.path[:0] = ["Analysis/_report_build"]
src = open("Analysis/_report_build/rb_penalty.py", encoding="utf-8").read()
src = src[:src.index("# ---- validation")]
g = {"__name__": "rbp"}
exec(compile(src, "rb_penalty", "exec"), g)
R, lp, T, pd = g["R"], g["lp"], g["T"], g["pd"]
STY = g["STYLES"]


def product_costs(group, cap, p0=0.10):
    lp.TC_BPS = 5; lp.P0 = p0; lp.Y = 1.0
    t = T(5); out = {}
    for k in group:
        mem = R.REPORT[k][1]; wb = 1.0 / len(group)
        unit = lambda key, idx, styles, wb=wb, n=len(mem): pd.DataFrame(cap * wb / n / len(styles), index=idx, columns=styles)
        sub = lambda d: {m: d[m] for m in mem}
        a = lp.netted_nets_dyn(sub(t.nets), sub(g["trades"]), sub(g["sigs"]), sub(R.pos), sub(R.ph), unit, g["VOL"], "none")
        b = lp.netted_nets_dyn(sub(t.nets), sub(g["trades"]), sub(g["sigs"]), sub(R.pos), sub(R.ph), unit, g["VOL"], "sqrt")
        for m in mem:
            d = sum((a[m][s] - b[m][s]).loc[R.REPORT_START:].fillna(0) for s in STY if not a[m][s].empty)
            out[R.LABEL.get(m[1], m[1])] = round(float(d.mean() * 252 * 100 / (len(STY) * len(mem) * len(group))), 2)
    return out


res = {}
for name, grp in (("All three buckets", ["petroleum", "pen", "ngl"]), ("NGL", ["ngl"])):
    res[name] = {c: product_costs(grp, c) for c in (100, 250, 500, 1000)}
    print(name, res[name], flush=True)
json.dump(res, open("Analysis/_report_build/appendix/ap_penalty_products.json", "w"), indent=1)
