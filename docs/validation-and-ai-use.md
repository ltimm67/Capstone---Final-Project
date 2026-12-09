# Validation, Data Lineage & AI-Use Record

> **Mandatory AI & Authorship Statements:**  
> 1. **AI Assistance Disclosure:** I used **Google Antigravity (Gemini / Claude)** for module integration, test scaffolding, and UI layout, and embedded **Purdue RCAC GenAI Studio (`llama3.1`)** behind the scenes (`genai_extractor.py`) to extract structured downside stress shocks from SEC Form 10-K prose behind a deterministic validation guard. All financial modeling repairs, valuation assumptions, hedging designs, and final committee decisions are my own.  
> 2. **Educational Scope Disclaimer:** Built for academic evaluation in **FIN 43900 (Purdue University)**; educational decision support only, not individualized investment advice.

---

## 1. Data Integrity, As-Of Boundaries, Licensing & Revision Handling

| Material Input | Source & Identifier | As-Of Boundary | Transformation / Exclusion Rule | Revisions, Licensing & Privacy |
|---|---|---|---|---|
| **Marriott 10-K Financials** | SEC EDGAR FY2025 Form 10-K (CIK `0001048286`, Accession `0001048286-26-000007`) | Filed `2026-02-10` (FY ended `2025-12-31`) | Excluded `-$19,139M` zero-margin pass-through reimbursed hotel payroll & `-$1,432M` owned/leased costs from `$26,186M` GAAP gross revenue -> `$5,615M` (`21.44%`) net fee pool. | **License:** U.S. Public Domain (SEC). Immutable accession prevents silent restatement drift. |
| **Q2 2026 Lodging Release** | Marriott Q2 2026 Earnings Release | `2026-08-03` | Used strictly for qualitative risk context (`-0.5%` international RevPAR dip); guard blocks mixing Q2 `$16.9B` debt into FY2025 10-K (`$16,211M`). | Public investor release; strictly separated by filing date in `validate_and_guard_ai_output()`. |
| **Mandate hurdle / risk-free-rate inputs** | Mandate hurdle: `5.03%` policy input. FCFF risk-free rate: FRED `DGS10`, independently checked to U.S. Treasury's 10-year par yield. | `2026-09-30` (`DGS10 = 5.29%`; policy hurdle = `5.03%`) | The policy hurdle drives allocation. WACC uses a separately built CAPM/market-weighted rate, avoiding an invalid substitution of the hurdle or Ke for FCFF WACC. | Public-domain Federal Reserve / Treasury data; point-in-time boundary locked. |
| **Equity Valuation Snapshot (`MAR` & Peers)** | Nasdaq / NYSE Closing Snapshot (`MAR`, `HLT`, `WH`, `H`) | `2026-09-10` (`MAR = $335.50`) | `H` (`-$0.55` GAAP EPS) excluded from P/E median (`not meaningful`); leave-one-out span logged (`$265.52`–`$475.87`). | Academic fair-use snapshot; matches Project 1 baseline. |
| **Monthly Return Universe (`SGOV, RXI, PEJ, MAR`)** | Yahoo Finance `Adj Close` (`prices.csv`) | `2021-10-01` to `2026-09-01` (60 completed months; incomplete Oct 2026 excluded) | Simple monthly returns (`P_t / P_{t-1} - 1`), annualized (`mean * 12`, Bessel `ddof=1` vol `* sqrt(12)`). | **Revision & Licensing:** Yahoo retroactively scales `SGOV` `Adj Close` on monthly ex-dividend dates; `prices.csv` is frozen & verified via SHA-256 hash for academic fair use. Zero PII or `.env` keys stored. |

---

## 2. Automated Test Suite, Known Answers & Walk-Forward Holdout (`20 / 20 PASS`)

Executed via `python -m unittest discover -s tests -p "test_*.py" -v` (**20 tests passing in `<0.25s`**: 9 reused Project 2 tests in `tests/test_portfolio_engine.py` + 11 Capstone tests in `tests/test_capstone.py`):
1. **Lab 05 Synthetic DCF Known Answer (`test_01`):** Reproduces `$27.4974/sh` (`$27.50`) exact training benchmark via `dcf.calculate_dcf()`.
2. **Marriott Unlinked FCFF DCF (`test_02`):** Verifies `$139.5294/sh` at a `9.09%` market-weighted FCFF WACC. `test_02b` verifies the WACC build and `test_02c` verifies an EV/EBITDA cross-check.
3. **Project 1 Reuse & Repair Tie-Out (`test_03`):** Confirms legacy double-haircut bug (`$64.61/sh`) is repaired to **`$173.95/sh`** with `0.0000` balance-sheet gap across `FY2026E–FY2030E` and ending cash `>= $300.0M`.
4. **Loud Diagnostic Break Test (`test_04`):** Injecting a `+$50.0M` cash offset in `FY2026E` raises an immediate `AssertionError` (`gap = +50.0000M`).
5. **Behind-the-Scenes GenAI Output Guard (`test_05`):** Verifies `validate_and_guard_ai_output()` catches Q2/FY25 debt period mixing, unit-scale confusion, and pass-through gross revenue margin contamination.
6. **Cross-Component Contradiction Test (`test_06`):** Siloed historical optimizer allocates `7.0%` (`$7.0M`) to `MAR` (`+20.1%` trailing return), contradicting the `$173.95` Corporate FCFE floor (`-10.90%` forward return). Integrated gate blocks `MAR` to `0.0%`; at `$160/sh`, the optimizer opens only `1.0%` (not a pre-authorized 5%–8% sleeve).
7. **Two-Way Shared Rate Bridge (`test_07`):** Lowering hurdle `5.03% -> 4.69%` lowers FCFF WACC (`9.09% -> 8.75%`) and `MAR` Ke (`8.90% -> 8.56%`, lifting FCFE floor to `$184.10/sh`) while increasing portfolio `SGOV` (`55% -> 70%`).
8. **OLS Sector Hedging (`test_08`):** Verifies `PEJ` leisure beta (`0.99`, $R^2 = 65.2\%$) cuts `MAR` standalone volatility (`26.13%`) by `-41.0%`.
9. **Zero-Leakage Walk-Forward Out-of-Sample Holdout (`test_09`):** Trains strictly on `2021-10..2024-10` (36 returns) and evaluates unseen `2024-11..2026-09` (23 returns). The 5.03% policy hurdle was infeasible on the train window, so the engine stepped it down on train data only to `3.53%`, froze a 100% SGOV rule, and observed `4.05%` annualized return with `0.13%` volatility on the unseen period. This honest shortfall supports the pilot-only governance verdict rather than full adoption.
10. **Project 2 Mandate Invariants (`test_portfolio_engine.py`, 9 tests):** Verifies fee drag, one-way turnover, downside deviation, Sortino ratio, marginal risk contributions summing to `100%`, crisis simulations, and trade blotter math.

---

## 3. Named Generative-AI Uses, Versions & Live Challenged Output Record

| Component | Tool / Model / Date | Task Performed | Documented Challenge & Deterministic Guard Disposition |
|---|---|---|---|
| **Embedded 10-K Risk Parser (`genai_extractor.py`)** | **Purdue RCAC GenAI Studio (`llama3.1:latest`)**, tested live `2026-12-01` & `2026-12-06` (Institutional RCAC API; offline fallback in `data/verified_genai_protocol.json`) | Parses unstructured 2025 Form 10-K & Q2 2026 prose into JSON downside shocks (`revpar_growth_shock_pp`, `net_fee_margin_haircut_pp`, `wacc_spread_shock_bps`). | **CHALLENGED & CORRECTED LIVE:** On live Purdue API runs, `llama3.1:latest` (a) swapped negative book equity (`-$3,842M`) or Q2 debt (`$16,900M`) into `fy2025_10k_debt_m`, (b) returned percentage-point integers (`-2.0`, `-21.44`) instead of decimals, and (c) selected `gross_revenue` (contaminated by `$19,139M` pass-through hotel payroll). `validate_and_guard_ai_output()` normalized unit scales (`1/100`), enforced audited 10-K debt (`$16,211.0M`), and bounded net-fee margin shock at `-1.50 pp` (`$121.87/sh` live guarded floor; `$124.48/sh` manual-protocol floor). |
| **System Integration & UI** | **Google Antigravity (Gemini / Claude)**, `2026-12-01` to `2026-12-06` | Assisted with integrating Project 1 + Project 2 into a 3-module × 4-tab Streamlit app and unit tests. | Caught and repaired Project 1's `$64.61/sh` double-haircut bug, fixed Project 2's missing `<=8.0%` single-issuer cap, and fixed Streamlit `$` LaTeX rendering collisions. |

---

## 4. Locked Changed-Input Record (End-to-End Protocol)

> **Reminder Before Recording Videos:**  
> 1. **Close AI**, fill in your prediction below in your own words, and commit to Git *before* running the shock (`git add docs/validation-and-ai-use.md && git commit -m "Lock human AI-off prediction prior to MAR drawdown run"`).  
> 2. Paste that pre-run commit hash below, run the `$335.50 -> $155.00` shock in `app.py`, and fill in the post-run result & diagnosis.

| Field | Pre-Run / Post-Run Evidence |
|---|---|
| **Changed Input & Units** | `mar_market_price` (USD per share): Old Base Value = **`$335.50/sh`** → New Shocked Value = **`$155.00/sh`** (Shared Hurdle fixed at `5.03%`, 60m window, Corporate DCF Gate `ON`). |
| **Human AI-Off Prediction (Committed Before Run)** | `[I think that if MAR's price ends up falling from $335 to $155, I think the valuation gate to open and MAR will have a positive allocation. It will be capped, and also as long as the hurdle stays at 5.03%. I think the committee's consensu will change from watch/defer to a conditional, hedged pilot. The main reason for this is because the market price will now be below the intrinsic-value entry ceiling price. I have doubts about the model approving a full 8% allocation, due to volatitlity with the portfolio and different hedge constraints. If the allocation remains at zero even with the lower price, then I will investigate more on what exactly caused this result. It could be due to the hurdle or the optimization constraint.]` |
| **Immutable Pre-Run Git Commit Hash** | `fd09fe51fe9a7d535bfc6b2b95c7f752119d7984` — committed before the changed-price engine run. |
| **Actual Post-Run Engine Result** | At `$155.00/sh`, the FCFE floor remained `$173.95/sh`; the valuation gate **opened** (`ACCUMULATE`), forward expected return was `+3.18%`, and the optimizer allocated `1.0% MAR / 55.0% SGOV / 44.0% PEJ / 0.0% RXI`. Gross return was `5.12%`, volatility `9.60%`, and the 10% pilot net return was `5.11%`. |
| **Decision Effect & Divergence Diagnosis** | Prediction direction was correct: the gate opened and the action changed from `WATCH / DEFER MAR` to a conditional hedged pilot containing MAR. The allocation was **1.0%, not 8.0%**: the optimizer retained its reserve, volatility, and hedge constraints, so passing the valuation gate is necessary but not sufficient for a full issuer-cap allocation. System governance remains `APPROVE WITH REVISION`. |

---

## 5. Clean-User Cold-Run Receipt (Without `.env`)

| Field | Cold-Run Verification Evidence |
|---|---|
| **Tester & Environment** | Automated clean-room verification in a disposable Windows Python 3.13 virtual environment on `2026-12-07`; copied project excluded `.env` and Git metadata. |
| **Commands Executed** | `python -m venv .venv && .venv\\Scripts\\python -m pip install -r requirements.txt && .venv\\Scripts\\python verify_capstone.py && .venv\\Scripts\\python -m unittest discover -s tests -p "test_*.py" -v && .venv\\Scripts\\python -m streamlit run app.py --server.port 8504 --server.headless true` |
| **First Blocker & Resolution** | No dependency, verification, or test failures. The manual-protocol fallback loaded without `.env`; `verify_capstone.py` completed, the current suite has `20 / 20` passing tests, and the app returned HTTP `200` at `http://localhost:8504`. |
