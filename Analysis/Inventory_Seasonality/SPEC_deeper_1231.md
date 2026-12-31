# Deeper inventory tests: rules fixed before results (2026-12-31)
Sample from 2012-01. x = log stocks minus the mean of the same month/quarter/week in up to 5 previous years (min 2). Curve = the paper's long pair, log(near/far). r = F1 log return. "Signal return" = five-signal return. * = 5% two-sided.
T1 curve and stocks together: (a) next month's r on curve and -x, both divided by their own product's s.d., product means removed, errors clustered by month; alone and jointly. (b) next month's r earned in the direction of the signals, in four cells: position agrees with curve yes/no x agrees with stocks yes/no.
T2 low stocks: (a) curve on x with a cubic spline, knot 0 and month dummies (GHR form); slope at the product's 10th percentile of x v at its median. (b) signal return by fifth of x within product (previous month's x), lowest fifth v middle three.
T3 weekly: WTI only, US and Cushing (EIA refuses automated access; no other weekly series held). A figure for week ending Friday is used from the following Thursday.
T4 days of supply: stocks / trailing 12-month mean of (domestic use + exports); same tests A and B as before.
T5 locations: WTI on Cushing; Gasoil on NL and EU gas oil; TTF on EU, NL, DE gas; Brent on EU crude; UK Gas on UK gas (ends 2020).
T6 crops: USDA quarterly Grain Stocks as FIRST published, used from the day after release; curve at the end of the release month.
Crop question: signal return by signal and product, by agreement with the curve, seasonality of the curve, and whether the curve predicts next month's return, crops v energy.
Many tests are run: count them and say so.

# Addendum, fixed before results (paper's groups + seasonality in crops)
Groups = paper's: Energy (WTI, Brent, RBOB, HO, US NG), Base Metals (4), Precious (4), Agriculture (Corn, Wheat, Soybean, Sugar, Coffee, Live Cattle), Petroleum (5), Gas and Emissions (4), NGL (4). Sharpe = paper formula: (exp(252*mean log)-1)/(sd of simple returns*sqrt 252). Products with no stock data are named, not silently dropped.
S1 month-of-year share of variance (12 dummies, adjusted for chance) in: short-pair curve, long-pair curve, stocks, monthly return, monthly variance.
S2 deseasonalised signals: subtract from each pair's log slope the mean of the same calendar month in the previous 5 years (min 2), rebuild Carry and Carry Momentum with the paper's own rule, same lag; compare Sharpe with the original on the same days. If season is what breaks crops, the crop Sharpe should rise clearly.
S3 signal return by season: planting/growing (Apr-Aug), harvest (Sep-Nov), winter (Dec-Mar), for US crops.
S4 news: absolute return on Grain Stocks release day v other days; return on release day and over the next 20 days, in the direction of the change in x.
S5 persistence by paper group, and energy minus agriculture.

# S6 Is the missing follow-through in crops due to the season?, fixed before results
Next month's return on last month's change in the curve, in own s.d., month-clustered. Versions: short and long pair, raw and season removed (mean of the same calendar month in previous 5 years, min 2), next month's return raw and less its own past same-month mean; crops by part of year (Apr-Aug, Sep-Nov, Dec-Mar). If season is the cause, the crop effect should turn positive once it is removed, or in the quiet months.

# S7 Does the link between stocks and the curve come from the season?, fixed before results
(a) correlation of stocks and long-pair slope with the season removed from BOTH (same-month mean of up to 5 previous years, min 2), next to the version in the paper. (b) share of each product's stocks, short pair and long pair explained by calendar month, against its five-signal Sharpe, 27 products. (c) five-signal Sharpe by product with season-free Carry and Carry-Momentum if already saved in S3.

# S8 Winter heating, fixed before results
Heating products: Propane, NatGas, TTF, UKGas, HeatingOil. Other energy (no main heating use): WTI, Brent, RBOB, Gasoil excluded (mixed), Ethane, Butane (gasoline blending), NatGasoline. Winter = Nov-Mar.
H1 season share: heating v other. H2 what the season adds to Carry and Carry-Momentum (raw minus season-free signal return, bp/day) should be larger in heating products than in others, and larger in winter than in summer (difference in difference, Newey-West 21 lags).
H3 mechanism: heating degree days (HDD: US population weighted for US products, Germany for TTF/UKGas), deviation from the same month's mean of up to 5 previous years. Colder month -> stocks fall more than normal, curve moves to backwardation, price rises; more so in heating products; placebo = other energy.
H4 winters: seasonal gain per winter v HDD deviation of the winter (few observations, descriptive).
Primary test = H2 difference (heating minus other, winter minus summer). The heating idea is supported only if H2 and H3 both hold.
