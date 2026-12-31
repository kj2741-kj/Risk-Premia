# Inventories, seasonality and the futures curve (prices to 2026-12-18)

Tests whether published inventories explain the shape of the futures curve and the returns of the five signals, and how much of that is seasonal. Full write-up: `CQL_Inventory_Analysis.pdf`. Tables as numbers: `CQL_Inventory_Supporting_Data.xlsx`.

## Main results
- The curve follows stocks in all 19 energy, base metal and crop products with data (gold and silver move the other way).
- The link stays significant in all 12 energy products and 3 crops when the season is removed from both stocks and the curve.
- Once the curve is known, stocks add little in most groups. Gas is the exception (three markets, two storage series).
- Removing the season improves Carry-Momentum in corn, wheat and soybean (Sharpe ratio -0.39 to 0.05) and lowers it in NGL (0.95 to 0.53).
- Winter heating does not explain the seasonal gains (main test t = 0.58).

## Run
From this folder, Python 3 with pandas, statsmodels, scipy, openpyxl:

    python p_out1.py      # tests A-D and G -> res1.json
    python p_season.py    # tests F and H   -> res2.json
    python p_link.py      # test I          -> p_link.csv
    python p_share.py     # test J          -> res_share.json   (after p_link.py)
    python p_follow.py    # follow-through without the season -> res_follow.json
    python p_heat.py      # test K          -> res_heat.json
    python p_supp.py      # supporting tables -> res_supp.json  (last; checks itself against the files above)
    python d_345.py       # weekly WTI, days of supply, other locations (printed; saved run in d_345.txt)

The first script that needs the curves reads them from `data/Prices_1218` through the engine's loaders (about one minute) and keeps them in `curves_cache.pkl` (not tracked).

## Data
| File | Content | Source |
|---|---|---|
| `signals_returns.csv.gz` | daily F1 log return, long-pair slope and the five positions, 27 products | our pipeline, tag 1218 |
| `stocks_monthly.csv` | month-end stocks: US energy, LME metals, London gold and silver | EIA (through DBnomics), Westmetall, LBMA |
| `eurostat.csv` | gas, gas oil and crude stocks | Eurostat |
| `grain_stocks.csv` | quarterly US stocks as first published, with release date | USDA Grain Stocks |
| `eia_weekly_crude.csv` | weekly US and Cushing crude stocks | EIA |
| `raw/dbnomics_eia/` | EIA monthly series used for days of supply | EIA (through DBnomics) |
| `hdd/`, `hdd_eu.json` | heating degree days, US (population weighted) and Germany | NOAA CPC, Eurostat |

`fetch_*.py` and `parse_*.py` rebuild the USDA, LME and Eurostat files. The raw downloads are not tracked.

## Rules
`SPEC_deeper_1231.md` lists the test rules, written before the results. The follow-through test was added after seeing other results and is exploratory. Groups are the ones used in the paper. The Sharpe ratio is (exp(252 x mean log return) - 1) / (s.d. of simple returns x sqrt(252)), before costs.
