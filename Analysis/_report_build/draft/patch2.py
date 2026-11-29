p = "Analysis/_report_build/draft/build_docx.py"
s = open(p, encoding="utf-8").read()
i = s.index('    "impact":')
j = s.index("\n", i)
new = ('    "impact": "Loeb, T. F. (1983), \\u201cTrading Cost: The Critical Link Between Investment Information and Results\\u201d, *Financial Analysts Journal* 39, 39\\u201344; '
       'Grinold, R. C. and Kahn, R. N. (2000), *Active Portfolio Management*, 2nd ed., McGraw-Hill; '
       'T\\u00f3th, B., Lemp\\u00e9ri\\u00e8re, Y., Deremble, C., de Lataillade, J., Kockelkoren, J. and Bouchaud, J.-P. (2011), \\u201cAnomalous Price Impact and the Critical Nature of Liquidity in Financial Markets\\u201d, *Physical Review X* 1(2), 021006; '
       'Bouchaud, J.-P., Bonart, J., Donier, J. and Gould, M. (2018), *Trades, Quotes and Prices: Financial Markets Under the Microscope*, Cambridge University Press. '
       'Almgren, R., Thum, C., Hauptmann, E. and Li, H. (2005), \\u201cDirect Estimation of Equity Market Impact\\u201d, *Risk* 18(7), 57\\u201362, estimate an exponent of 3/5 for equities; the square root is used here as the simplest widely used form, not as an estimate for commodity swaps.",')
s = s[:i] + new + s[j:]
old = "The square-root form reflects the empirical regularity that the price impact of a large order grows with the square root of its size relative to daily volume and in proportion to volatility"
assert old in s
s = s.replace(old, "The square-root form is the standard practitioner model of market impact and has since been given a theoretical basis: the price impact of a large order grows with the square root of its size relative to daily volume and in proportion to volatility")
open(p, "w", encoding="utf-8").write(s)
print("ok")
