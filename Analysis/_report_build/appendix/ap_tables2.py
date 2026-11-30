"""Appendix additions (2026-11-29, user: add the missing tables, keep negatives, add every product's IR / return / volatility by signal and by period,
equity lines by asset class). Adds to ap_tables.json:
  A6 contribution of the asset classes to the four-class portfolio, B14 contribution of the buckets to the three-bucket portfolio,
  A7-A10 and B15-B17 product x signal detail (IR full and by sub-period, return, volatility, drawdown), A11 / B18 share of days in contango by sub-period;
figures fig_A2_signals_classical.png, fig_B2_signals_energy.png (signal equity lines per asset class / bucket).
Run from the repo root after ap_tables.py: python -I Analysis/_report_build/appendix/ap_tables2.py"""
import os, sys, json, pickle, importlib
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["Analysis/_report_build", "Analysis/_report_build/draft", "research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np, pandas as pd
import rb_core as R
from chart_style import plt
from engine import combine_returns

A = "Analysis/_report_build/appendix"
S = R.REPORT_START
T = json.load(open(f"{A}/ap_tables.json", encoding="utf-8"))
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
SIG = ["Momentum", "Carry", "CarryMom", "Value", "Skewness"]
SIGL = {"Momentum": "Momentum", "Carry": "Carry", "CarryMom": "Carry-Momentum", "Value": "Value", "Skewness": "Skewness", "EW PORT": "Five-signal portfolio", "Inverse Vol": "Inverse-vol portfolio"}
W = ["Full 2012-", "P1 2012-16", "P2 2017-21", "P3 2022-"]
f2 = lambda x: "" if x is None or np.isnan(x) else f"{x:.2f}"
f1 = lambda x: "" if x is None or np.isnan(x) else f"{x:.1f}"
lab = lambda m: R.LABEL.get(m[1], m[1]).replace("UKGas", "UK Gas")
CL = [("c_energy", "Energy"), ("c_metals", "Base Metals"), ("c_precious", "Precious Metals"), ("c_agri", "Agriculture")]
EB = [("petroleum", "Petroleum"), ("pen", "Gas and Emissions"), ("ngl", "NGL")]


def mrow(name, series, w):
    q = met[(met.level == "product") & (met.name == name) & (met.series == series) & (met.window == w)]
    return q.iloc[0] if len(q) else None


# ---- contributions (equal-weight combination: each member's summed daily return / n, as a share of the portfolio's summed return) ----
def contrib(keys, names, book):
    al, _ = R.align_intersection([res["buckets"][k]["ew"] for k in keys])
    al = [a.loc[S:] for a in al]
    port = combine_returns(al, "equal_weight").loc[S:]
    tot = port.sum()
    chk = combine_returns(al, "equal_weight").loc[S:].sum()
    rows = [[n, f1(100 * a.sum()), f"{100 * a.sum() / len(al) / tot:.0f}%"] for n, a in zip(names, al)]
    rows.append(["Portfolio", f1(100 * tot), "100%"])
    return rows


T["A6"] = dict(title="Contribution of each asset class to the four-class portfolio, 2012–2026, before costs", header=["Asset class", "Summed log return of the class (%)", "Share of the portfolio's return"],
               rows=contrib([k for k, _ in CL], [n for _, n in CL], "classical"), widths=[2.0, 2.2, 2.0],
               note="The four asset classes are combined with equal weights on common dates, so each contributes a quarter of its own summed log return. Shares above 100% and below zero mean that the other classes together lost money.")
T["B14"] = dict(title="Contribution of each bucket to the portfolio of all three buckets, 2012–2026, before costs", header=["Bucket", "Summed log return of the bucket (%)", "Share of the portfolio's return"],
                rows=contrib([k for k, _ in EB], [n for _, n in EB], "energy3"), widths=[2.0, 2.2, 2.0], note="As Table A.6, with three buckets each weighted one third.")

# ---- product x signal detail ----
H = ["Product", "Signal", "IR full", "IR 2012–16", "IR 2017–21", "IR 2022–26", "Return % a year", "Volatility % a year", "Max. drawdown %"]
WD = [1.05, 1.35, 0.5, 0.6, 0.6, 0.6, 0.62, 0.68, 0.68]
ids = iter(["A7", "A8", "A9", "A10", "B15", "B16", "B17"])
for k, n in CL + EB:
    rows = []
    for m in R.REPORT[k][1]:
        nm = R.LABEL.get(m[1], m[1])
        for s_ in SIG + ["EW PORT", "Inverse Vol"]:
            r = [mrow(nm, s_, w) for w in W]
            if r[0] is None:
                continue
            rows.append([lab(m), SIGL[s_]] + [f2(x["ir"]) if x is not None else "" for x in r] + [f1(r[0]["ret"]), f1(r[0]["vol"]), f1(abs(r[0]["mdd"]))])
    T[next(ids)] = dict(title=f"{n}: every product by signal, full sample and sub-periods, before costs", header=H, rows=rows, widths=WD, size=7.5,
                        note="Return is the annualised compound return and volatility the annualised volatility of simple returns, both over the full sample; maximum drawdown is shown as a positive percentage loss.")

# ---- share of days in contango by sub-period ----
LONG = {"precious": {"Gold": "F7", "Silver": "F6", "Platinum": "F5", "Palladium": "F5"},
        "agri": {"Corn": "F6", "Wheat": "F6", "Soybean": "F7", "LiveCattle": "F7"}, "softs": {"Sugar": "F6", "Coffee": "F6"}}


def far_pair(a, p):
    if a in ("metals", "energy"):
        return "F1", "F13"
    if a == "emissions":
        return ("F1", "F5") if p == "EUA" else ("F1", "F13")
    if a in ("ngl", "mmb"):
        return "F2", "F14"
    return "F1", LONG[a][p]


def cshare_rows(keys):
    rows = []
    for k, n in keys:
        for m in R.REPORT[k][1]:
            c = importlib.import_module(m[0]).load_curve(m[1])
            a_, b_ = far_pair(*m)
            s = ((c[a_] - c[b_]) / c[a_]).loc[S:].dropna()
            vals = [s.loc[a:e] if e else s.loc[a:] for _, a, e in R.WINDOWS]
            rows.append([n, lab(m), f"{a_}/{b_}"] + [f"{100 * (v < 0).mean():.0f}%" for v in vals])
    return rows


CH = ["Group", "Product", "Pair", "Full", "2012–16", "2017–21", "2022–26"]
T["A11"] = dict(title="Share of days in contango by sub-period, classical asset classes", header=CH, rows=cshare_rows(CL), widths=[1.3, 1.1, 0.7, 0.75, 0.75, 0.75, 0.75],
                note="Contango: the near contract below the contract about a year out (Figure 5.1).")
T["B18"] = dict(title="Share of days in contango by sub-period, energy buckets", header=CH, rows=cshare_rows(EB), widths=T["A11"]["widths"],
                note="As Table A.11; NGL uses F2, the first tradable swap, and F14; EUA, a quarterly contract, uses F5.")

# ---- signal equity lines by asset class / bucket ----
def sig_panels(groups, fname, ncol):
    nr = int(np.ceil(len(groups) / ncol))
    fig, axs = plt.subplots(nr, ncol, figsize=(6.4, 2.5 * nr), squeeze=False)
    sty = [("#1b4f8a", "-"), ("#d9822b", "--"), ("#2e8b7a", "-."), ("#a0522d", ":"), ("#6a3d9a", (0, (5, 1, 1, 1)))]
    for ax, (k, n) in zip(axs.flat, groups):
        for (c, ls), s_ in zip(sty, SIG):
            x = res["buckets"][k]["styles"][s_].loc[S:].dropna()
            ax.plot(x.index, 100 * np.exp(x.cumsum()), color=c, ls=ls, lw=1.0, label=SIGL[s_])
        for sk, c, ls, nm in (("ew", "#222222", "-", "Portfolio, equal weight"), ("iv", "#888888", "--", "Portfolio, inverse vol")):
            x = res["buckets"][k][sk].loc[S:].dropna()
            ax.plot(x.index, 100 * np.exp(x.cumsum()), color=c, ls=ls, lw=1.6, label=nm)
        ax.set_yscale("log"); ax.axhline(100, color="#999999", lw=0.6, ls=":")
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}")); ax.yaxis.set_minor_formatter(plt.NullFormatter())
        ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
        ax.set_title(n, fontsize=9); ax.tick_params(labelsize=7)
    h, l = axs.flat[0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, ncol=4, fontsize=6.8, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    for ax in list(axs.flat)[len(groups):]:
        ax.axis("off")
    fig.tight_layout(); fig.savefig(f"{A}/{fname}", dpi=300, bbox_inches="tight"); plt.close(fig)


sig_panels(CL, "fig_A2_signals_classical.png", 2)
sig_panels(EB, "fig_B2_signals_energy.png", 1)
json.dump(T, open(f"{A}/ap_tables.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
for k in ("A6", "B14"):
    print(k, T[k]["rows"])
print("A7 rows", len(T["A7"]["rows"]), "B18", T["B18"]["rows"][9:13])
