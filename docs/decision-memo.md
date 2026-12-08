# Capstone Investment Committee Decision Memo

> **Mandatory AI & Authorship Statements:**  
> 1. **AI Assistance Disclosure:** I used **Google Antigravity (Gemini / Claude)** for module integration, test scaffolding, and UI layout, and embedded **Purdue RCAC GenAI Studio (`llama3.1`)** behind the scenes (`genai_extractor.py`) to extract structured downside stress shocks from SEC Form 10-K prose behind a deterministic validation guard. All financial modeling repairs, valuation assumptions, hedging designs, and final committee decisions are my own.  
> 2. **Educational Scope Disclaimer:** Built for academic evaluation in **FIN 43900 (Purdue University)**; educational decision support only, not individualized investment advice.

**To:** Meridian Foundation Investment Committee (Intended Decision User)  
**From:** Lucas Timm, Lead Analyst  
**Date:** December 2026 | **Horizon:** 5–7 Year Endowment Reserve Horizon (Annual Rebalancing; \$3.0M/yr Grant Draw)  
**Committee Ask:** Decide (1) whether to initiate **Marriott International (`MAR`)** inside the **\$100M Reserve Mandate** and at what reserve pilot size, and (2) whether to **approve, revise, defer, or reject** this integrated system for ongoing decision use.

---

## 1. Two-Part Committee Recommendation

### Part 1 — Financial Action & Conditions
* **Reserve Allocation:** **Deploy a bounded 5%–10% (\$5.0M–\$10.0M) Conditional Pilot** into **`55.0% SGOV / 45.0% PEJ / 0.0% RXI / 0.0% MAR`**; retain 90%–95% in the strategic `40% SGOV / 60% RXI` benchmark.
  * *Gross & Net Hurdle Bridge:* Optimal weights deliver **`5.16%` gross expected return** (`9.60%` vol). While an immediate 100% transition (`30.0%` turnover = `15 bps` friction) yields `5.01%` net, a **10% Pilot (`3.0%` portfolio turnover = `1.5 bps` proportional friction) delivers `5.145%` net return**—clearing the **`5.03%` FRED `DGS10` hurdle** on *both* gross and net bases.
* **Marriott (`MAR`) Corporate Sleeve:** **WATCH / DEFER (`0.0%` Weight at \$335.50).** A siloed historical optimizer allocates **`7.0%` (\$7.0M)** to `MAR` on trailing `+20.1%` post-COVID momentum, but Project 1's repaired 3-statement FCFE floor (**\$173.95/sh**) proves `MAR` is **+92.9% overvalued** (`-10.90%` implied 5-year forward return).
* **Pre-Authorized Entry & Hedge:** Initiate **5.0%–8.0% `MAR`** (`<= 8.0%` IPS single-issuer cap) *only* if `MAR` closes **`<= $220.00/sh`** with net room growth `>= 3.5%`. Hedge cyclical travel beta (`OLS Beta = 0.99` to `PEJ`, $R^2 = 65.2\%$) by **displacing `PEJ` 0.99-for-1 (`-41.0%` vol reduction)** and holding a **`61.7% SGOV` rate-duration barbell**.

### Part 2 — System Governance Verdict
* **Verdict:** **APPROVE WITH REVISION.** Approve today for **DCF valuation gating, cross-component contradiction detection, and pilot monitoring**. Defer unsupervised full-\$100M trade execution until (1) covariance shrinkage resolves the `+40.0 pp` 36-month window jump (`55% -> 95% SGOV`), and (2) live quarterly SEC XBRL feeds replace static annual 10-K inputs.

---

## 2. Edition A → Edition B Boundary, Repairs & Two-Way Integration

| Surface | Edition A (Siloed Pre-Capstone Baseline) | Edition B (Repaired & Integrated Capstone System) | Decision Impact |
|---|---|---|---|
| **Corporate (`proforma_mar.py`)** | Applied `48%` gross margin onto already-netted `$5,050M` fees (`$64.61/sh` double-haircut bug). | Restored `$26,186M` GAAP gross revenue & `$5,615M` (`21.44%`) net fee pool (`0.0000` BS gap -> **`$173.95/sh`** FCFE floor). | Establishes accurate intrinsic anchor (`$139.53` FCFF DCF at a market-weighted `9.09%` WACC; `$173.95` FCFE). |
| **Portfolio Merge (`app.py`)** | Hardcoded `MAR` at `+11.2%` return, allowed `20%` single-stock weight, omitted `<=8%` issuer check. | Wired live to `proforma_mar.py` forward return (`-10.90%`), 60m covariance, `<=8.0%` IPS cap, & `0.99x PEJ` hedge. | Blocks `7.0%` momentum error; prevents IPS concentration breach. |
| **Macro Rate Bridge** | Corporate discount rates and Reserve Hurdle were disconnected constants. | Shared rate delta shifts both: `-34 bps` (`4.69%`) moves FCFF WACC from `9.09%` to `8.75%`, FCFE Ke from `8.90%` to `8.56%`, and lifts `MAR` FCFE to **`$184.10/sh`** while Reserve `SGOV` rises to **`70%`**. | Enforces macro consistency across equity & fixed-income sleeves. |
| **10-K Risk Stress (`genai_extractor.py`)** | Manual qualitative prose only; no automated filing parser. | Live Purdue GenAI Studio (`llama3.1`) + deterministic guard catching unit-scale, pass-through, & debt-period errors. | Sets guarded downside floor (`$121.87`–`$124.48/sh`) w/ `>=$300M` cash. |

---

## 3. System Limitations & Actionable Reversal Triggers

* **What This System Cannot Establish:** (1) Out-of-sample covariance stationarity across inflation regimes (`+40.0 pp` 36m cash jump); (2) intraday tail-correlation spikes beyond monthly normal VaR (`-10.64%`); and (3) off-balance-sheet franchisee hotel mortgage defaults prior to royalty delinquency.
* **Reversal Triggers:**
  1. **Initiate `MAR` Sleeve (5%–8%):** `MAR` closes `<= $220.00/sh` with trailing net room growth `>= 3.5%` (execute via `0.99x PEJ` displacement).
  2. **Scale Reserve Pilot (>10%):** Rolling 36m vs 60m `SGOV` weight drift remains `<= 15.0 pp` for 4 consecutive quarters.
  3. **Suspend Pilot / Revert to 60/40 Benchmark:** 12m realized volatility exceeds `12.0%` or `SGOV` liquid reserve dips below `20.0%`.
