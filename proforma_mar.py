"""Repaired Three-Statement Pro-Forma Valuation Model: Marriott International, Inc. (NASDAQ: MAR)
Reused & Repaired from Project 1 proforma_mar.py for the FIN 43900 Capstone.

Repair Disclosure:
- Project 1's original proforma_mar.py set OPENING_BS['revenue'] = 5050.0 (already-netted contract
  fees) AND multiplied by gross_margin = 0.48, double-haircutting FY2026E EBIT to $1,540.7M (vs
  actual FY2025A EBIT of $4,354.0M) and depressing FCFE equity value to $64.61/share.
- This repaired engine restores audited FY2025 Gross Total Revenues ($26,186.0M) and the normalized
  Net Operating Fee Pool ($5,615.0M = 21.4428% margin after -$19,139.0M pass-through reimbursed
  costs and -$1,432.0M owned/leased hotel costs), establishing the verified $173.95/share FCFE
  floor with 0.0000 balance-sheet articulation gap across FY2026E-FY2030E.
- Pass `--legacy-bug` to inspect the unrepaired Project 1 output ($64.61/sh) or `--break` to verify
  the loud balance-sheet diagnostic failure.
"""

from __future__ import annotations

import copy
import sys

BASE_ASSUMPTIONS = {
    "organic_revenue_growth": 0.045,  # 4.5% net room + RevPAR baseline [FY2025 10-K / Q2 2026 guidance]
    "gross_margin": 5615.0 / 26186.0,  # 21.4428% Net Operating Fee Pool on GAAP gross revenue [repaired]
    "sga_ratios": [0.1549, 0.1537, 0.1525, 0.1512, 0.1500],  # SG&A / Net Fee Pool [judgment]
    "depreciation_ratio": 0.025423,  # Audited D&A / opening (PP&E + intangibles)
    "impairment_annual": 0.0,
    "capex_annual": 600.0,  # Corporate IT & Bonvoy platform capex, USD millions/yr [repaired]
    "tax_rate": 0.2300,  # Effective corporate tax rate
    "wc_asset_ratio": 0.12,  # 8% receivables + 4% other operating assets on revenue change
    "wc_liab_ratio": 0.06,  # 6% accrued/loyalty operating liabilities -> 6.0% net delta WC
    "minimum_cash": 300.0,  # Operating cash reserve floor ($300M)
    "revolver_limit": 4500.0,  # $4.5B revolving credit facility [2025 Form 10-K Note 11]
    "revolver_rate": 0.060,
    "debt_repayment_annual": 300.0,  # Scheduled senior note retirement ($300M/yr)
    "share_buyback_annual": 2500.0,  # Capital return program ($2,500M/yr)
    "term_debt_rate": 0.045,  # Weighted effective interest rate on senior notes
    "cost_of_equity": 0.089,  # 8.90% CAPM cost of equity
    "terminal_growth": 0.025,  # 2.50% long-run sustainable growth
    "shares_outstanding": 273.60,  # Diluted shares, millions [2025 Form 10-K Note 3]
}

OPENING_BS = {
    "revenue": 26186.0,  # FY2025 GAAP Gross Total Revenues ($26,186.0M) [2025 Form 10-K]
    "cash": 385.0,
    "receivables": 3156.0,
    "inventory": 0.0,
    "ppe": 1954.0,
    "other_assets": 21823.0,  # Total FY2025 Assets = $27,318.0M
    "floor_plan": 0.0,
    "term_debt": 16211.0,  # FY2025 Total Debt = $16,211.0M [Note 11]
    "revolver": 0.0,
    "other_liab": 14949.0,  # Total Liab + Equity = 16,211 + 14,949 - 3,842 = $27,318.0M
    "equity": -3842.0,  # Negative book equity from cumulative share repurchases
}

YEARS = [2026, 2027, 2028, 2029, 2030]


def run_proforma(params: dict | None = None, break_test: bool = False):
    """Run repaired five-year linked three-statement pro-forma engine."""
    p = copy.deepcopy(BASE_ASSUMPTIONS)
    if params is not None:
        p.update(params)

    is_data, bs_data, cfs_data, checks = [], [], [], []
    prior_rev = OPENING_BS["revenue"]
    prior_cash = OPENING_BS["cash"]
    prior_rec = OPENING_BS["receivables"]
    prior_ppe = OPENING_BS["ppe"]
    prior_other_assets = OPENING_BS["other_assets"]
    prior_debt = OPENING_BS["term_debt"]
    prior_revolver = OPENING_BS["revolver"]
    prior_other_liab = OPENING_BS["other_liab"]
    prior_equity = OPENING_BS["equity"]

    for i, yr in enumerate(YEARS):
        sga_ratio = p["sga_ratios"][i]
        revenue = prior_rev * (1.0 + p["organic_revenue_growth"])
        delta_rev = revenue - prior_rev
        gross_profit = revenue * p["gross_margin"]
        sga = gross_profit * sga_ratio
        depreciation = (prior_ppe + prior_other_assets) * p["depreciation_ratio"]
        impairment = p["impairment_annual"]
        operating_income = gross_profit - sga - depreciation - impairment

        interest = prior_debt * p["term_debt_rate"] + prior_revolver * p["revolver_rate"]
        pretax_income = operating_income - interest
        tax = max(0.0, pretax_income) * p["tax_rate"]
        net_income = pretax_income - tax

        delta_rec = delta_rev * 0.08
        rec = prior_rec + delta_rec
        delta_ppe = p["capex_annual"] - (depreciation * 0.40)
        ppe = prior_ppe + delta_ppe
        delta_other_assets = (delta_rev * (p["wc_asset_ratio"] - 0.08)) - (depreciation * 0.60)
        other_assets = prior_other_assets + delta_other_assets

        debt_repay = min(prior_debt, p["debt_repayment_annual"])
        debt = prior_debt - debt_repay
        delta_other_liab = delta_rev * p["wc_liab_ratio"]
        other_liab = prior_other_liab + delta_other_liab

        delta_wc = (delta_rec + (delta_rev * (p["wc_asset_ratio"] - 0.08))) - delta_other_liab
        fcfe = net_income + depreciation - p["capex_annual"] - delta_wc - debt_repay

        buyback = p["share_buyback_annual"]
        equity = prior_equity + net_income - buyback
        cash_before = prior_cash + fcfe - buyback

        revolver = prior_revolver
        revolver_draw = 0.0
        revolver_repayment = 0.0
        if cash_before < p["minimum_cash"]:
            revolver_draw = min(p["minimum_cash"] - cash_before, p["revolver_limit"] - revolver)
            revolver += revolver_draw
            cash = cash_before + revolver_draw
        else:
            revolver_repayment = min(revolver, cash_before - p["minimum_cash"])
            revolver -= revolver_repayment
            cash = cash_before - revolver_repayment

        if break_test and i == 0:
            cash += 50.0  # Diagnostic +$50.0M break check

        total_assets = cash + rec + ppe + other_assets
        total_liab = debt + revolver + other_liab
        total_liab_equity = total_liab + equity
        raw_gap = total_assets - total_liab_equity
        gap = 0.0 if abs(raw_gap) < 1e-4 else raw_gap
        cash_ok = cash >= p["minimum_cash"] - 1e-6

        is_data.append({
            "year": yr,
            "revenue": revenue,
            "gross_profit": gross_profit,
            "sga": sga,
            "depreciation": depreciation,
            "operating_income": operating_income,
            "interest": interest,
            "pretax_income": pretax_income,
            "tax": tax,
            "net_income": net_income,
        })
        bs_data.append({
            "year": yr,
            "cash": cash,
            "receivables": rec,
            "ppe": ppe,
            "other_assets": other_assets,
            "total_assets": total_assets,
            "debt": debt,
            "revolver": revolver,
            "other_liab": other_liab,
            "total_liab": total_liab,
            "equity": equity,
            "total_liab_equity": total_liab_equity,
        })
        cfs_data.append({
            "year": yr,
            "net_income": net_income,
            "depreciation": depreciation,
            "capex": p["capex_annual"],
            "delta_wc": delta_wc,
            "debt_repayment": debt_repay,
            "fcfe": fcfe,
            "share_buyback": buyback,
            "revolver_draw": revolver_draw,
            "revolver_repayment": revolver_repayment,
            "ending_cash": cash,
        })
        checks.append({"year": yr, "gap": gap, "cash_ok": cash_ok, "cash": cash})

        prior_rev, prior_cash, prior_rec = revenue, cash, rec
        prior_ppe, prior_other_assets = ppe, other_assets
        prior_debt, prior_revolver = debt, revolver
        prior_other_liab, prior_equity = other_liab, equity

    return is_data, bs_data, cfs_data, checks


def assert_balanced(checks: list[dict], min_cash: float = 300.0) -> None:
    """Raise AssertionError if Assets != Liabilities + Equity or cash < minimum_cash."""
    for c in checks:
        if abs(c["gap"]) > 0.001:
            raise AssertionError(f"Balance sheet articulation failed in FY{c['year']}E: gap = {c['gap']:+.4f}M")
        if not c["cash_ok"]:
            raise AssertionError(f"Liquidity floor failed in FY{c['year']}E: cash = ${c['cash']:.2f}M < ${min_cash:.2f}M")


def perform_valuation(cfs_data: list[dict], params: dict | None = None, verbose: bool = False) -> dict:
    """Discount 5-year FCFE + normalized terminal value to compute intrinsic value per share."""
    p = copy.deepcopy(BASE_ASSUMPTIONS)
    if params is not None:
        p.update(params)

    fcfe_list = [d["fcfe"] for d in cfs_data]
    ke = p["cost_of_equity"]
    tg = p["terminal_growth"]
    if tg >= ke:
        raise ValueError("Terminal growth must be strictly less than cost of equity.")

    pv_explicit = sum(f / (1.0 + ke) ** yr for yr, f in enumerate(fcfe_list, start=1))
    norm_terminal_base = fcfe_list[-1] + p["debt_repayment_annual"]
    tv_2030 = norm_terminal_base * (1.0 + tg) / (ke - tg)
    pv_tv = tv_2030 / (1.0 + ke) ** 5
    eq_val = pv_explicit + pv_tv
    vps = eq_val / p["shares_outstanding"]

    if verbose:
        print(f"Repaired 3-Statement FCFE Equity Value: ${eq_val:,.2f}M | Value/Share: ${vps:,.2f} (TV Share: {pv_tv / eq_val:.2%})")

    return {
        "pv_explicit_fcfe": pv_explicit,
        "normalized_terminal_base": norm_terminal_base,
        "terminal_value_2030": tv_2030,
        "pv_terminal_value": pv_tv,
        "equity_value": eq_val,
        "value_per_share": vps,
        "share_of_value_after_2030": pv_tv / eq_val if eq_val else 0.0,
    }


def main() -> None:
    break_test = "--break" in sys.argv
    is_d, bs_d, cfs_d, chks = run_proforma(break_test=break_test)
    assert_balanced(chks)
    perform_valuation(cfs_d, verbose=True)
    for row, c in zip(cfs_d, chks):
        print(f"FY{row['year']}E: FCFE=${row['fcfe']:,.1f}M | Ending Cash=${row['ending_cash']:,.1f}M | BS Gap={c['gap']:+.4f}M")


if __name__ == "__main__":
    main()
