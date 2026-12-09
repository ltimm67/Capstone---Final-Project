# Validation, Data Lineage & AI-Use Record

> **Mandatory AI & Authorship Statements:**  
> 1. **AI Assistance Disclosure:** I used **Google Antigravity (Gemini / Claude models)** to help write and refactor the code, tests, Streamlit interface, and first drafts of these documents, and **Purdue RCAC GenAI Studio (`llama3.1`)** inside the app (`genai_extractor.py`) to parse 10-K risk text into stress parameters behind a deterministic guard. I reviewed, tested, and corrected the AI output; corrections are logged in `docs/validation-and-ai-use.md`.  
> 2. **Analyst Responsibility & Scope:** The analysis and the decision are mine. This is education, not investment advice (FIN 43900, Purdue University).

---

## 1. Data Integrity, As-Of Boundaries, Licensing & Revision Handling

| Material Input | Source & Identifier | As-Of Boundary | Transformation / Exclusion Rule | Revisions, Licensing & Privacy |
|---|---|---|---|---|
| **Marriott 10-K Financials** | SEC EDGAR FY2025 Form 10-K (CIK `0001048286`, Accession `0001048286-26-000007`) | Filed `2026-02-10` (FY ended `2025-12-31`) | Excluded `-$19,139M` zero-margin pass-through reimbursed hotel payroll & `-$1,432M` owned/leased costs from `$26,186M` GAAP gross revenue -> `$5,615M` (`21.44%`) net fee pool. | **License:** U.S. Public Domain (SEC). Immutable accession prevents silent restatement drift. |
| **Q2 2026 Lodging Release** | Marriott Q2 2026 Earnings Release | `2026-08-03` | Used strictly for qualitative risk context (`-0.5%` international RevPAR dip); guard blocks mixing Q2 `$16.9B` debt into FY2025 10-K (`$16,211M`). | Public investor release; strictly separated by filing date in `validate_and_guard_ai_output()`. |
| **Mandate hurdle / risk-free-rate inputs** | Mandate hurdle: `5.03%` policy input. FCFF risk-free rate: FRED `DGS10`, independently checked to U.S. Treasury's 10-year par yield. | `2026-09-30` (`DGS10 = 5.29%`; policy hurdle = `5.03%`) | The policy hurdle drives allocation. WACC uses a separately built CAPM/market-weighted rate, avoiding an invalid substitution of the hurdle or Ke for FCFF WACC. | Public-domain Federal Reserve / Treasury data; point-in-time boundary locked. |
| **Equity Valuation Snapshot (`MAR` & Peers)** | Nasdaq / NYSE Closing Snapshot (`MAR`, `HLT`, `WH`, `H`) | `2026-09-10` (`MAR = $335.50`) | `H` (`-$0.55` GAAP EPS) excluded from P/E median (`not meaningful`); leave-one-out span logged (`$265.52`–`$475.87`). | Academic fair-use snapshot; matches Project 1 baseline. |
| **Monthly Return Universe (`SGOV, RXI, PEJ, MAR`)** | Yahoo Finance `Adj Close` (`prices.csv`) | `2021-10-01` to `2026-09-01` (60 completed months; incomplete Oct 2026 excluded) | Simple monthly returns (`P_t / P_{t-1} - 1`), annualized (`mean * 12`, Bessel `ddof=1` vol `* sqrt(12)`). | **Revision & Licensing:** Yahoo retroactively scales `SGOV` `Adj Close` on monthly ex-dividend dates; `prices.csv` is frozen & verified via SHA-256 hash for academic fair use. Zero PII or `.env` keys stored. |

**Disclosure — opening balance sheet:** Project 1's memo reports FY2025 total assets of `$27,318.0M`, cash `$385.0M`, receivables `$3,156.0M`, PP&E `$1,954.0M`, debt `$16,211.0M` and equity `-$3,842.0M`. The two residual lines in `proforma_mar.py` (`other_assets = $21,823M`, `other_liab = $14,949M`) are **balancing figures I solved so the opening balance sheet ties to `$27,318.0M`**; they are not separately sourced from the 10-K and differ from Project 1's code (`$21,981M` / `$15,107M`). Forecast ratios (SG&A %, D&A %, working-capital %, `4.5%` interest rate, `23%` tax) are analyst judgments, not 10-K facts. The `$220/sh` entry ceiling is a judgment (`max(5% below the FCFE floor, $220)`), not a derived value.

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
9. **Walk-Forward Out-of-Sample Holdout (`test_09`):** Trains strictly on `2021-10..2024-10` (36 returns) and evaluates unseen `2024-11..2026-09` (23 returns). The train window cannot clear the `5.03%` hurdle (2022 bear market), so the hurdle is stepped down on **train data only** (to `3.53%`), freezing `100% SGOV`. **Honest result:** the frozen rule earns `4.05%` on the unseen window, *below* the `5.03%` hurdle (Equal Weight earned `7.86%` and the 40/60 benchmark `5.11%`, with `10.25%` / `8.82%` volatility). I treat this as evidence for the pilot-only verdict and as a limitation: the hurdle is not reliably achievable out-of-sample. (An earlier draft fell back to the full-sample `55/45` weights, which leaked future data; that was caught and removed.)
10. **Project 2 Mandate Invariants (`test_portfolio_engine.py`, 9 tests):** Verifies fee drag, one-way turnover, downside deviation, Sortino ratio, marginal risk contributions summing to `100%`, crisis simulations, and trade blotter math.

---

## 3. Named Generative-AI Uses, Versions & Live Challenged Output Record

### Deterministic Guardrails Applied to Every AI Payload

1. **Reporting-period debt guard:** Rejects or corrects debt that does not match the audited FY2025 Form 10-K value of `$16,211.0M`; this prevents Q2 2026 debt or unrelated balance-sheet figures from entering the valuation.
2. **Unit and percentage-scaling guard:** Rescales and clamps malformed values so percentage shocks are interpreted as valid decimal inputs rather than impossible values such as `-2144`.
3. **Pass-through revenue guard:** Prevents a margin shock from being applied to GAAP gross revenue that includes `$19,139M` of zero-margin reimbursements; the model uses Marriott's net fee pool as the applicable margin base.

| Component | Tool / Model / Date | Task Performed | Documented Challenge & Deterministic Guard Disposition |
|---|---|---|---|
| **Embedded 10-K Risk Parser (`genai_extractor.py`)** | **Purdue RCAC GenAI Studio (`llama3.1:latest`)**, live calls on `2026-12-01` and `2026-12-06` (API timed out on one later attempt and the app fell back safely) | Parses a 10-K / Q2 2026 text excerpt into JSON downside shocks (`revpar_growth_shock_pp`, `net_fee_margin_haircut_pp`, `wacc_spread_shock_bps`). | **CHALLENGED & CORRECTED:** The live model, with the same prompt, produced different wrong answers on different calls: it returned `fy2025_10k_debt_m` values that were not the 10-K debt (including `-3,842,000,000`, the negative-equity figure in the wrong units), returned percentage-style numbers instead of decimals (e.g. margin shock `-2144`, RevPAR shock `-70` and `-200`), and chose `gross_revenue` (which includes `$19,139M` pass-through reimbursements) as the margin base. `validate_and_guard_ai_output()` enforced audited debt (`$16,211.0M`), rescaled units, clamped shocks, and bounded the net-fee shock at `-1.50 pp` (live guarded floor seen: `$121.87/sh`). |
| **Offline fixture (`data/verified_genai_protocol.json`)** | Analyst-authored, **not model output** | Lets a clean user run the app without an API key and exercises the guard on a realistic contaminated payload (`$124.48/sh` fixture floor). | Clearly labeled as an illustrative fixture in the file and in the app (`Offline Illustrative Fixture`); it is **not** presented as a captured AI response. |
| **Code, tests, UI & first drafts of these documents** | **Google Antigravity (Gemini / Claude models)**, `2026-12-01` to `2026-12-09` | Wrote and refactored the code, unit tests, Streamlit UI, and first drafts of the memo, validation record, README and launch post. | I reviewed the output; it found and I corrected: Project 1's `$64.61/sh` margin double-count, Project 2's missing `<=8%` single-issuer check on `MAR`, a look-ahead leak in the holdout test, and dollar-sign rendering collisions in Streamlit. |

---

## 4. Locked Changed-Input Record (End-to-End Protocol)

> **Human-authored section.** The prediction below must be written by me with AI closed and committed to Git *before* I run the shock. It is intentionally left blank in this draft.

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
