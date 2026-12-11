"""Appendix tables and figures (2026-11-29), all regenerated from our zero-cost 0930 data (res_tc0.pkl, metrics_tc0.csv, products_pos.pkl, curve files,
Liquidity_Cal2025_results.csv) - nothing is copied from Kartavya's tables. -> ap_tables.json + figures in Analysis/_report_build/appendix/.
Run from the repo root: python -I Analysis/_report_build/appendix/ap_tables.py"""
import os, sys, json, pickle, importlib
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
sys.path[:0] = ["Analysis/_report_build", "Analysis/_report_build/draft", "research", "research/configs", "scripts", "scripts/final_dashboard"]
import numpy as np, pandas as pd
import rb_core as R
from chart_style import plt, CLASS
from engine import combine_returns
from cross_asset_engine import combine_cross_asset

A = "Analysis/_report_build/appendix"
S = R.REPORT_START
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
met = pd.read_csv("Analysis/_report_build/out/metrics_tc0.csv")
pos, ph = pickle.load(open(R.OUT / "products_pos.pkl", "rb"))
liq = pd.read_csv("Analysis/Liquidity_Cal2025_results.csv").set_index("product")
cshare = {p: v for _, p, v in json.load(open("Analysis/_report_build/draft/contango_share.json"))}
SIG = ["Momentum", "Carry", "CarryMom", "Value", "Skewness"]
SIGL = {"Momentum": "Momentum", "Carry": "Carry", "CarryMom": "Carry-Momentum", "Value": "Value", "Skewness": "Skewness", "EW PORT": "Five-signal portfolio", "Inverse Vol": "Inverse-vol portfolio"}
W = ["Full 2012-", "P1 2012-16", "P2 2017-21", "P3 2022-"]
lab = lambda m: R.LABEL.get(m[1], m[1]).replace("UKGas", "UK Gas").replace("Gas Oil", "Gasoil")   # display only (2026-12-10: Gasoil)
f2 = lambda x: "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.2f}"
f1 = lambda x: "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.1f}"
T = {}           # table id -> dict(title, header, rows, note, widths)


def m_of(s, start=S, end=None):
    s = s.loc[start:end] if end else s.loc[start:]
    return R._metrics(s)


def per(s):
    return [m_of(s, a, e) for _, a, e in R.WINDOWS]


def row_perf(name, s):
    p = per(s)
    return [name] + [f2(x["ir"]) for x in p] + [f1(p[0]["ret"]), f1(p[0]["vol"]), f1(abs(p[0]["mdd"]))]


def years(s):
    s = s.loc[S:].dropna()
    return s.groupby(s.index.year).sum()


def evidence(s):
    y = years(s)
    best = int(y.idxmax())
    rest = s.loc[S:][s.loc[S:].index.year != best]
    top3 = y.sort_values(ascending=False).iloc[:3].sum() / y.sum() if y.sum() > 0 else np.nan
    return dict(pos=f"{int((y > 0).sum())} of {len(y)}", best=str(best), wo=f2(R._metrics(rest)["ir"]), top3="" if np.isnan(top3) else f"{100 * top3:.0f}%")


def mname(m):
    n = R.LABEL.get(m[1], m[1])
    return n


def mir(name, series, window="Full 2012-", level="product"):
    q = met[(met.level == level) & (met.name == name) & (met.series == series) & (met.window == window)]
    return float(q["ir"].iloc[0]) if len(q) else np.nan


PERF_H = ["Portfolio", "IR full", "IR 2012–16", "IR 2017–21", "IR 2022–26", "Return % a year", "Volatility % a year", "Max. drawdown %"]
PERF_W = [2.1, 0.55, 0.62, 0.62, 0.62, 0.65, 0.7, 0.7]

# ======================================================== A. Sections 4 and 5: classical asset classes
CL = [("c_energy", "Energy"), ("c_metals", "Base Metals"), ("c_precious", "Precious Metals"), ("c_agri", "Agriculture")]
rows = []
for k, n in CL:
    rows.append(row_perf(f"{n}, equal weight", res["buckets"][k]["ew"]))
    rows.append(row_perf(f"{n}, inverse volatility", res["buckets"][k]["iv"]))
for bk, n in (("classical: EW signals / EW buckets", "Four-class portfolio, equal weight"), ("classical: IV signals / IV buckets", "Four-class portfolio, inverse volatility")):
    rows.append(row_perf(n, res["books"][bk]))
T["A1"] = dict(title="Classical asset-class portfolios and the four-class portfolio, before costs", header=PERF_H, rows=rows, widths=PERF_W,
               note="Equal weight: the five signals are combined with equal weights; inverse volatility: with weights proportional to the inverse of each signal sleeve's trailing 63-day volatility. The four-class portfolio combines the four asset classes with the same weighting. Maximum drawdown is shown as a positive percentage loss.")

rows = []
for k, n in CL:
    for s_ in SIG:
        rows.append([n, SIGL[s_]] + [f2(mir(n, s_, w, "bucket")) for w in W])
T["A2"] = dict(title="Information ratio by signal and asset class, full sample and sub-periods, before costs", header=["Asset class", "Signal", "Full", "2012–16", "2017–21", "2022–26"],
               rows=rows, widths=[1.4, 1.5, 0.8, 0.8, 0.8, 0.8], note="Each signal is equally weighted across the products of the asset class.")

rows, ev_rows = [], []
for k, n in CL:
    mem = R.REPORT[k][1]
    sums = {m: years(res["products"][m]["ew"]).sum() for m in mem}
    for m in mem:
        nm = mname(m)
        rows.append([n, lab(m)] + [f2(mir(nm, s_)) for s_ in SIG + ["EW PORT", "Inverse Vol"]])
        e = evidence(res["products"][m]["ew"])
        ev_rows.append([lab(m)] + [f2(mir(nm, "EW PORT", w)) for w in W[1:]] + [e["pos"], e["best"], e["wo"], f"{100 * sums[m] / sum(sums.values()):.0f}%" if sum(sums.values()) > 0 else "", f"{cshare.get(lab(m), np.nan):.0f}%"])
T["A3"] = dict(title="Information ratio by product and signal, classical asset classes, 2012–2026, before costs", header=["Asset class", "Product", "Mom.", "Carry", "Carry-Mom.", "Value", "Skew.", "Five-signal", "Inverse vol"],
               rows=rows, widths=[1.2, 1.0, 0.55, 0.55, 0.7, 0.55, 0.55, 0.7, 0.7])
T["A4"] = dict(title="Product five-signal portfolios, classical asset classes: stability and curve shape, before costs", header=["Product", "IR 2012–16", "IR 2017–21", "IR 2022–26", "Years positive", "Best year", "IR without best year", "Share of class return", "Days in contango"],
               rows=ev_rows, widths=[1.0, 0.6, 0.6, 0.6, 0.7, 0.55, 0.7, 0.75, 0.7],
               note="Years positive counts calendar years 2012–2025 and 2026 to 30 September with a positive log return. IR without best year removes the calendar year with the largest log return. Share of class return: the product's summed log return as a share of the sum over the products of its asset class (negative when the product lost). Days in contango: share of days on which the nearest contract traded below the contract about a year out (Figure 5.1).")
al, _ = R.align_intersection([res["buckets"][k]["ew"] for k, _ in CL])
C = pd.concat(al, axis=1, keys=[n for _, n in CL]).loc[S:].dropna().corr()
T["A5"] = dict(title="Correlation of the daily returns of the four asset-class portfolios, 2012–2026", header=[""] + [n for _, n in CL],
               rows=[[i] + [f2(C.loc[i, j]) for j in C.columns] for i in C.index], widths=[1.5, 1.2, 1.2, 1.2, 1.2])

# Figure A.1: value of USD 100 by product, four panels
def eq_panels(groups, fname, ncol=2):
    """one panel per asset class / bucket: every product's five-signal portfolio (thin) plus the class portfolio with equal weights (thick black)
    and with inverse-volatility weights (thick grey, dashed)."""
    nr = int(np.ceil(len(groups) / ncol))
    fig, axs = plt.subplots(nr, ncol, figsize=(6.4, 2.7 * nr), squeeze=False)
    styles = [("#1b4f8a", "-"), ("#d9822b", "--"), ("#2e8b7a", "-."), ("#a0522d", ":"), ("#6a3d9a", (0, (5, 1, 1, 1))), ("#c9a227", (0, (1, 1)))]
    for ax, (title, mem, key) in zip(axs.flat, groups):
        for (c, ls), m in zip(styles, mem):
            s_ = res["products"][m]["ew"].loc[S:].dropna()
            ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color=c, ls=ls, lw=0.9, label=lab(m).replace("Aluminium", "Aluminum"))   # 2026-12-11: US spelling, legend only (lab() is also a lookup key)
        for sk, c, ls, nm in (("ew", "#222222", "-", "Class portfolio, equal weight"), ("iv", "#888888", "--", "Class portfolio, inverse vol")):
            s_ = res["buckets"][key][sk].loc[S:].dropna()
            ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color=c, ls=ls, lw=1.7, label=nm)
        ax.set_yscale("log"); ax.axhline(100, color="#999999", lw=0.6, ls=":")
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}")); ax.yaxis.set_minor_formatter(plt.NullFormatter())
        ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
        ax.set_title(title, fontsize=9); ax.tick_params(labelsize=7)
        ax.legend(frameon=True, facecolor="white", edgecolor="none", framealpha=0.85, fontsize=6, ncol=2, loc="upper left")
    for ax in list(axs.flat)[len(groups):]:
        ax.axis("off")
    fig.tight_layout(); fig.savefig(f"{A}/{fname}", dpi=300); plt.close(fig)


eq_panels([(n, R.REPORT[k][1], k) for k, n in CL], "fig_A1_products_classical.png")

# ======================================================== B. Section 6: energy buckets
EB = [("petroleum", "Petroleum"), ("pen", "Gas and Emissions"), ("ngl", "NGL")]
pair = lambda ks: combine_returns(R.align_intersection([res["buckets"][k]["ew"] for k in ks])[0], "equal_weight")
rows = []
for k, n in EB:
    rows.append(row_perf(f"{n}, equal weight", res["buckets"][k]["ew"]))
    rows.append(row_perf(f"{n}, inverse volatility", res["buckets"][k]["iv"]))
for ks, n in ((["petroleum", "pen"], "Petroleum + Gas and Emissions"), (["petroleum", "ngl"], "Petroleum + NGL"), (["pen", "ngl"], "Gas and Emissions + NGL")):
    rows.append(row_perf(n, pair(ks)))
for bk, n in (("energy3: EW signals / EW buckets", "All three: equal / equal"), ("energy3: EW signals / IV buckets", "All three: equal / inverse vol"),
              ("energy3: IV signals / EW buckets", "All three: inverse vol / equal"), ("energy3: IV signals / IV buckets", "All three: inverse vol / inverse vol")):
    rows.append(row_perf(n, res["books"][bk]))
T["B1"] = dict(title="Energy buckets and their combinations, before costs", header=PERF_H, rows=rows, widths=PERF_W,
               note="For the portfolio of all three buckets, the first term is the weighting of the signals within each bucket and the second the weighting of the buckets. Pairs use equal weights throughout. Maximum drawdown is shown as a positive percentage loss.")
rows = []
for k, n in EB:
    for s_ in SIG:
        rows.append([n, SIGL[s_]] + [f2(mir(n, s_, w, "bucket")) for w in W])
T["B2"] = dict(title="Information ratio by signal and energy bucket, full sample and sub-periods, before costs", header=["Bucket", "Signal", "Full", "2012–16", "2017–21", "2022–26"],
               rows=rows, widths=[1.4, 1.5, 0.8, 0.8, 0.8, 0.8])
rows, ev_rows = [], []
for k, n in EB:
    mem = R.REPORT[k][1]
    sums = {m: years(res["products"][m]["ew"]).sum() for m in mem}
    for m in mem:
        nm = mname(m)
        rows.append([n, lab(m)] + [f2(mir(nm, s_)) for s_ in SIG + ["EW PORT", "Inverse Vol"]])
        e = evidence(res["products"][m]["ew"])
        ev_rows.append([lab(m)] + [f2(mir(nm, "EW PORT", w)) for w in W[1:]] + [e["pos"], e["best"], e["wo"], e["top3"], f"{100 * sums[m] / sum(sums.values()):.0f}%"])
T["B3"] = dict(title="Information ratio by product and signal, energy buckets, 2012–2026, before costs", header=T["A3"]["header"], rows=rows, widths=T["A3"]["widths"])
T["B4"] = dict(title="Product five-signal portfolios, energy buckets: stability over time and contribution, before costs", header=["Product", "IR 2012–16", "IR 2017–21", "IR 2022–26", "Years positive", "Best year", "IR without best year", "Best three years' share", "Share of bucket return"],
               rows=ev_rows, widths=[1.0, 0.6, 0.6, 0.6, 0.7, 0.55, 0.7, 0.75, 0.75],
               note="As Table A.4. Best three years' share: the summed log return of the three best calendar years as a share of the total, shown only when the total is positive.")
eq_panels([(n, R.REPORT[k][1], k) for k, n in EB], "fig_B1_products_energy.png", ncol=1)

# long / short legs, curve state, seasonality, turnover (energy products)
LONGPAIR = {"petroleum": ("F1", "F13"), "NatGas": ("F1", "F13"), "TTF": ("F1", "F13"), "UKGas": ("F1", "F13"), "EUA": ("F1", "F5"), "ngl": ("F2", "F14")}
FRONT = {"petroleum": ("F1", "F3"), "pen": ("F1", "F2"), "ngl": ("F2", "F4")}
legs, state, seas, turn = [], [], [], []
EMEM = [(k, n, m) for k, n in EB for m in R.REPORT[k][1]]
for k, n, m in EMEM:
    cfg = importlib.import_module(m[0])
    lp_ = cfg.load_f1_series_logret(m[1])["log_price"]
    r = lp_.diff().loc[S:]
    cv = cfg.load_curve(m[1])
    a_, b_ = LONGPAIR.get(m[1], LONGPAIR.get(k, ("F1", "F13")))
    z = np.log(cv[a_] / cv[b_]).reindex(r.index) if b_ in cv.columns else pd.Series(np.nan, index=r.index)
    lrow, srow, trow = [lab(m)], [lab(m), f"{100 * (z < 0).sum() / z.notna().sum():.0f}%"], [lab(m)]
    for s_ in SIG:
        x = pos[m][s_].reindex(r.index).fillna(0)
        lrow.append(f"{(x.clip(lower=0) * r).sum():.2f} / {(x.clip(upper=0) * r).sum():.2f}")
        g_ = res["products"][m]["styles"][s_].loc[S:]
        zz = z.reindex(g_.index)
        srow.append(f"{25200 * g_[zz > 0].mean():.1f} / {25200 * g_[zz < 0].mean():.1f}")
        trow.append(f"{x.diff().abs().sum() / (len(x) / 252):.1f}")
    legs.append(lrow); state.append(srow); turn.append(trow)
    fa, fb = FRONT[k]
    sl = (np.log(cv[fa] / cv[fb]) * 100).loc[S:].dropna()
    seas.append([lab(m), f"{fa}/{fb}"] + [f1(v) for v in sl.groupby(sl.index.month).mean().reindex(range(1, 13)).values])
SH = ["Product", "Momentum", "Carry", "Carry-Mom.", "Value", "Skewness"]
T["B5"] = dict(title="Long and short legs: summed log return of each signal on long and on short days, 2012–2026, before costs", header=SH, rows=legs, widths=[1.2, 1.05, 1.05, 1.05, 1.05, 1.05],
               note="Each cell shows the summed daily log return earned while the signal was long, then while it was short (log units; 1.00 is a doubling).")
T["B6"] = dict(title="Return by state of the futures curve: annualised log return on backwardation and on contango days (%), before costs", header=["Product", "Days in contango"] + SH[1:], rows=state,
               widths=[1.1, 0.7, 0.95, 0.95, 0.95, 0.95, 0.95],
               note="Each cell shows the backwardation-day value, then the contango-day value. Curve state from the long tenor pair: F1/F13 (Petroleum, Henry Hub, TTF, UK Gas), F1/F5 (EUA), F2/F14 (NGL).")
T["B7"] = dict(title="Mean slope of the front of the curve by calendar month, ln(near/far) in per cent, 2012–2026", header=["Product", "Spread"] + ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
               rows=seas, widths=[1.05, 0.5] + [0.41] * 12, size=7.5, note="Positive values are backwardation. For the NGL swaps F2 is the first tradable contract.")
T["B8"] = dict(title="Position changes per year by product and signal, 2012–2026", header=SH, rows=turn, widths=[1.2, 1.05, 1.05, 1.05, 1.05, 1.05],
               note="Sum of absolute daily changes in position divided by the number of years; a switch from long to short counts as two units; roll trades are excluded.")
# product correlation
names = [lab(m) for _, _, m in EMEM]
al, _ = R.align_intersection([res["products"][m]["ew"] for _, _, m in EMEM])
C = pd.concat(al, axis=1, keys=names).loc[S:].dropna().corr()
short = {"Heating Oil": "HO", "Gasoil": "GO", "Henry Hub": "HH", "UK Gas": "UKG", "Natural Gasoline": "NG", "Propane": "C3", "Butane": "C4", "Ethane": "C2", "Brent": "Brent", "WTI": "WTI", "RBOB": "RBOB", "TTF": "TTF", "EUA": "EUA"}
T["B9"] = dict(title="Correlation of the daily returns of the product five-signal portfolios, energy, 2012–2026", header=[""] + [short[n] for n in names],
               rows=[[n] + [f2(C.loc[n, j]) for j in names] for n in names], widths=[1.05] + [0.42] * 13, size=7,
               note="HO Heating Oil, GO Gasoil, HH Henry Hub, UKG UK Gas, C2 Ethane, C3 Propane, C4 Butane, NG Natural Gasoline.")
# calendar years
ys = {n: years(res["buckets"][k]["ew"]) for k, n in EB}
ys["All three buckets"] = years(res["books"]["energy3: EW signals / EW buckets"])
T["B10"] = dict(title="Calendar-year log return of the energy bucket portfolios (%), before costs", header=["Year", "Petroleum", "Gas and Emissions", "NGL", "All three buckets"],
                rows=[[str(y) + (" (to 30 Sep)" if y == 2026 else "")] + [f1(100 * ys[c].get(y, np.nan)) for c in ["Petroleum", "Gas and Emissions", "NGL", "All three buckets"]] for y in ys["Petroleum"].index],
                widths=[1.3, 1.2, 1.3, 1.2, 1.3])
# passive long
lpx = {m: importlib.import_module(m[0]).load_f1_series_logret(m[1])["log_price"] for _, _, m in EMEM}
pb = {k: combine_cross_asset([lpx[m].diff().dropna() for m in R.REPORT[k][1]]) for k, _ in EB}
alp, _ = R.align_intersection([pb[k] for k, _ in EB])
pas_all = combine_returns(alp, "equal_weight", vol_window=63)
monthly = lambda x: x.loc[S:].dropna().groupby(x.loc[S:].dropna().index.to_period("M")).sum()
rows = []
for n, st, pa in [(n, res["buckets"][k]["ew"], pb[k]) for k, n in EB] + [("All three buckets", res["books"]["energy3: EW signals / EW buckets"], pas_all)]:
    d = pd.concat([monthly(st), monthly(pa)], axis=1, keys=["s", "p"]).dropna()
    c = d.corr().iloc[0, 1]; b = np.cov(d.s, d.p)[0, 1] / d.p.var(); a = (d.s.mean() - b * d.p.mean()) * 12 * 100
    lo, hi = d.p.quantile(0.1), d.p.quantile(0.9)
    rows.append([n, f2(c), f2(b), f"{100 * c * c:.0f}%", f1(a), f2(R._metrics(pa.loc[S:])["ir"]), f1(100 * d.s[d.p <= lo].mean()), f1(100 * d.s[d.p >= hi].mean()), f1(100 * d.s[(d.p > lo) & (d.p < hi)].mean())])
T["B11"] = dict(title="Energy portfolios against a passive long portfolio of the same contracts, monthly, 2012–2026, before costs",
                header=["Portfolio", "Correlation", "Beta", "Variance explained", "Return not explained, % a year", "IR of passive", "Mean month, passive worst 10% (%)", "Mean month, passive best 10% (%)", "Mean month, other 80% (%)"],
                rows=rows, widths=[1.2, 0.65, 0.5, 0.65, 0.75, 0.6, 0.75, 0.75, 0.75],
                note="The passive portfolio holds every contract of the bucket long with equal weights, built from the same continuous series and combined in the same stages. Beta and the unexplained return come from a regression of the strategy's monthly log return on the passive portfolio's.")
strat = res["books"]["energy3: EW signals / EW buckets"].loc[S:]
EP = [("Oil price collapse", "2014-07-01", "2016-02-29"), ("COVID crash", "2020-01-01", "2020-04-30"), ("Rally of 2021–22", "2021-01-01", "2022-06-30"), ("Decline of 2022–23", "2022-07-01", "2023-06-30")]
T["B12"] = dict(title="Portfolio of all three buckets and the passive long portfolio in four episodes, cumulative return (%), before costs", header=["Episode", "From", "To", "All three buckets", "Passive long"],
                rows=[[e, a, b, f1(100 * (np.exp(strat.loc[a:b].sum()) - 1)), f1(100 * (np.exp(pas_all.loc[a:b].sum()) - 1))] for e, a, b in EP], widths=[1.6, 1.0, 1.0, 1.3, 1.3])
rows = []
for k, n in EB:
    names_ = [mname(m) for m in R.REPORT[k][1]]
    q = met[(met.level == "product") & met.name.isin(names_) & met.series.isin(SIG) & met.window.isin(W[1:])].pivot_table(index=["name", "series"], columns="window", values="ir")
    rows.append([n, str(len(q)), str(int((q > 0).all(axis=1).sum())), f"{100 * (q > 0).all(axis=1).mean():.0f}%", f1(len(q) / 8)])
T["B13"] = dict(title="Product and signal pairs profitable in all three sub-periods, against chance", header=["Bucket", "Pairs", "Positive in all three sub-periods", "Share", "Expected by chance"],
                rows=rows, widths=[1.6, 0.8, 1.6, 0.8, 1.3], note="A signal without a premium is positive in each sub-period with probability one half, so it passes all three in about one case in eight.")

# ======================================================== C. Section 7: liquidity and costs
LP = [("Petroleum", ["WTI", "Brent", "RBOB", "HeatingOil", "SingaporeGasoil"]), ("Gas and Emissions", ["NatGas", "TTF", "UKGas", "EUA"]), ("NGL", ["Ethane", "Propane", "Butane", "NatGasoline"]), ("NGL, excluded", ["Naphtha"])]
LN = {"HeatingOil": "Heating Oil", "SingaporeGasoil": "Gasoil", "NatGas": "Henry Hub", "UKGas": "UK Gas", "NatGasoline": "Natural Gasoline"}
rows = []
for b, ps in LP:
    for p in ps:
        r_ = liq.loc[p]
        rows.append([LN.get(p, p), f"{r_.mult:,.1f}".replace(".0", ""), f"{r_.price_usd_unit:,.3f}", f"{100 * r_.sigma:.2f}%", f"{r_.adv_strip:,.0f}", f"{r_.adv_held:,.0f}", f"{100 * r_.share_days_print:.0f}%",
                     f"{r_.x_strip / r_.sigma:,.1f}", f"{r_.x_held / r_.sigma:,.1f}", f"{r_.L_strip:.3g}"])
T["C1"] = dict(title="Inputs of the liquidity metric, Calendar 2025", header=["Product", "Multiplier (units)", "Price (USD per unit)", "Daily vol. σ₂₅", "ADV, strip (lots)", "ADV, held contract (lots)", "Days with a trade", "V, strip (USD m a day)", "V, held contract (USD m a day)", "L (days)"],
               rows=rows, widths=[1.0, 0.65, 0.65, 0.55, 0.7, 0.7, 0.55, 0.7, 0.7, 0.55], size=7.5,
               note="12-month strip unless stated; NGL volume is CME plus ICE, with price and volatility volume-weighted across the two exchanges. Prices in euros and pence are converted at 2025 average rates. L uses K = USD 1 million of daily risk; a lower L is a more liquid market.")
# capital at which one unit of one signal is 10% of V
rows = []
for b, ps in LP[:3]:
    for p in ps:
        V = liq.loc[p].x_strip / liq.loc[p].sigma * 1e6
        rows.append([LN.get(p, p), b, f"{V / 1e6:,.0f}", f"{0.10 * V * 5 * 3 * len(ps) / 1e6:,.0f}", f"{0.10 * V * 5 * len(ps) / 1e6:,.0f}"])
V = liq.loc["Naphtha"].x_strip / liq.loc["Naphtha"].sigma * 1e6
rows.append(["Naphtha (excluded)", "NGL", f"{V / 1e6:,.1f}", f"{0.10 * V * 5 * 15 / 1e6:,.0f}", f"{0.10 * V * 5 * 5 / 1e6:,.0f}"])
T["C2"] = dict(title="Capital at which one unit of one signal reaches the 10% threshold", header=["Product", "Bucket", "V (USD m a day)", "Portfolio of all three buckets (USD m)", "Bucket on its own (USD m)"],
               rows=rows, widths=[1.3, 1.3, 1.0, 1.5, 1.4],
               note="One unit of one signal is C × w / 5, with w the product's share of capital. Naphtha is shown inside a five-product NGL bucket. A net trade can be several units, so the penalty can start at lower capital.")
json.dump(T, open(f"{A}/ap_tables.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)

# ======================================================== D. US Power (standalone, zero cost, from 2017)
PW = [m for m in R.GROSS if m[0] == "power"]
TC0 = R.TC(0)
bk = TC0.bucket(PW)
PWIN = [("2017–2026", "2017-01-01", None), ("2017–21", "2017-01-01", "2021-12-31"), ("2022–26", "2022-01-01", None)]
rows = []
for nm, s_ in [(SIGL[x], bk["styles"][x]) for x in SIG] + [("Five-signal portfolio", bk["ew"]), ("Inverse-vol portfolio", bk["iv"])]:
    p = [R._metrics(s_.loc[a:e] if e else s_.loc[a:]) for _, a, e in PWIN]
    rows.append([nm] + [f2(x["ir"]) for x in p] + [f1(p[0]["ret"]), f1(p[0]["vol"]), f1(abs(p[0]["mdd"]))])
T["D1"] = dict(title="US Power (standalone): signals and portfolios, before costs", header=["Signal or portfolio", "IR 2017–2026", "IR 2017–21", "IR 2022–26", "Return % a year", "Volatility % a year", "Max. drawdown %"],
               rows=rows, widths=[1.8, 0.75, 0.75, 0.75, 0.8, 0.8, 0.8],
               note="ICE monthly power futures on PJM Western Hub (peak and off-peak), ERCOT North 345KV (peak and off-peak) and MISO Indiana Hub (peak). The data start in 2015 and Value needs two years of history, so results start in 2017. Not part of any portfolio in the report.")
rows = []
for m in PW:
    ew, iv = TC0.product_ports(m)
    rows.append([m[1].replace("_", " ").replace("OffPeak", "Off-peak")] + [f2(R._metrics(TC0.nets[m][x].loc["2017":])["ir"]) for x in SIG] + [f2(R._metrics(ew.loc["2017":])["ir"])])
T["D2"] = dict(title="US Power: information ratio by product and signal, 2017–2026, before costs", header=["Product", "Mom.", "Carry", "Carry-Mom.", "Value", "Skew.", "Five-signal"],
               rows=rows, widths=[1.4, 0.75, 0.75, 0.85, 0.75, 0.75, 0.85])
json.dump(T, open(f"{A}/ap_tables.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print("tables:", list(T))
