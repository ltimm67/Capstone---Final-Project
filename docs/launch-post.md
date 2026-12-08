# Why Siloed Portfolio Optimizers Buy Overvalued Stocks — And How Joining Corporate DCF with Mandate Governance Fixed Ours

> **Mandatory AI & Authorship Statements:**  
> 1. **AI Assistance Disclosure:** I used **Google Antigravity (Gemini / Claude)** for module integration, test scaffolding, and UI layout, and embedded **Purdue RCAC GenAI Studio (`llama3.1`)** behind the scenes (`genai_extractor.py`) to extract structured downside stress shocks from SEC Form 10-K prose behind a deterministic validation guard. All financial modeling repairs, valuation assumptions, hedging designs, and final committee decisions are my own.  
> 2. **Educational Scope Disclaimer:** Built for academic evaluation in **FIN 43900 (Purdue University)**; educational decision support only, not individualized investment advice.

---

In institutional finance, corporate equity analysts and multi-asset portfolio managers frequently sit on different floors—and run completely incompatible math.

On one floor, a fundamental equity analyst builds a discounted cash flow (DCF) and linked three-statement pro-forma model from SEC Form 10-K filings, asking: *What are the business's normalized cash flows actually worth per share?* On another floor, a quantitative portfolio allocator feeds five years of monthly price returns into a mean-variance optimizer, asking: *Which asset mix clears our foundation's 5.03% return hurdle with the lowest historical volatility?*

For my **FIN 43900 Capstone**, I joined both halves of my semester's work—a corporate valuation of **Marriott International (`MAR`)** and an institutional portfolio engine for the **Meridian Foundation's \$100M Reserve Mandate (`SGOV`, `RXI`, `PEJ`)**—into one unified Python decision system. Putting the two models inside the same codebase immediately exposed a dangerous contradiction that neither model could see alone.

### 1. The Cross-Component Contradiction: Momentum Blindness vs. Fundamental Value

Over our 60-month sample (`October 2021` to `September 2026`), Marriott enjoyed a powerful post-pandemic travel recovery, compounding at roughly **20.1% annualized** with **26.1% volatility**. When I allowed our portfolio optimizer to evaluate `MAR` alongside Treasury bills (`SGOV`), global consumer discretionary (`RXI`), and U.S. leisure (`PEJ`) using historical returns alone, the optimizer jumped at the apparent free lunch: it allocated **`7.0%` (\$7.0M)**—nearly the entire **8.0% IPS single-issuer cap**—to `MAR` paired with `90.0% SGOV` and `3.0% PEJ`, claiming the reserve could clear its `5.03%` hurdle at just `2.44%` volatility.

Our corporate-finance module told the exact opposite story. At **`$335.50/share`**, Marriott trades at ~35x GAAP earnings and demands sustained >20% free-cash-flow growth in a reverse DCF. Even after repairing an earlier Project 1 pro-forma bug—where applying a 48% gross-margin haircut on top of already-netted `$5,050M` contract fees had artificially depressed equity value to `$64.61/share`—Marriott's audited `$5,615M` net fee pool (`$26,186M` gross revenue less `$19,139M` pass-through reimbursed hotel payroll and `$1,432M` owned/leased costs) supports a linked 3-statement FCFE floor of **`$173.95/share`** (`$139.53/share` on unlinked FCFF at a market-weighted `9.09%` WACC).

Buying a stock at `$335.50` when its fundamental cash-flow floor is `$173.95` embeds a **92.9% valuation premium**—implying a **-10.90% annualized 5-year forward return** if multiples revert toward intrinsic value. Once we wired the corporate valuation bridge directly into the portfolio optimizer's expected-return vector, `MAR`'s allocation dropped from **`7.0%` to `0.0%` (`WATCH / DEFER`)**.

### 2. Using Generative AI Behind the Scenes—Never Unchecked

Quantitative code excels at matrix algebra and balance-sheet tie-outs (`Assets - Liabilities - Equity = 0.0000`), but deterministic Python cannot read qualitative geopolitical disclosures in an SEC filing. Rather than bolting on an unverified chatbot, I embedded **Purdue GenAI Studio (`llama3.1`)** *behind the scenes* (`genai_extractor.py`) to read Marriott's 2025 Form 10-K Risk Factors and Q2 2026 earnings release—translating qualitative headwinds (`-0.5%` international RevPAR contraction from Middle East disruptions and `$16.2B+` debt refinancing risk) into structured JSON downside shocks.

Crucially, the LLM never touches valuation math directly. Every AI payload passes through a deterministic Python guard (`validate_and_guard_ai_output`), which caught two classic financial LLM errors on our baseline run:
1. **Period Mixing:** The LLM cited `$16,900M` (from the Q2 2026 earnings release) inside the `fy2025_10k_debt_m` field instead of the audited FY2025 10-K balance (`$16,211M`).
2. **Pass-Through Denominator Contamination:** The LLM proposed a `-4.50 percentage point` margin shock against GAAP gross revenue (`$26,186M`). Because 73% of Marriott's GAAP revenue consists of zero-margin pass-through property payroll reimbursed by hotel owners, an unscaled `-450 bps` shock would wipe out over a fifth of Marriott's fee profit overnight. Our guard normalized the denominator to `net_fee_pool` and bounded the haircut at `-150 bps`, establishing a disciplined **`$124.48/share`** downside stress floor.

### 3. Hedging Cyclical Beta Inside a Long-Only Mandate

We also asked: *If Marriott pulls back below our `$220.00` entry trigger, how should the committee hedge it?* Regressing `MAR` against our reserve ETFs revealed an **OLS Beta of `0.99`** ($R^2 = 65.2\%$) against **`PEJ`** (U.S. Leisure & Entertainment ETF). Because Meridian's IPS enforces a strict long-only rule, hedging an `$8.0M` `MAR` position requires displacing **`$7.96M` of `PEJ`** dollar-for-dollar—cutting `MAR`'s standalone risk by **41.0%** while isolating its asset-light franchise royalty moat—paired with a **`61.7% SGOV`** Treasury barbell to buffer DCF rate-duration risk.

### Final Takeaway

Our two-part recommendation to the committee is clear: **deploy a bounded 5%–10% (\$5M–\$10M) reserve pilot (`55% SGOV / 45% PEJ / 0% MAR`)**, keep `MAR` on watchlist until pullback `<= $220`, and **approve the integrated system with revision**—using it today as a valuation gate and contradiction detector while deferring full `$100M` automation until covariance shrinkage cures our `+40 pp` 36-month lookback jump. AI accelerated the engineering, deterministic guards caught the hallucinations, and human financial judgment owns the decision.
