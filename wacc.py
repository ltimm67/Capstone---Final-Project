"""Transparent FCFF discount-rate build for the Marriott valuation.

Inputs are frozen for the 2026-09-10 valuation snapshot.  Values are USD
millions except rates.  FCFF uses WACC; the linked FCFE model separately uses
the CAPM cost of equity in ``proforma_mar.py``.
"""

from __future__ import annotations


WACC_INPUTS = {
    "as_of_date": "2026-09-10",
    "risk_free_rate": 0.0529,  # DGS10; independently matched to Treasury 10Y on 2026-09-30
    "levered_beta": 0.920,
    "equity_risk_premium": 0.0500,  # long-run US ERP assumption, documented in ledger
    "pre_tax_cost_of_debt": 0.0584,  # FY2025 interest expense / average debt proxy
    "tax_rate": 0.2203,  # FY2025 effective tax rate, MAR Form 10-K
    "market_price": 335.50,
    "diluted_shares_m": 273.6,
    "debt_m": 16211.0,
}


def build_wacc(inputs: dict | None = None) -> dict:
    """Calculate CAPM Ke, after-tax Kd, market-value weights, and FCFF WACC."""
    p = {**WACC_INPUTS, **(inputs or {})}
    market_equity_m = p["market_price"] * p["diluted_shares_m"]
    total_capital_m = market_equity_m + p["debt_m"]
    equity_weight = market_equity_m / total_capital_m
    debt_weight = p["debt_m"] / total_capital_m
    cost_of_equity = p["risk_free_rate"] + p["levered_beta"] * p["equity_risk_premium"]
    after_tax_cost_of_debt = p["pre_tax_cost_of_debt"] * (1.0 - p["tax_rate"])
    wacc = equity_weight * cost_of_equity + debt_weight * after_tax_cost_of_debt
    return {
        **p,
        "market_equity_m": market_equity_m,
        "total_capital_m": total_capital_m,
        "equity_weight": equity_weight,
        "debt_weight": debt_weight,
        "cost_of_equity": cost_of_equity,
        "after_tax_cost_of_debt": after_tax_cost_of_debt,
        "wacc": wacc,
    }


BASE_WACC = build_wacc()
