# Independent Source Check — FCFF Risk-Free Rate

**Check date:** 2026-12-08  
**Valuation date:** 2026-09-30  
**Load-bearing input:** 10-year U.S. Treasury yield used as the FCFF CAPM risk-free rate in `wacc.py`.

| Primary series | Independent source | Observed 2026-09-30 value | Disposition |
|---|---|---:|---|
| FRED `DGS10` — 10-year constant-maturity Treasury yield | U.S. Department of the Treasury, Daily Treasury Par Yield Curve Rates, 10-year column | `5.29%` | Matched. `wacc.py` uses `0.0529`; the previous `5.03%` DGS10 label was corrected. |

**Source links:**

- [FRED DGS10](https://fred.stlouisfed.org/series/DGS10)
- [U.S. Treasury daily par yield curve — September 2026](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?field_tdr_date_value=2026&field_tdr_date_value_month=202609&type=daily_treasury_yield_curve)

**Decision effect:** The correction separates the Reserve Mandate's `5.03%` policy hurdle from the FCFF discount rate. The resulting market-weighted FCFF WACC is `9.09%`; the FCFF DCF is `$139.53/sh`. The linked FCFE valuation and portfolio gate remain separate and continue to block MAR at the `$335.50/sh` snapshot.
