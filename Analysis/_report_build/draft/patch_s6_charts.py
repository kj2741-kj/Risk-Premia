"""One-off patch (2026-11-29): Section 6 charts chosen by the user = our 6.1 and 6.2, a Gas and Emissions seasonality chart,
Kartavya's value-of-USD-100 chart and 3x3 bucket correlation (rebuilt from our data in chart_style)."""
p = "Analysis/_report_build/draft/build_docx_6v3.py"
s = open(p, encoding="utf-8").read()

charts = r'''
# ---------------- Figure 6.3: Gas and Emissions seasonality, mean ln(F1/F2) by calendar month (gas contracts are monthly, so F1-F2 is one month) ----------------
import os, pickle, importlib
sys.path[:0] = ["Analysis/_report_build"]
os.environ.setdefault("RP_PRICES_DIR", "Prices_0930")
import rb_core as R
GASL = [("energy", "NatGas", "Henry Hub", "#2e8b7a", "-", "o"), ("emissions", "TTF", "TTF", "#1b4f8a", "--", "s"), ("emissions", "UKGas", "UK Gas", "#a0522d", "-.", "^")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
fig, ax = plt.subplots(figsize=(6.2, 3.1))
for a, prod, lab, col, ls, mk in GASL:
    cv = importlib.import_module(a).load_curve(prod)
    sl = (np.log(cv["F1"] / cv["F2"]) * 100).loc["2012-01-01":].dropna()
    m = sl.groupby(sl.index.month).mean()
    ax.plot(range(12), m.values, color=col, ls=ls, marker=mk, ms=3.5, lw=1.4, label=lab)
style_axes(ax)
ax.set_xticks(range(12)); ax.set_xticklabels(MON); ax.set_ylabel("Mean F1/F2 slope (%)")
ax.legend(frameon=False, ncol=3, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_3_gas_seasonality.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.4: value of USD 100 in each bucket and in the portfolio of all three (log scale) ----------------
res = pickle.load(open("Analysis/_report_build/out/res_tc0.pkl", "rb"))
fig, ax = plt.subplots(figsize=(6.2, 3.3))
for k, lab in (("petroleum", "Petroleum"), ("pen", "Gas and Emissions"), ("ngl", "NGL")):
    s_ = res["buckets"][k]["ew"].loc[R.REPORT_START:].dropna()
    ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color=CLASS[lab]["color"], ls=CLASS[lab]["ls"], lw=1.2, label=lab)
s_ = res["books"]["energy3: EW signals / EW buckets"].loc[R.REPORT_START:].dropna()
ax.plot(s_.index, 100 * np.exp(s_.cumsum()), color="#222222", lw=1.9, label="All three buckets")
ax.set_yscale("log"); ax.set_yticks([100, 200, 400, 800]); ax.set_yticklabels(["100", "200", "400", "800"]); ax.minorticks_off()
ax.axhline(100, color="#999999", lw=0.6, ls=":")
ax.yaxis.grid(True, color="#e8e8e8", lw=0.6); ax.set_axisbelow(True)
ax.set_ylabel("Value of USD 100 invested (log scale)")
ax.legend(frameon=False, ncol=4, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(f"{D}/fig_6_4_value100.png", dpi=300); plt.close(fig)

# ---------------- Figure 6.5: correlation of the three bucket portfolios ----------------
names = ["Petroleum", "Gas and Emissions", "NGL"]
al, _ = R.align_intersection([res["buckets"][k]["ew"] for k in ("petroleum", "pen", "ngl")])
C = pd.concat(al, axis=1, keys=names).loc[R.REPORT_START:].dropna().corr()
fig, ax = plt.subplots(figsize=(3.9, 3.2))
ax.imshow(C.values, cmap="Blues", vmin=0, vmax=1)
for i in range(3):
    for j in range(3):
        v = C.values[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9, color="white" if v > 0.6 else "#222222")
lab3 = ["Petroleum", "Gas and\nEmissions", "NGL"]
ax.set_xticks(range(3)); ax.set_yticks(range(3)); ax.set_xticklabels(lab3, fontsize=8.5); ax.set_yticklabels(lab3, fontsize=8.5)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(length=0)
fig.tight_layout(); fig.savefig(f"{D}/fig_6_5_corr_buckets.png", dpi=300); plt.close(fig)
C.round(3).to_csv(f"{D}/corr_buckets_6_5.csv")

'''
anchor = "# ---------------- document ----------------"
assert anchor in s and "fig_6_3_gas_seasonality" not in s
s = s.replace(anchor, charts + anchor, 1)

# ---- Gas and Emissions paragraph with the seasonality figure ----
a = s.index('P(f"*Gas and Emissions earns its premium')
b = s.index('BUL("TTF is the strongest product')
new_ge = (
    'P(f"*Gas and Emissions earns its premium from European gas, and mostly in a single period.* Its IR of {HD[\'energy\'][\'Gas and Emissions\']:.2f} is the lowest of the three buckets, '
    'and the years of the European gas crisis, 2021 and 2022, account for 55% of its cumulative return; excluding the best year, 2021, cuts the IR by about a third, to 0.44. '
    'The gas curves follow the storage cycle (Figure 6.3). They are backwardated in winter, when gas is withdrawn from storage, and reach their deepest contango in September and October, '
    'at the end of the injection season, most of all in UK Gas. EUA, which has no physical storage cycle, sits in a small and almost constant contango throughout the year. '
    'Seasonality alone does not produce a premium, however: Henry Hub has one of the strongest seasonal cycles and earns nothing. '
    'Carry is the strongest signal of the bucket, Skewness again adds to the portfolio, and Value loses and, unlike in Petroleum and NGL, lowers the performance of the portfolio.", "j")\n')
s = s[:a] + new_ge + s[b:]
old = 'BUL("Henry Hub and EUA earn no premium, and the EUA curve was in contango on every day of the sample.")'
assert old in s
s = s.replace(old, 'BUL("Henry Hub and EUA earn no premium.")\n'
                   'FIG(f"{D}/fig_6_3_gas_seasonality.png", 5.8)\n'
                   'CAP("Figure 6.3", "Gas and Emissions: mean slope of the front spread, ln(F1/F2), by calendar month, 2012\\u20132026 (positive values are backwardation)")')

# ---- correlations at the bucket level, Figure 6.5 ----
a = s.index('P("*The three buckets are only partly related.*')
b = s.index('P(f"*Combining the buckets')
new_c = (
    'P("*The three buckets are only partly related.* Petroleum and NGL are moderately correlated, mainly because Natural Gasoline follows crude oil, '
    'while Gas and Emissions is only loosely related to either (Figure 6.5). Within the buckets the picture is similar. Petroleum behaves as one bet placed five ways, '
    'with WTI and Brent the closest pair; Gas and Emissions is two bets, European gas, where TTF and UK Gas move together, and the rest, since Henry Hub and EUA are almost '
    'unrelated to every other product; and in NGL, Propane and Butane move together while Ethane is almost independent of oil. '
    'The energy premium as a whole is also close to unrelated to the premia in metals and agriculture.", "j")\n'
    'FIG(f"{D}/fig_6_5_corr_buckets.png", 3.4)\n'
    'CAP("Figure 6.5", "Correlation of the daily returns of the three energy bucket portfolios, 2012\\u20132026, before costs")\n\n')
s = s[:a] + new_c + s[b:]

# ---- combination paragraph with Figure 6.4 and the contribution shares ----
a = s.index('P(f"*Combining the buckets')
b = s.index('CAP("Table 6.1"')
new_k = (
    'P(f"*Combining the buckets raises the information ratio and lowers volatility* (Figure 6.4 and Table 6.1). The portfolio of all three buckets has the highest IR, '
    '{T61[\'All three buckets\'][0]:.2f}, and the lowest volatility, and it remains profitable, with an IR of 1.15, when its best year is excluded. '
    'Each bucket supplies a comparable share of its return, about a third from Petroleum, more than a quarter from Gas and Emissions and close to two fifths from NGL, '
    'so that even the weakest bucket on its own earns its place through its low correlation with the other two. Adding NGL lifts every combination, while the pair without it, '
    'Petroleum with Gas and Emissions, is the weakest of the three pairs. NGL is therefore the bucket that contributes most to a combined portfolio. It is also the thinnest market of the three, '
    'trading a small fraction of the volume of the oil contracts, and whether its premium survives the cost of trading is the subject of Section 7.", "j")\n'
    'FIG(f"{D}/fig_6_4_value100.png", 6.0)\n'
    'CAP("Figure 6.4", "Value of USD 100 invested in each energy bucket and in the portfolio of all three, before costs (log scale)")\n')
s = s[:a] + new_k + s[b:]
open(p, "w", encoding="utf-8").write(s)
print("patched")
