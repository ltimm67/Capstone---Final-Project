# Video Recording Notes (Creator Guide)

Use this as a fact-checking outline while recording. Speak naturally in your own words. It is not a transcript and does not replace the corrected transcript files required after upload.

## Required opening in every video

1. State that Google Antigravity (Gemini / Claude) helped with integration, tests, and layout, and Purdue RCAC GenAI Studio (`llama3.1`) is embedded to parse filing risk text behind a deterministic guard.
2. State that the analysis and decision are yours and that this is educational decision support, not investment advice.

## Video 1 — How I built it with AI (target 4–5 minutes; maximum 6)

1. State the decision question: whether a $100M reserve mandate should own MAR and whether the committee should approve the system.
2. Explain reuse: Project 1 supplied the DCF, pro forma, and comps; Project 2 supplied the reserve portfolio and controls.
3. Show `genai_extractor.py` and explain what AI does: reads unstructured 10-K risk language and proposes structured downside shocks.
4. Show the guard correcting wrong-period debt, percentage scaling, and pass-through revenue contamination.
5. Explain that AI did not make the recommendation; deterministic finance code and your committee rules did.

## Video 2 — Technical overview (target 7–8 minutes; maximum 10)

1. Open the app and show the three modules.
2. Corporate module: FCFF DCF is `$139.53/share` at a `9.09%` market-weighted WACC; linked FCFE floor is `$173.95/share`.
3. Explain the Project 1 repair: do not apply a gross margin haircut to already-netted contract fees.
4. Show P/E and EV/EBITDA as triangulation checks, not an averaged target.
5. Integration: valuation-derived MAR return replaces historical-only MAR return in the portfolio optimizer.
6. Show the contradiction: historical-only mode gives MAR `7.0%`; the valuation gate changes it to `0.0%` at `$335.50`.
7. Show the 20 tests, WACC source check, and Locked Changed-Input Record.
8. State the limitation honestly: the train-only holdout did not clear the 5.03% policy hurdle, supporting pilot-only use.

## Video 3 — Committee presentation (target 6–7 minutes; maximum 8)

1. Begin with the live running app on screen.
2. Give the two-part decision immediately: deploy the bounded `5%–10%` reserve pilot (`55% SGOV / 45% PEJ`) and watch/defer MAR at `$335.50`; approve the system with revision for decision use.
3. Explain why: MAR trades above the `$173.95` FCFE floor, so it is blocked despite strong historical returns.
4. State reversal triggers: MAR at or below `$220` with net room growth at least `3.5%`; pilot scaling only after stable allocation evidence; halt if 12-month volatility exceeds `12%` or SGOV falls below `20%`.
5. State what the system cannot establish: stable covariance through all regimes, intraday crisis correlations, and certain franchisee credit risks.
6. Close with the committee ask and the governance limitation: no unsupervised full-$100M execution until covariance shrinkage and quarterly XBRL refreshes are added.
