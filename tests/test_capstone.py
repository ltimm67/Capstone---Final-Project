"""Unit & Cross-Component Integration Test Suite for Capstone System."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from corporate_engine import (
    calculate_fcff_dcf,
    run_legacy_unrepaired_proforma_summary,
    run_marriott_proforma,
    run_synthetic_dcf_training_check,
    run_peer_comps,
)
from wacc import build_wacc
from genai_extractor import validate_and_guard_ai_output
from integration_engine import (
    run_cross_component_contradiction_test,
    run_integrated_system,
    run_walk_forward_holdout_test,
)


class CapstoneSystemTests(unittest.TestCase):
    def test_01_synthetic_lab05_known_answer(self):
        res = run_synthetic_dcf_training_check()
        self.assertAlmostEqual(res["value_per_share"], 27.4974, places=3)

    def test_02_marriott_fcff_dcf_anchor(self):
        res = calculate_fcff_dcf()
        self.assertAlmostEqual(res["value_per_share"], 139.5294, places=3)

    def test_02b_fcff_uses_market_weighted_wacc(self):
        wacc = build_wacc()
        self.assertAlmostEqual(wacc["equity_weight"] + wacc["debt_weight"], 1.0, places=9)
        self.assertGreater(wacc["cost_of_equity"], wacc["after_tax_cost_of_debt"])
        self.assertAlmostEqual(
            wacc["wacc"],
            wacc["equity_weight"] * wacc["cost_of_equity"] + wacc["debt_weight"] * wacc["after_tax_cost_of_debt"],
            places=10,
        )

    def test_02c_peer_comps_include_ev_ebitda_cross_check(self):
        comps = run_peer_comps()
        self.assertGreater(comps["median_ev_ebitda"], 0.0)
        self.assertGreater(comps["implied_ev_value_per_share"], 0.0)

    def test_03_project1_proforma_repair_and_balance_sheet_tieout(self):
        legacy = run_legacy_unrepaired_proforma_summary()
        repaired = run_marriott_proforma()
        self.assertAlmostEqual(legacy["legacy_value_per_share"], 64.61, places=1)
        self.assertAlmostEqual(repaired["value_per_share"], 173.95, places=1)
        for c in repaired["checks"]:
            self.assertAlmostEqual(c["gap"], 0.0, places=5)
            self.assertTrue(c["cash_ok"])

    def test_04_proforma_break_diagnostic_fails_loudly(self):
        with self.assertRaises(AssertionError):
            run_marriott_proforma(break_test=True)

    def test_05_genai_guard_catches_contamination_and_date_mixing(self):
        contaminated_raw = {
            "fy2025_10k_debt_m": 16900.0,
            "margin_denominator_used": "gross_revenue",
            "revpar_growth_shock_pp": -0.020,
            "net_fee_margin_haircut_pp": -0.045,
            "wacc_spread_shock_bps": 85,
            "primary_risk_drivers": ["Regional headwinds"],
            "recommended_hedge_focus": "Short leisure beta",
        }
        guarded = validate_and_guard_ai_output(contaminated_raw)
        self.assertGreaterEqual(guarded["interventions_count"], 2)
        self.assertEqual(guarded["guarded_shocks"]["fy2025_10k_debt_m"], 16211.0)
        self.assertEqual(guarded["guarded_shocks"]["margin_denominator_used"], "net_fee_pool")
        self.assertEqual(guarded["guarded_shocks"]["net_fee_margin_haircut_pp"], -0.015)

    def test_06_cross_component_contradiction_test(self):
        res = run_cross_component_contradiction_test()
        self.assertTrue(res["contradiction_detected"])
        self.assertGreaterEqual(res["siloed_mar_weight"], 0.07)
        self.assertLessEqual(res["siloed_mar_weight"], 0.08)
        self.assertEqual(res["integrated_mar_weight_at_335_50"], 0.0)
        self.assertGreater(res["integrated_mar_weight_on_160_pullback"], 0.0)

    def test_07_shared_rate_bridge_moves_both_engines(self):
        base = run_integrated_system(hurdle=0.0503, prefer_live_genai=False)
        lower_rate = run_integrated_system(hurdle=0.0469, prefer_live_genai=False)
        self.assertGreater(
            lower_rate["corporate"]["proforma_base"]["value_per_share"],
            base["corporate"]["proforma_base"]["value_per_share"],
        )
        self.assertGreater(
            lower_rate["portfolio"]["optimal_weights"]["SGOV"],
            base["portfolio"]["optimal_weights"]["SGOV"],
        )

    def test_08_hedging_analytics_positive_beta_and_vol_reduction(self):
        base = run_integrated_system(prefer_live_genai=False)
        h = base["portfolio"]["hedge_analytics"]
        self.assertGreater(h["pej_hedge"]["ols_beta"], 0.90)
        self.assertGreater(h["rxi_hedge"]["ols_beta"], 0.80)
        self.assertGreater(h["pej_hedge"]["vol_reduction_pct"], 0.35)

    def test_09_out_of_sample_holdout_no_leakage(self):
        holdout = run_walk_forward_holdout_test()
        self.assertIn("2024-11-01", holdout["holdout_period"])
        # Train window (2021-10..2024-10) cannot clear the 5.03% hurdle -> hurdle is stepped down on TRAIN data only.
        self.assertTrue(holdout["train_window_had_2022_bear_infeasibility"])
        self.assertLess(holdout["train_hurdle_actually_used"], 0.0503)
        # Honest finding: frozen train-only rule does NOT clear 5.03% on unseen data -> supports pilot-only verdict.
        self.assertLess(holdout["holdout_integrated_optimal"]["annualized_return"], 0.0503)
        self.assertLess(holdout["holdout_integrated_optimal"]["annualized_volatility"], 0.12)


if __name__ == "__main__":
    unittest.main()
