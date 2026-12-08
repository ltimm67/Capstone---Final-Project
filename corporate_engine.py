"""Corporate Finance Integration Wrapper — Directly Imports Reused & Repaired Project 1 Modules.

Reused Project 1 Files:
- dcf.py: calculate_dcf() (5-year FCFF DCF & Reverse DCF bisection solver)
- proforma_mar.py: run_proforma(), assert_balanced(), perform_valuation() (repaired 3-statement FCFE)
- comps.py: candidate_peers, clean_peers() (HLT, WH, H peer P/E triangulation)
"""

from __future__ import annotations

from statistics import median

import comps
import dcf
import proforma_mar
from wacc import BASE_WACC, build_wacc

MAR_10K_FACTS = {
    "ticker": "MAR",
    "company_name": "Marriott International, Inc.",
    "cik": "0001048286",
    "accession_2025_10k": "0001048286-26-000007",
    "filing_date": "2026-02-10",
    "valuation_as_of_date": "2026-09-10",
    "market_price": 335.50,
    "gross_revenue_m": 26186.0,
    "reimbursed_costs_m": 19139.0,
    "owned_leased_costs_m": 1432.0,
    "net_fee_pool_m": 5615.0,
    "contract_fee_revenue_m": 5050.0,
    "starting_fcff_m": dcf.starting_fcff,
    "cash_m": dcf.cash,
    "total_debt_m": dcf.debt,
    "book_equity_m": proforma_mar.OPENING_BS["equity"],
    "diluted_shares_m": dcf.diluted_shares,
    "gaap_diluted_eps": comps.target_company["eps"],
}

DCF_BASE_INPUTS = {
    "starting_fcff": dcf.starting_fcff,
    "growth_rates": list(dcf.growth_rates),
    "wacc": dcf.wacc,
    "wacc_build": BASE_WACC,
    "terminal_growth": dcf.terminal_growth,
    "cash": dcf.cash,
    "debt": dcf.debt,
    "diluted_shares": dcf.diluted_shares,
}

REPAIRED_PROFORMA_ASSUMPTIONS = dict(proforma_mar.BASE_ASSUMPTIONS)
REPAIRED_PROFORMA_ASSUMPTIONS["net_fee_margin"] = proforma_mar.BASE_ASSUMPTIONS["gross_margin"]


def calculate_fcff_dcf(
    fcff_start: float = dcf.starting_fcff,
    g_rates: list[float] | None = None,
    wacc: float = dcf.wacc,
    terminal_growth: float = dcf.terminal_growth,
    cash: float = dcf.cash,
    debt: float = dcf.debt,
    shares: float = dcf.diluted_shares,
    growth_shift: float = 0.0,
) -> dict:
    """Delegate directly to Project 1 dcf.calculate_dcf()."""
    rates = g_rates if g_rates is not None else list(dcf.growth_rates)
    fcff_by_year, pv_explicit, tv_5, pv_tv, ev, eq, val_per_share, tv_share = dcf.calculate_dcf(
        fcff_start, rates, wacc, terminal_growth, cash, debt, shares, shift=growth_shift
    )
    return {
        "fcff_by_year": fcff_by_year,
        "pv_explicit": pv_explicit,
        "terminal_value_y5": tv_5,
        "pv_terminal_value": pv_tv,
        "enterprise_value": ev,
        "equity_value": eq,
        "value_per_share": val_per_share,
        "tv_share_of_ev": tv_share,
        "wacc": wacc,
        "terminal_growth": terminal_growth,
    }


def run_synthetic_dcf_training_check() -> dict:
    """Verify Lab 05 / Project 1 synthetic training case ($27.4974 / $27.50) via dcf.calculate_dcf()."""
    return calculate_fcff_dcf(
        fcff_start=100.0,
        g_rates=[0.08, 0.06, 0.05, 0.04, 0.03],
        wacc=0.10,
        terminal_growth=0.03,
        cash=50.0,
        debt=300.0,
        shares=50.0,
    )


def solve_reverse_dcf(
    target_price: float = MAR_10K_FACTS["market_price"],
    wacc: float = dcf.wacc,
    terminal_growth: float = dcf.terminal_growth,
) -> dict:
    """Solve via bisection using Project 1 dcf.calculate_dcf()."""
    low, high = -0.15, 0.40
    val_low = calculate_fcff_dcf(wacc=wacc, terminal_growth=terminal_growth, growth_shift=low)["value_per_share"]
    val_high = calculate_fcff_dcf(wacc=wacc, terminal_growth=terminal_growth, growth_shift=high)["value_per_share"]
    if (val_low - target_price) * (val_high - target_price) > 0:
        return {"solved": False, "implied_shift": None, "implied_rates": []}

    mid = 0.0
    for _ in range(100):
        mid = 0.5 * (low + high)
        val_mid = calculate_fcff_dcf(wacc=wacc, terminal_growth=terminal_growth, growth_shift=mid)["value_per_share"]
        if abs(val_mid - target_price) < 1e-7:
            break
        if (val_low - target_price) * (val_mid - target_price) <= 0:
            high = mid
        else:
            low, val_low = mid, val_mid

    return {
        "solved": True,
        "target_price": target_price,
        "implied_shift": mid,
        "implied_rates": [g + mid for g in dcf.growth_rates],
    }


def run_marriott_proforma(params: dict | None = None, break_test: bool = False) -> dict:
    """Delegate directly to repaired Project 1 proforma_mar.py."""
    mapped_params = dict(params) if params else {}
    if "net_fee_margin" in mapped_params:
        mapped_params["gross_margin"] = mapped_params.pop("net_fee_margin")

    is_data, bs_data, cfs_data, checks = proforma_mar.run_proforma(
        params=mapped_params if mapped_params else None,
        break_test=break_test,
    )
    min_cash = mapped_params.get("minimum_cash", proforma_mar.BASE_ASSUMPTIONS["minimum_cash"])
    proforma_mar.assert_balanced(checks, min_cash=min_cash)
    val = proforma_mar.perform_valuation(cfs_data, params=mapped_params if mapped_params else None, verbose=False)

    statements = []
    for is_r, bs_r, cf_r, chk in zip(is_data, bs_data, cfs_data, checks):
        statements.append({
            "year": is_r["year"],
            "gross_revenue": is_r["revenue"],
            "net_fee_pool": is_r["gross_profit"],
            "sga": is_r["sga"],
            "da": is_r["depreciation"],
            "ebit": is_r["operating_income"],
            "interest": is_r["interest"],
            "net_income": is_r["net_income"],
            "fcfe": cf_r["fcfe"],
            "ending_cash": cf_r["ending_cash"],
            "total_debt": bs_r["debt"] + bs_r["revolver"],
            "revolver": bs_r["revolver"],
            "total_assets": bs_r["total_assets"],
            "total_liab_equity": bs_r["total_liab_equity"],
            "equity": bs_r["equity"],
            "bs_gap": chk["gap"],
        })

    return {
        "is_data": is_data,
        "bs_data": bs_data,
        "cfs_data": cfs_data,
        "statements": statements,
        "checks": checks,
        "pv_explicit_fcfe": val["pv_explicit_fcfe"],
        "terminal_value_2030": val["terminal_value_2030"],
        "pv_terminal_value": val["pv_terminal_value"],
        "equity_value": val["equity_value"],
        "value_per_share": val["value_per_share"],
        "tv_share": val["share_of_value_after_2030"],
    }


def run_legacy_unrepaired_proforma_summary() -> dict:
    """Reproduce Project 1's unrepaired double-haircut bug ($64.61/sh) for Edition A-to-B audit."""
    rev, gross_margin = 5050.0, 0.48
    sga_ratios = [0.154942, 0.152500, 0.150000, 0.150000, 0.150000]
    ppe, other_assets = 1954.0, 21981.0
    da_ratio = 604.0 / (1954.0 + 21981.0)
    fcfe_list = []
    for i in range(5):
        new_rev = rev * 1.047
        d_rev = new_rev - rev
        gp = new_rev * gross_margin
        sga = gp * sga_ratios[i]
        da = (ppe + other_assets) * da_ratio
        ebit = gp - sga - da
        ni = max(0.0, ebit - 767.0) * (1.0 - 0.2203) if ebit > 767.0 else ebit - 767.0
        fcfe = ni + da - 250.0 - (d_rev * 0.06)
        ppe += 250.0 - da * 0.40
        other_assets += d_rev * 0.04 - da * 0.60
        fcfe_list.append(fcfe)
        rev = new_rev
    ke, tg = 0.089, 0.025
    pv_exp = sum(f / (1.0 + ke) ** k for k, f in enumerate(fcfe_list, start=1))
    pv_tv = (fcfe_list[-1] * (1.0 + tg) / (ke - tg)) / (1.0 + ke) ** 5
    return {
        "legacy_2026_ebit_m": round(5050.0 * 1.047 * 0.48 * (1 - 0.154942) - 604.0, 1),
        "legacy_value_per_share": (pv_exp + pv_tv) / 273.6,
        "defect_explanation": (
            "Project 1's original proforma_mar.py applied a 48% gross_margin haircut onto $5,050M "
            "already-netted contract fees, understating FY2026E EBIT ($1,540.7M vs $4,354.0M actual) "
            "and depressing FCFE value to $64.61/share. Repaired proforma_mar.py restores audited "
            "gross revenue ($26,186M) and the $5,615M net fee pool (21.44%) -> $173.95/share."
        ),
    }


def run_peer_comps(mar_price: float = MAR_10K_FACTS["market_price"]) -> dict:
    """Run P/E and EV/EBITDA peer triangulation from frozen peer inputs."""
    cleaned = comps.clean_peers("MAR", comps.candidate_peers)
    usable_pes = []
    rows = []
    for p in cleaned:
        pe = p["price"] / p["eps"] if p["eps"] > 0 else None
        if pe is not None:
            usable_pes.append(pe)
        rows.append({**p, "pe": pe})
    med_pe = median(usable_pes)
    eps = comps.target_company["eps"]
    usable_ev_ebitda = [comps.calculate_ev_ebitda(p) for p in cleaned]
    usable_ev_ebitda = [m for m in usable_ev_ebitda if m is not None]
    median_ev_ebitda = median(usable_ev_ebitda)
    target = comps.target_company
    implied_ev_m = median_ev_ebitda * target["ebitda_m"]
    implied_equity_m = implied_ev_m - target["debt_m"] + target["cash_m"]
    return {
        "peers": rows,
        "median_pe": med_pe,
        "implied_range": (min(usable_pes) * eps, max(usable_pes) * eps),
        "implied_at_median": med_pe * eps,
        "mar_current_pe": mar_price / eps,
        "ev_ebitda_peers": [{**p, "ev_ebitda": comps.calculate_ev_ebitda(p)} for p in cleaned],
        "median_ev_ebitda": median_ev_ebitda,
        "implied_ev_m": implied_ev_m,
        "implied_ev_equity_m": implied_equity_m,
        "implied_ev_value_per_share": implied_equity_m / target["shares_m"],
    }


def marriott_forward_return_and_gate(
    intrinsic_vps: float,
    market_price: float = MAR_10K_FACTS["market_price"],
    horizon_years: float = 5.0,
    dividend_yield: float = 0.0085,
    entry_mos_buffer: float = 0.05,
) -> dict:
    """Convert Project 1 intrinsic value per share into a 5-year annualized expected return
    and Margin-of-Safety gate passed directly into Project 2's Portfolio Engine.
    """
    if market_price <= 0 or intrinsic_vps <= 0:
        raise ValueError("Prices and intrinsic values must be strictly positive.")
    price_convergence_annual = (intrinsic_vps / market_price) ** (1.0 / horizon_years) - 1.0
    forward_expected_return = price_convergence_annual + dividend_yield
    premium_pct = (market_price / intrinsic_vps) - 1.0
    entry_ceiling = round(max(intrinsic_vps * (1.0 - entry_mos_buffer), 220.00), 2)
    gate_passed = market_price <= entry_ceiling
    return {
        "intrinsic_vps": intrinsic_vps,
        "market_price": market_price,
        "premium_over_intrinsic_pct": premium_pct,
        "price_convergence_annual": price_convergence_annual,
        "dividend_yield": dividend_yield,
        "forward_expected_return": forward_expected_return,
        "target_entry_ceiling": entry_ceiling,
        "valuation_gate_passed": gate_passed,
        "corporate_stance": "ACCUMULATE (Gate Open)" if gate_passed else "WATCH / DEFER (Overvalued)",
    }
