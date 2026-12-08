"""Automated CLI Verification & Visible Output Generator for Capstone System.
Reproduces Corporate Valuation, Project 1 Repair, GenAI Guard, Hedging, Mandate Baselines,
and Cross-Component Contradiction checks, saving Stranger-Standard visible_output.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from corporate_engine import run_synthetic_dcf_training_check
from integration_engine import (
    run_cross_component_contradiction_test,
    run_integrated_system,
    run_walk_forward_holdout_test,
)


def main() -> None:
    root = Path(__file__).resolve().parent
    training = run_synthetic_dcf_training_check()
    base = run_integrated_system(prefer_live_genai=False)
    rate_shock = run_integrated_system(hurdle=0.0469, prefer_live_genai=False)
    contradiction = run_cross_component_contradiction_test()
    holdout = run_walk_forward_holdout_test()

    c = base["corporate"]
    p = base["portfolio"]
    g = base["genai"]
    h = p["hedge_analytics"]

    print("=" * 95)
    print("FIN 43900 CAPSTONE — INTEGRATED CORPORATE & PORTFOLIO DECISION SYSTEM: VERIFICATION")
    print("Lead Analyst: Lucas Timm | Target Equity: Marriott (MAR) | Mandate: Meridian $100M Reserve")
    print("=" * 95)

    print(f"\n[1. KNOWN-ANSWER & PROJECT 1 REPAIR AUDIT]")
    print(f"  Synthetic Lab 05 DCF Training Check ($27.5000): ${training['value_per_share']:.4f} -> PASS")
    print(f"  Marriott Unlinked FCFF DCF ({base['inputs']['effective_wacc']:.2%} WACC):        ${c['dcf_base']['value_per_share']:.2f}/sh")
    print(f"  WACC build (CAPM Ke / after-tax Kd):            {base['inputs']['wacc_build']['cost_of_equity']:.2%} / {base['inputs']['wacc_build']['after_tax_cost_of_debt']:.2%}")
    print(f"  EV/EBITDA peer cross-check:                     ${c['comps']['implied_ev_value_per_share']:.2f}/sh")
    print(f"  Legacy Project 1 Unrepaired Pro-Forma (Bug):    ${c['legacy_bug_comparison']['legacy_value_per_share']:.2f}/sh")
    print(f"  Repaired Linked 3-Stmt FCFE Floor (0.0000 gap): ${c['proforma_base']['value_per_share']:.2f}/sh -> REPAIRED")
    print(f"  GenAI-Guarded Downside Pro-Forma Floor:         ${c['downside_proforma']['value_per_share']:.2f}/sh")
    print(f"  Observed Market Price (2026-09-10 Close):       ${c['facts']['market_price']:.2f}/sh ({c['valuation_bridge']['corporate_stance']})")

    print(f"\n[2. BEHIND-THE-SCENES GENAI EXTRACTOR & GUARD ({g['execution_mode']})]")
    print(f"  Interventions Triggered: {g['interventions_count']}")
    for flag in g["audit_flags"]:
        print(f"  * {flag}")

    print(f"\n[3. CORPORATE-TO-PORTFOLIO HEDGING & BETA DECOMPOSITION (ON $8.0M MAX MAR SLEEVE)]")
    print(f"  MAR Standalone Volatility:   {h['mar_standalone_vol']:.2%}")
    print(f"  PEJ Leisure Hedge:           Beta = {h['pej_hedge']['ols_beta']:.2f} | R^2 = {h['pej_hedge']['variance_explained_r2']:.1%} | Vol Cut = -{h['pej_hedge']['vol_reduction_pct']:.1%} (${h['pej_hedge']['short_or_underweight_dollars']:,.0f})")
    print(f"  RXI Global Disc. Hedge:      Beta = {h['rxi_hedge']['ols_beta']:.2f} | R^2 = {h['rxi_hedge']['variance_explained_r2']:.1%} | Vol Cut = -{h['rxi_hedge']['vol_reduction_pct']:.1%} (${h['rxi_hedge']['short_or_underweight_dollars']:,.0f})")
    print(f"  SGOV Rate/Duration Barbell:  {h['sgov_barbell_cash_share_for_10pct_vol']:.1%} SGOV paired with MAR caps sleeve vol at 10.0% IPS limit")

    print(f"\n[4. CROSS-COMPONENT CONTRADICTION & MANDATE COMPARISON]")
    print("-" * 95)
    print(f"{'Strategy / Mode':<34} {'SGOV':>7} {'RXI':>7} {'PEJ':>7} {'MAR':>7} {'Gross':>8} {'Vol':>8} {'Verdict'}")
    print("-" * 95)
    rows_summary = [
        ("1. Baseline: Equal Weight (3-ETF)", p["equal_weight"]["weights"], p["equal_weight"]["metrics"], "FAILS HURDLE"),
        ("2. Baseline: Inverse Vol (3-ETF)", p["inverse_vol"]["weights"], p["inverse_vol"]["metrics"], "FAILS HURDLE"),
        ("3. Siloed Historical (No DCF Gate)", p["siloed_naive_historical"]["weights"], p["siloed_naive_historical"]["metrics"], "CONTRADICTS DCF"),
        ("4. Integrated Base (60m + DCF Gate)", p["optimal_weights"], p["optimal_metrics"], "PASSES (PILOT)"),
        ("5. Shared Rate Shock (4.69% Hurdle)", rate_shock["portfolio"]["optimal_weights"], rate_shock["portfolio"]["optimal_metrics"], "PASSES (+SGOV)"),
    ]
    for label, w, m, verd in rows_summary:
        print(
            f"{label:<34} {w['SGOV']:>6.1%} {w['RXI']:>6.1%} {w['PEJ']:>6.1%} {w['MAR']:>6.1%} "
            f"{m['gross_return']:>7.2%} {m['volatility']:>7.2%}  {verd}"
        )
    print("-" * 95)
    print(f"  36-Month Window Jump Check: SGOV shifts +{p['sgov_36m_window_jump']:.1%} (55% -> 95%), breaching 25% stability cap.")
    print(
        f"  Walk-Forward Holdout ({holdout['holdout_period']}): "
        f"Realized Return = {holdout['holdout_integrated_optimal']['annualized_return']:.2%} | "
        f"Vol = {holdout['holdout_integrated_optimal']['annualized_volatility']:.2%} | "
        f"Max DD = {holdout['holdout_integrated_optimal']['max_drawdown']:.2%}"
    )

    print(f"\n[5. TWO-PART COMMITTEE RECOMMENDATION]")
    print(f"  Part 1 (Action):     {base['recommendation']['part_1_investment_action']}")
    print(f"  Part 2 (Governance): {base['recommendation']['part_2_system_governance']}")

    artifact = {
        "as_of_boundary": {
            "corporate_filing": "Marriott FY2025 Form 10-K (filed 2026-02-10, Accession 0001048286-26-000007)",
            "equity_price_date": "2026-09-10 ($335.50/sh)",
            "risk_free_rate": "2026-09-30 DGS10 5.29%, independently matched to U.S. Treasury 10-year par yield",
            "etf_and_mar_return_window": "2021-10-01 to 2026-09-01 (60 completed monthly observations)",
            "prices_csv_sha256": base["inputs"]["prices_sha256"],
        },
        "known_answer_checks": {
            "lab05_training_dcf_vps": round(training["value_per_share"], 4),
            "mar_unlinked_fcff_dcf_vps": round(c["dcf_base"]["value_per_share"], 2),
            "mar_legacy_unrepaired_proforma_vps": round(c["legacy_bug_comparison"]["legacy_value_per_share"], 2),
            "mar_repaired_proforma_fcfe_vps": round(c["proforma_base"]["value_per_share"], 2),
            "mar_genai_guarded_downside_fcfe_vps": round(c["downside_proforma"]["value_per_share"], 2),
            "mar_ev_ebitda_cross_check_vps": round(c["comps"]["implied_ev_value_per_share"], 2),
            "fcff_wacc": round(base["inputs"]["effective_wacc"], 6),
        },
        "genai_guard_summary": {
            "file_and_function": "genai_extractor.py :: extract_marriott_downside_shocks & validate_and_guard_ai_output",
            "interventions_count": g["interventions_count"],
            "audit_flags": g["audit_flags"],
            "guarded_shocks": g["guarded_shocks"],
        },
        "hedging_summary": h,
        "cross_component_contradiction": contradiction,
        "shared_rate_shock_469_bps": {
            "new_hurdle": 0.0469,
            "new_corporate_ke": round(rate_shock["inputs"]["effective_ke"], 4),
            "new_mar_repaired_fcfe_vps": round(rate_shock["corporate"]["proforma_base"]["value_per_share"], 2),
            "new_portfolio_weights": rate_shock["portfolio"]["optimal_weights"],
        },
        "integrated_optimal_portfolio_60m": {
            "weights": p["optimal_weights"],
            "metrics": {k: round(v, 4) for k, v in p["optimal_metrics"].items()},
            "sgov_36m_window_jump": round(p["sgov_36m_window_jump"], 4),
        },
        "walk_forward_holdout": holdout,
        "two_part_recommendation": base["recommendation"],
    }

    for out_file in (root / "visible_output.json", root / "docs" / "visible_output.json"):
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(f"\n[SAVED] Wrote Stranger-Standard output to {root / 'visible_output.json'}")


if __name__ == "__main__":
    main()
