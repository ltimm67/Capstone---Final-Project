# Capstone — Integrated Corporate & Institutional Investment Decision System

> **Mandatory AI & Authorship Statements:**  
> 1. **AI Assistance Disclosure:** I used **Google Antigravity (Gemini / Claude)** to assist with Python module integration, test scaffolding, and Streamlit interface layout, and embedded **Purdue RCAC GenAI Studio (`llama3.1`)** behind the scenes (`genai_extractor.py`) to extract structured downside stress shocks from SEC Form 10-K prose behind a deterministic validation guard. All financial modeling repairs, valuation assumptions, hedging designs, and final committee decisions are my own.  
> 2. **Educational Scope Disclaimer:** Built for academic evaluation in **FIN 43900 (Purdue University)**; educational decision support only, not individualized investment advice.

---

## Grader Evidence Map

| Rubric question | Fastest evidence |
|---|---|
| Does the app run and show a decision? | [Quickstart](#quickstart-stranger-standard-runs-offline-or-with-purdue-genai-key) and [visible output](visible_output.json) |
| Is corporate finance materially connected to the portfolio decision? | [`integration_engine.py`](integration_engine.py) and [`tests/test_capstone.py`](tests/test_capstone.py) |
| Was Project 1 reused and repaired? | [`corporate_engine.py`](corporate_engine.py), [`proforma_mar.py`](proforma_mar.py), and [`docs/decision-memo.md`](docs/decision-memo.md) |
| Is FCFF discounted correctly and independently checked? | [`wacc.py`](wacc.py), [`comps.py`](comps.py), and [`docs/independent-source-check.md`](docs/independent-source-check.md) |
| Is the GenAI component load-bearing and guarded? | [`genai_extractor.py`](genai_extractor.py) and [`docs/validation-and-ai-use.md`](docs/validation-and-ai-use.md) |
| Is there a committed changed-input record? | Pre-run commit `fd09fe5`, post-run commit `5fd9715`, and [the Locked Record](docs/validation-and-ai-use.md#4-locked-changed-input-record-end-to-end-protocol) |
| Can the result be reproduced? | `python verify_capstone.py`, the 20-test suite, and the cold-run receipt |

## Optional Browser Deployment

The repository is ready for Streamlit Community Cloud. Create an app from this GitHub repository, select branch `master`, and set the main file to `app.py`. No secret is needed for the default manual-protocol fallback. If a live Purdue API key is added later, store it only in Streamlit's secret manager; never commit it.

---

## Executive Decision Summary & Visible Output (Stranger Standard)

**Committee Ask:** Should the **Meridian Foundation Investment Committee** initiate a corporate equity sleeve in **Marriott International, Inc. (`MAR`)** within its **\$100M Reserve Mandate**, and should the committee **approve, revise, defer, or reject** this integrated system for ongoing decision use?

### Two-Part Committee Recommendation
1. **Part 1 — Financial Action & Conditions:** **DEPLOY 5%–10% (\$5M–\$10M) RESERVE PILOT (`55% SGOV / 45% PEJ / 0% RXI / 0% MAR`) & WATCH / DEFER `MAR` AT \$335.50.**  
   - **Why `MAR` is `0.0%` today:** A siloed historical optimizer sees `MAR`'s `+20.1%` trailing 60-month return and allocates `7.0%` (`$7.0M`). Our integrated corporate engine proves `MAR` at **\$335.50** trades **+92.9% above** its repaired **\$173.95** linked 3-statement FCFE floor (`-10.90%` implied 5-year forward return), blocking the allocation.  
   - **Pre-Authorized Conditional Entry & Hedge:** Initiate up to a **5%–8% `MAR` sleeve** *only* if `MAR` pulls back **`<= $220.00/sh`** while net room growth remains `>= 3.5%`. Hedge cyclical travel RevPAR beta (`OLS Beta = 0.99`, $R^2 = 65.2\%$) by displacing **`PEJ`** dollar-for-dollar (`-41.0%` volatility cut) and pairing with a **`61.7% SGOV`** Treasury barbell.
2. **Part 2 — System Governance Verdict:** **APPROVE WITH REVISION.**  
   - Approve immediately as a **fiduciary valuation gate, cross-component contradiction detector, and pilot monitor**. Defer unsupervised full-\$100M auto-execution until two revisions are completed: (a) covariance shrinkage to cure the `+40.0 pp` 36-month window jump (`55% -> 95% SGOV`), and (b) automated quarterly XBRL balance-sheet ingestion.

### Pre-Rendered Integrated Comparison Table

| Strategy / Mode | SGOV | RXI | PEJ | MAR | Gross Return | Volatility | Governance Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| **1. Baseline: Equal Weight (3-ETF)** | 33.3% | 33.3% | 33.3% | 0.0% | 4.72% | 12.76% | **FAILS MANDATE** (Hurdle & Vol) |
| **2. Baseline: Inverse Volatility** | 95.4% | 2.4% | 2.2% | 0.0% | 3.84% | 1.07% | **FAILS MANDATE** (Return < 5.03%) |
| **3. Siloed Historical (No DCF Gate)** | 90.0% | 0.0% | 3.0% | **7.0%** | 5.05% | 2.44% | **REJECTED** (Contradicts DCF Floor) |
| **4. Integrated Optimal (60m Base)** | **55.0%** | **0.0%** | **45.0%** | **0.0%** | **5.16%** | **9.60%** | **PASSES IPS** (5%–10% Pilot Only) |
| **5. Shared Rate Shock (4.69% Hurdle)** | 70.0% | 0.0% | 30.0% | 0.0% | 4.70% | 6.43% | **PASSES IPS** (+15 pp SGOV; MAR \$184.10) |

---

## Quickstart (Stranger Standard — Runs Offline or with Purdue GenAI Key)

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Enable Live Purdue GenAI Studio API
# Copy .env.example to .env and paste your GENAI_API_KEY (never committed to Git).
# Without .env, the system automatically uses the Admissible Manual Protocol fallback.

# 3. Launch the Integrated Web Application
streamlit run app.py

# 4. Run CLI Verification & Regenerate visible_output.json (<0.3s)
python verify_capstone.py

# 5. Run Full Unit, Integration & Walk-Forward Holdout Test Suite (20 tests)
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## Streamlined 3-Module × 4-Tab Architecture & Reuse Disclosure

- **Module 1 (`app.py` — Reserve Mandate × MAR Bridge):** 4 tabs covering (1) Allocation Chart, OLS `PEJ` Hedging Studio (`0.99` Beta, `-41.0%` vol cut) & Pilot Trade Blotter (`5.145%` net pilot return clearing `5.03%` on both gross & net bases), (2) 600-Portfolio Markowitz Frontier & 500-Path Reserve Monte Carlo, (3) 9-Rule IPS Audit, Zero-Leakage Walk-Forward Holdout (`2021–2024` train → `2024–2026` unseen test) & Crisis Replay, and (4) SHA-256 Provenance, 4×4 Correlation Heatmap & Exports.
- **Module 2 (`pages/1_Corporate_Valuation_and_GenAI.py` — Marriott DCF & AI Guard):** Directly imports Project 1's `dcf.py` (`$139.53/sh` FCFF DCF at a market-weighted `9.09%` WACC), repaired `proforma_mar.py` (fixing Project 1's `$64.61/sh` double-haircut bug -> **`$173.95/sh`** FCFE floor, `0.0000` BS gap), and `comps.py` (`HLT, WH, H`) with P/E and EV/EBITDA cross-checks, plus Purdue GenAI Studio (`genai_extractor.py`).
- **Module 3 (`pages/2_Governance_and_Validation.py` — 400-Pt Governance & Audit):** Displays the Edition A→B Reuse & Repair Ledger, Cross-Component Contradiction proof, 400-Point Rubric Map, and live `.env` secret-safety validator.
