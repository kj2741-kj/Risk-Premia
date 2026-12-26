# Story skeleton: where commodity risk premia work, and how much capital they can carry

Basis: 0930 (prices to 30 September 2026), reported from 2012, five signals, equal weight everywhere (inverse volatility in the appendix). Section 3 to 6 at zero cost; cost enters in Section 7.
Rules: text-led, 2 to 3 numbers per section, no negative numbers quoted (say "no premium" / "negative performance"), footnotes (not in-line), each section ends with a hook. Other asset classes get words and one chart, not tables of numbers.

## 1. Abstract
- One paragraph: five rule-based signals on four asset classes, energy is the only one with a premium, three energy sub-portfolios, NGL best on paper, liquidity penalty reverses the ranking at scale, petroleum is the large-portfolio standard.
- Numbers: none or one (the energy-only Sharpe).

## 2. Introduction (footnotes: yes)
- Claim: a commodity risk premium is a return for bearing storage and hedging pressure, so it should be strongest where storage is hard.
- Story: theory of storage (metals easy to store, oil and gas not), earlier energy evidence, the gap: no study asks how much capital each premium can carry.
- Footnotes: Fernandez-Perez, Fuertes and Miffre (2021) and Fan et al. (2026) are in the repo; storage theory, carry/momentum/skewness/value literature and the market-impact literature are to be added and verified before use.
- Hook: "We therefore test four classical asset classes, then go deep where the premium appears."

## 3. Data and methodology (footnotes: yes; every symbol defined)
- Content: products and exchanges (table), Bloomberg generic futures, roll rule, the five signals (one definition table), position sizing (+1, 0, -1), equal weight across signals, products, buckets; returns in log terms; Sharpe definition; no costs until Section 7.
- Cost and penalty definitions are previewed in one line and defined in Section 7.
- Hook: "Applied to the four classical asset classes the signals give very different answers."

## 4. Classical portfolio: four asset classes (about 4 paragraphs, bullets allowed)
Claim: only Energy earns a premium. Numbers to highlight: Energy Sharpe 0.83; classical four-asset-class portfolio 0.44; the other three in words.
Chart 1 (equity lines): growth of $100 for the four asset classes. Chart 2 (bar): Energy by signal. No tables in the text; per-product tables in the appendix.

Key findings per asset class and asset (words only):
- Energy (WTI, Brent, RBOB, Heating Oil, Henry Hub): a real premium, persistent and strongest in 2017 to 2021 and still positive after 2022. Carry-Momentum and Momentum lead, Carry follows, Skewness adds a little. Value does not perform and reduces overall performance. WTI is the strongest single product, Brent and Heating Oil follow, RBOB works only from 2017, Henry Hub earns no premium and is the weak link.
- Base Metals (Copper, Aluminium, Lead, Zinc): close to no premium. Only Value works (Lead, Zinc); Momentum is negative in Copper and Lead. Aluminium is the one product with some trend, but not stable across periods.
- Precious Metals (Gold, Silver, Platinum, Palladium): no premium. Momentum and Carry-Momentum have negative performance; Palladium is the weakest, Silver and Platinum are close to flat. Gold's result switches sign between periods.
- Agriculture (Corn, Wheat, Soybean, Coffee, Live Cattle, Sugar): no premium and the weakest class. Only Skewness shows a small benefit (Corn, Soybean, Wheat). Live Cattle has negative performance in every period; Coffee and Sugar are flat.
- Theory-of-storage link: metals are cheap to store and agriculture is seasonal and storable, so the term structure carries little information; energy is costly to store, so carry and momentum are rewarded.
- Hook: "Energy is the only asset class that rewards the signals, so the question becomes where inside energy the premium is strongest."

## 5. Mid-conclusion (half a page)
- Three bullets: energy works; the classical four-class portfolio is carried by energy alone; energy is not one market, it is petroleum, gas and emissions, and NGL.
- Hook: "We split energy into three buckets by market structure and compare them."

## 6. Three energy buckets
6.1 Petroleum (WTI, Brent, RBOB, Heating Oil, Gas Oil); 6.2 Gas and Emissions (Henry Hub, TTF, UK Gas, EUA); 6.3 NGL (Ethane, Propane, Butane, Natural Gasoline). Naphtha is excluded for thin liquidity.
Claim: all three earn a premium; NGL is the strongest, Petroleum the steadiest, Gas and Emissions the most uneven. Numbers to highlight: NGL 1.28, Petroleum 1.00, Gas and Emissions 0.68.
Charts (3): (1) equity lines of the three buckets; (2) correlation heat map of the 13 products (Petroleum products move together; Gas and Emissions and NGL are largely independent of crude; Natural Gasoline is the NGL that follows crude); (3) bar chart: Sharpe by product, grouped by bucket.

Key findings per bucket and asset (words only):
- Petroleum: steady premium in every period. Gas Oil and WTI are the strongest and Gas Oil is still working after 2022; Brent and Heating Oil are solid; RBOB is the later bloomer. Value fails in every product.
- Gas and Emissions: premium driven by European gas. TTF is the strongest, UK Gas strong until 2022 then fades; Henry Hub and EUA earn no premium. Carry and Skewness lead; Value has negative performance and drags the bucket.
- NGL: the highest premium and the most consistent. Propane is the best single asset in the whole study and works in every period; Butane is nearly as strong; Ethane is trend-driven and moderate; Natural Gasoline works through Carry-Momentum and only after 2017.
- Correlations: Petroleum assets are tightly linked, NGL is only partly linked to Petroleum (mainly through Natural Gasoline), Gas and Emissions is close to independent; so combining buckets diversifies.
- Pairwise portfolios (Petroleum + NGL, Petroleum + Gas and Emissions, Gas and Emissions + NGL) and the all-three portfolio, at zero cost: all-three is best (1.37), NGL pairs next. Show as one small table.
- Mid-conclusion: NGL is best on paper but it trades a few hundred million dollars a day at most (Ethane and Natural Gasoline about 50 million), against tens of billions for WTI and Brent.
- Hook: "A premium is only worth what can be traded; Section 7 prices that."

## 7. Liquidity metric and penalty
Content: (a) liquidity metric: daily traded notional of the 12-month strip (Calendar 2025), participation = trade size / daily volume; (b) the square-root penalty above a 10% participation threshold (5% as a sensitivity), every symbol defined; (c) the propane walk-through: real propane volume, unit size at USD 250M, one trade day, the cost computed step by step; (d) the cost ladder: no cost, 5 bps, 5 bps plus penalty, flat 10 and 20 bps sensitivity.
Claim: Petroleum and Gas and Emissions are unaffected up to the sizes tested; NGL loses most of its premium by USD 100M and its premium by USD 250M; adding NGL helps only at small capital.
Numbers: NGL 1.22 at 5 bps, 0.22 at USD 100M; all-three 1.24 at USD 100M, 0.94 at 250M; Petroleum + Gas and Emissions 1.03 at every size.
Table 1 (main): Sharpe without cost, with 5 bps, with penalty at USD 100M / 250M / 500M for Petroleum, Gas and Emissions, NGL, the three pairs and the all-three portfolio. Appendix: 1B, 5% threshold, flat-cost sensitivity.
Chart: line chart of Sharpe against capital for the pairs and the all-three portfolio (the ranking changes with size).
Findings per bucket: Petroleum never meets the penalty; Gas and Emissions only at USD 1B (UK Gas and EUA); NGL is penalised first (Ethane and Natural Gasoline, then Butane); Propane holds up best because it is the deepest NGL market.
- Hook: "What should an investor hold, and at what size?"

## 8. Conclusion
- Energy is the only classical asset class where the premium works; within energy NGL looks best, but liquidity limits it to small capital; standard Petroleum, combined with Gas and Emissions, is the portfolio that carries large capital; Naphtha cannot be justified on liquidity.
- Limitations (short): in-sample, the penalty's impact coefficient and one-day execution assumption, 2025 liquidity applied to the whole sample.
- No numbers beyond two.

## Appendix
A. Per-product tables for all asset classes (Sharpe by signal and by period). B. Inverse-volatility versions of every portfolio. C. Full penalty grids (1B, 5% threshold, flat-cost sensitivity). D. Correlation matrices. E. US Power (standalone). F. Data and roll details. G. Product and exchange table.

## Open items before drafting
1. Footnote sources: verify each reference before citing.
2. Section 7 propane example: confirm which trade day to walk through (I'd pick a day when all five propane sleeves trade the same way).
3. Charts are produced from `Analysis/_report_build/out/res_tc0.pkl` and `penalty_table.csv`, nothing else.
