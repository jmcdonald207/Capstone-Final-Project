# Mandate evidence protocol
AI-assisted implementation, December 2026. Education, not investment advice.
No actual full holdings, Meridian opening weights, cumulative turnover, or position-size liquidity study have been supplied in this repository update. No fabricated evidence is included. The SGOV ETF eligibility distinction is accepted by the user for the project, not represented as external committee approval.

## Issuer concentration
Acquire complete, dated portfolio holdings from official fund providers: [SGOV](https://www.ishares.com/us/products/314116/sgov), [IEF](https://www.ishares.com/us/products/239456/ishares-710-year-treasury-bond-etf), [BND](https://investor.vanguard.com/investment-products/etfs/profile/bnd), [VT](https://investor.vanguard.com/investment-products/etfs/profile/vt). Preserve original files and mapping evidence; confirm redistribution rights. Normalize securities to a common ultimate issuer ID, including share classes and Treasury issues. Do not assume sovereign exemption. Cash, collateral, fund-of-fund positions and derivatives require documented attribution; do not label unknown residuals as an issuer. If exposures cannot be reconciled, leave insufficient evidence.
Upload a UTF-8 CSV with header:
```
fund,issuer_id,weight,as_of,source
```
Weights are decimal fractions, each of four funds sums to 1 (tolerance 0.0001), all rows share one date. The calculation sums fund portfolio weight times issuer weight across funds. The app reports every nonzero aggregate, maximum and verdict; preserve raw files, mapping, hash and as-of date. Uploaded data is structurally validated, not authenticated.

## Turnover
Obtain actual Meridian starting weights and already incurred calendar-year turnover from the portfolio/accounting record. No equal-weight starting portfolio assumed. Upload:
```
fund,weight,as_of,source,prior_year_turnover
```
Each of the four funds appears once including zero weights; use the same decimal prior-year-to-date turnover on every row. The app computes half the absolute weight changes plus actual YTD turnover, conditional on consistent measurement conventions. A portfolio containing other assets requires an expanded implementation; do not omit them or renormalize. No exception assumed.

## Liquidity
Upload actual documented position-size five-business-day liquidation/redeemability estimates, not merely T+1 settlement:
```
fund,redeemable_fraction_5days,as_of,source
```
One row per fund, same as-of date, decimal fractions. Preserve the underlying trading depth, size and execution analysis. The weighted fraction must meet 90%. Normal settlement is not a guarantee.

## Reserve loss
Use frozen actual SGOV adjusted closes. December-to-December returns for 2022–2025 are calculated from the saved October 2021–October 2026 sample; partial 2021 and 2026 are excluded. Historical pass does not guarantee future performance. Pause and escalate on a calendar-year loss exceeding 10%.

## Verdict
Any demonstrated failure yields FAIL. Missing or invalid evidence yields NOT CERTIFIED unless a failure already exists. A conditional numerical pass requires historical mode and every numerical evidence check to pass. Source authentication, policy approval, rolling five-year realized objective, future monitoring and independent validation remain necessary. The existing optimizer screens return and reserves; the compliance layer tests the resulting target and does not yet optimize over all additional constraints.

Update Dec 10: the separate simultaneous optimizer now includes the issuer, turnover and liquidity constraints in the search itself. See full-optimization.md. Earlier candidate-only descriptions apply only to the original comparison mode.
