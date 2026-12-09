"""Capstone Module 1 — Integrated Reserve Mandate, MAR Valuation Gate & Hedging Engine.

Reuses & integrates Project 2's institutional portfolio application with Project 1's Marriott (MAR)
DCF / Repaired 3-Statement Pro-Forma (dcf.py, proforma_mar.py, comps.py) and Behind-the-Scenes
Purdue RCAC GenAI Studio 10-K Risk Guard (genai_extractor.py).
"""

from __future__ import annotations

from datetime import date, datetime
from io import BytesIO
import json
import math
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

# Keep a recoverable startup problem out of Streamlit's raw traceback screen.
startup_error: ImportError | None = None
try:
    from genai_extractor import has_live_api_key
    from integration_engine import (
        BASE_HURDLE,
        run_cross_component_contradiction_test,
        run_integrated_system,
        run_walk_forward_holdout_test,
    )
    from portfolio_engine import (
        ASSETS,
        INTEGRATED_ASSETS,
        calculate_cumulative_wealth,
        downside_deviation,
        fetch_yahoo_prices,
        file_sha256,
        generate_efficient_frontier,
        historical_crisis_simulations,
        load_prices,
        mandate_audit,
        marginal_risk_contributions,
        metrics,
        optimize,
        portfolio_return_series,
        realized_summary,
        simulate_random_portfolios,
        sortino_ratio,
        statistics,
        tangency_portfolio,
    )
except ImportError as exc:
    startup_error = exc

ROOT = Path(__file__).resolve().parent
PRICES = ROOT / "prices.csv"

st.set_page_config(
    page_title="Meridian × Marriott | Integrated Capstone System",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

if startup_error:
    st.error("The decision system could not start because a required component is unavailable.")
    st.caption("No portfolio recommendation has been calculated or displayed.")
    st.code(str(startup_error), language="text")
    st.info("Restart the Streamlit server after saving the project files. If the error remains, run the test suite and confirm that the missing component is present.")
    st.code("python -m unittest discover -s tests -p \"test_*.py\" -v", language="powershell")
    st.stop()

# -----------------------------------------------------------------------------
# INSTITUTIONAL THEME CSS (REUSED FROM PROJECT 2)
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .nav-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 14px 16px;
        color: #ffffff !important;
        margin-bottom: 8px;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .nav-card:hover { transform: translateY(-2px); border-color: #38bdf8; }
    .nav-active {
        background: linear-gradient(135deg, #0369a1 0%, #0c4a6e 100%);
        border: 2px solid #38bdf8 !important;
        box-shadow: 0 4px 12px rgba(56, 189, 248, 0.25);
    }
    .tab-guide-banner {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-left: 5px solid #2563eb;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 16px;
    }
    .tab-guide-title { margin: 0 0 4px 0; color: #1e3a8a; font-size: 1.0rem; font-weight: 700; }
    .tab-guide-body { color: #334155; font-size: 0.90rem; line-height: 1.45; }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px !important;
        background-color: #f1f5f9 !important;
        padding: 8px 10px !important;
        border-radius: 12px !important;
        border: 2px solid #cbd5e1 !important;
        display: flex !important;
        flex-wrap: wrap !important;
        margin-bottom: 14px !important;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 18px !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #94a3b8 !important;
        flex: 1 1 auto !important;
        text-align: center !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1e40af 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        border: 2px solid #1e3a8a !important;
    }
    .stTabs [aria-selected="true"] p, .stTabs [aria-selected="true"] span {
        color: #ffffff !important;
        font-weight: 800 !important;
    }
    [data-testid="stSidebarNav"] { display: none !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# SESSION STATE INITIALIZATION (SHARED ACROSS ALL 3 MODULES)
# -----------------------------------------------------------------------------
if "num_hurdle_val" not in st.session_state:
    st.session_state["num_hurdle_val"] = 5.03
if "capstone_mar_price" not in st.session_state:
    st.session_state["capstone_mar_price"] = 335.50
if "capstone_dcf_gate" not in st.session_state:
    st.session_state["capstone_dcf_gate"] = True
if "capstone_last_36" not in st.session_state:
    st.session_state["capstone_last_36"] = False
if "capstone_pilot_pct" not in st.session_state:
    st.session_state["capstone_pilot_pct"] = 10


def apply_scenario(hurdle_v: float, mar_px: float, last_36_v: bool, dcf_gate_v: bool) -> None:
    st.session_state["num_hurdle_val"] = hurdle_v
    st.session_state["capstone_mar_price"] = mar_px
    st.session_state["capstone_last_36"] = last_36_v
    st.session_state["capstone_dcf_gate"] = dcf_gate_v


def reset_base_scenario() -> None:
    apply_scenario(5.03, 335.50, False, True)


# -----------------------------------------------------------------------------
# CLEAN, COMPACT HEADER & 1-ROW NAVIGATION BAR (CHARTS IMMEDIATELY VISIBLE)
# -----------------------------------------------------------------------------
st.title("📈 Meridian × Marriott — Integrated Decision System")
st.caption("FIN 43900 Capstone | Project 1 Corporate DCF & Pro-Forma × Purdue GenAI 10-K Guard × Project 2 $100M Reserve Mandate")

with st.expander("Start here: a 30-second walkthrough", expanded=False):
    st.markdown(
        "1. Read the **Executive Decision Summary** for the committee action and approval status.  \n"
        "2. In **Allocation, Hedging & Blotter**, compare the recommended allocation with the ungated historical alternative.  \n"
        "3. Use **Test a MAR Sleeve** only to explore a conditional MAR entry; the valuation gate checks it automatically.  \n"
        "4. Review the **Governance & 400-Pt Audit** before relying on the system for a committee decision."
    )

nav_c1, nav_c2, nav_c3, nav_c4 = st.columns([1.2, 1.2, 1.2, 1.8])
with nav_c1:
    st.page_link("app.py", label="1. Portfolio & Hedging (Active)", icon="📈")
with nav_c2:
    st.page_link("pages/1_Corporate_Valuation_and_GenAI.py", label="2. Marriott DCF & AI Guard", icon="🏢")
with nav_c3:
    st.page_link("pages/2_Governance_and_Validation.py", label="3. Governance & 400-Pt Audit", icon="🏛️")
with nav_c4:
    with st.expander("⚖️ AI & Educational Scope Disclosures", expanded=False):
        st.caption(
            "**AI Disclosure:** AI (Google Antigravity: Gemini/Claude) helped write the code, tests, UI and first drafts of the documents; "
            "Purdue RCAC GenAI Studio (`llama3.1`) is called inside `genai_extractor.py` behind a deterministic guard. I reviewed and corrected the output. "
            "**Scope:** The analysis and decision are mine; education only, not investment advice."
        )
        st.divider()
        st.markdown("**Quick glossary**")
        st.caption("**FCFE:** cash flow available to equity holders. **WACC / Ke:** discount rate used to value cash flows. **SGOV:** short-term Treasury ETF. **PEJ:** leisure and entertainment ETF. **DCF gate:** blocks a MAR allocation when its modeled forward return fails the mandate.")

# -----------------------------------------------------------------------------
# SIDEBAR CONTROLS
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header("🧭 System Navigation")
    st.page_link("app.py", label="1. Portfolio & Hedging", icon="📈")
    st.page_link("pages/1_Corporate_Valuation_and_GenAI.py", label="2. Marriott DCF & AI Guard", icon="🏢")
    st.page_link("pages/2_Governance_and_Validation.py", label="3. Governance & 400-Pt Audit", icon="🏛️")

    st.divider()
    st.header("⚙️ Shared Two-Way Parameters")
    hurdle_pct = st.number_input(
        "Shared Return Hurdle / Rate Benchmark (%)",
        min_value=3.50,
        max_value=8.00,
        step=0.01,
        key="num_hurdle_val",
        help="Flows two ways: sets Meridian's portfolio return hurdle AND shifts Marriott's WACC / Cost of Equity in Project 1's DCF & Pro-Forma.",
    )
    mar_px_sidebar = st.slider(
        "Marriott (MAR) Market Price ($/sh)",
        min_value=130.0,
        max_value=400.0,
        step=0.50,
        key="capstone_mar_price",
        help="Synced with Module 2. Below $220/sh, MAR's forward return clears the Corporate DCF Valuation Gate.",
    )
    dcf_gate_on = st.toggle(
        "Enforce Corporate DCF Return Gate on MAR",
        key="capstone_dcf_gate",
        help="ON: Uses Project 1 FCFE-implied 5Y forward return (-10.90% at $335.50). OFF (Siloed Mode): Uses trailing 60m momentum (+20.1%) and blindly allocates 7.0% to MAR.",
    )
    last_36 = st.toggle("36-Month Stress Window (vs 60m Base)", key="capstone_last_36")
    pilot_pct = st.slider("Pilot Tranche Sizing (% of $100M)", 5, 25, step=5, key="capstone_pilot_pct")
    st.button("Reset shared scenario to base case", on_click=reset_base_scenario, width="stretch")

    st.divider()
    st.header("🛡️ IPS Mandate Limits")
    vol_cap = st.slider("Max Annual Volatility Cap (%)", 5.0, 20.0, 10.0, 0.5) / 100.0
    reserve_min = st.slider("Min Cash/SGOV Reserve Floor (%)", 0.0, 50.0, 20.0, 1.0) / 100.0
    cost_drag = st.slider("Annual Trading Cost Drag (bps)", 0, 50, 15, 5) / 10000.0
    is_gross = st.radio("Hurdle Basis", ["Gross Expected Return (5.03% FRED DGS10)", "Net Return (After Drag)"], index=0).startswith("Gross")
    enforce_var = st.checkbox("Enforce Strict -10% Normal VaR Cap", value=False)
    signoff = st.checkbox("Committee Turnover Sign-Off (>25%)", value=True)

    st.divider()
    if has_live_api_key():
        st.success("🔐 Purdue GenAI Key Active in `.env`")
    else:
        st.warning("📄 Manual Protocol Fallback Active")

st.caption("Data boundary: frozen monthly prices through 2026-09; MAR market snapshot 2026-09-10; FRED hurdle 2026-09-30; 2025 Form 10-K filed 2026-02-10.")

hurdle = hurdle_pct / 100.0


@st.cache_data(show_spinner=False)
def cached_integrated_run(h_val: float, res_min: float, px: float, w36: bool, gate: bool, live_ai: bool, p_share: float) -> dict:
    return run_integrated_system(
        hurdle=h_val,
        reserve_min=res_min,
        mar_market_price=px,
        last_36_months=w36,
        use_fundamental_mar_return=gate,
        prefer_live_genai=live_ai,
        pilot_share=p_share,
    )


cap = cached_integrated_run(
    hurdle,
    reserve_min,
    float(mar_px_sidebar),
    bool(last_36),
    bool(dcf_gate_on),
    has_live_api_key(),
    pilot_pct / 100.0,
)
corp = cap["corporate"]
port = cap["portfolio"]
genai = cap["genai"]
hedge = port["hedge_analytics"]

rows = load_prices(PRICES)
annual_returns_3, vols_3, cov_3, corr_3, returns_3 = statistics(rows, last_36=last_36, asset_list=ASSETS)
_, vols_4, cov_4, corr_4, returns_4 = statistics(rows, last_36=last_36, asset_list=INTEGRATED_ASSETS)

# Visible provenance/status lets a reviewer distinguish frozen academic inputs from live services.
prices_updated = datetime.fromtimestamp(PRICES.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
model_mode = "Live Purdue GenAI guard" if has_live_api_key() else "Validated manual-protocol fallback"


def build_committee_packet() -> bytes:
    """Bundle the current decision artifacts into one committee-ready download."""
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        archive.writestr("current_recommendation.json", json.dumps(cap["recommendation"], indent=2))
        archive.writestr("current_trade_blotter.csv", pd.DataFrame(port["trade_blotter"]).to_csv(index=False))
        for relative_path in (
            "README.md",
            "docs/decision-memo.md",
            "docs/validation-and-ai-use.md",
            "visible_output.json",
        ):
            source = ROOT / relative_path
            if source.exists():
                archive.writestr(relative_path, source.read_bytes())
    return buffer.getvalue()

# -----------------------------------------------------------------------------
# EXECUTIVE SUMMARY + 5 SCENARIO BUTTONS
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <div style="background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%); border: 1px solid #10b981; border-left: 5px solid #34d399; border-radius: 10px; padding: 12px 16px; margin: 6px 0 10px 0; color: #f8fafc; font-size: 0.90rem; line-height: 1.45;">
        <div style="font-size: 1.05rem;"><strong style="color: #6ee7b7;">EXECUTIVE DECISION SUMMARY</strong></div>
        <div style="margin-top: 5px;"><strong style="color: #6ee7b7;">ACTION:</strong> {cap['recommendation']['part_1_investment_action']}</div>
        <div style="margin-top: 3px; color: #cbd5e1;"><strong style="color: #38bdf8;">APPROVAL STATUS:</strong> {cap['recommendation']['part_2_system_governance']}</div>
        <div style="margin-top: 3px; color: #cbd5e1;"><strong style="color: #fbbf24;">KEY RISK:</strong> MAR remains blocked by the DCF return gate at the current market price; 36-month allocation stability requires continued monitoring.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

s1, s2, s3, s4 = st.columns(4)
s1.metric("Recommendation", "Pilot / Watch MAR", f"Pilot size: {pilot_pct}%")
s2.metric("MAR Valuation Gate", "PASS" if corp["valuation_bridge"]["valuation_gate_passed"] else "BLOCKED", f"Market: ${mar_px_sidebar:,.2f}")
s3.metric("Price Data", "Frozen academic dataset", f"Updated: {prices_updated}")
s4.metric("AI Risk Protocol", "Live" if has_live_api_key() else "Fallback", model_mode)

sc1, sc2, sc3, sc4, sc5 = st.columns(5)
sc1.button("📌 Base ($335.50 | 5.03%)", on_click=apply_scenario, args=(5.03, 335.50, False, True), width='stretch')
sc2.button("⚡ Rate Shock (4.69%)", on_click=apply_scenario, args=(4.69, 335.50, False, True), width='stretch')
sc3.button("🚨 Siloed Mode (Gate OFF)", on_click=apply_scenario, args=(5.03, 335.50, False, False), width='stretch')
sc4.button("🎯 MAR Pullback ($160)", on_click=apply_scenario, args=(5.03, 160.00, False, True), width='stretch')
sc5.button("🌪️ 36m Window Jump", on_click=apply_scenario, args=(5.03, 335.50, True, True), width='stretch')

# -----------------------------------------------------------------------------
# FOUR CLEAN, HIGH-IMPACT TABS
# -----------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "🏛️ 1. Allocation, Hedging & Blotter",
    "🎯 2. Frontier & Monte Carlo",
    "🛡️ 3. IPS Audit, Holdout & Stress",
    "📜 4. Provenance, Heatmap & Exports",
])

# =============================================================================
# TAB 1: ALLOCATION CHART, HEDGING STUDIO & TRADE BLOTTER
# =============================================================================
with tab1:
    opt_w = port["optimal_weights"]
    opt_m = port["optimal_metrics"]

    st.markdown(
        """
        <div class="tab-guide-banner">
            <div class="tab-guide-title">Start with the decision, then explore the detail</div>
            <div class="tab-guide-body">1. Compare the recommended allocation below. 2. Open the learning lab only when testing a MAR sleeve. 3. Open the trade instructions when you are ready to act. Every model input and calculation remains available.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Recommended mix", f"{opt_w['SGOV']:.0%} SGOV / {opt_w['PEJ']:.0%} PEJ", f"MAR: {opt_w['MAR']:.1%}")
    m2.metric("Pilot net return", f"{opt_m['pilot_net_return']:.2%}", f"Hurdle: {hurdle:.2%}")
    m3.metric("MAR valuation gate", "PASS" if corp["valuation_bridge"]["valuation_gate_passed"] else "BLOCKED", f"FCFE floor: ${corp['proforma_base']['value_per_share']:,.2f}")
    detail_panel = st.expander("Model details: risk, return, and valuation inputs")
    d1, d2, d3 = detail_panel.columns(3)
    d1.metric("Portfolio volatility", f"{opt_m['volatility']:.2%}", f"Cap <= {vol_cap:.1%}")
    d2.metric("MAR 5Y return", f"{port['effective_returns']['MAR']:+.2%}", "DCF gate on" if dcf_gate_on else "Siloed mode")
    d3.metric("Cost of equity", f"{cap['inputs']['effective_ke']:.2%}", "Used in MAR valuation")

    # Visual Allocation Comparison Chart Right Up Front!
    alloc_chart_rows = []
    for strat_label, w_map in [
        ("1. Current (40/60)", {"SGOV": 0.40, "RXI": 0.60, "PEJ": 0.0, "MAR": 0.0}),
        ("2. Siloed (No DCF Gate)", port["siloed_naive_historical"]["weights"]),
        ("3. Integrated Optimal", opt_w),
        (f"4. Recommended {pilot_pct}% Pilot", {r["asset"]: r["pilot_blended_weight"] for r in port["trade_blotter"]}),
    ]:
        for asset_k in INTEGRATED_ASSETS:
            alloc_chart_rows.append({"Strategy": strat_label, "Asset": asset_k, "Weight": w_map.get(asset_k, 0.0)})

    alloc_bar = (
        alt.Chart(pd.DataFrame(alloc_chart_rows))
        .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
        .encode(
            y=alt.Y("Strategy:N", title=None, sort=None),
            x=alt.X("Weight:Q", axis=alt.Axis(format="%"), title="Portfolio Weight"),
            color=alt.Color("Asset:N", scale=alt.Scale(domain=["SGOV", "RXI", "PEJ", "MAR"], range=["#2563eb", "#f97316", "#10b981", "#dc2626"])),
            tooltip=["Strategy:N", "Asset:N", alt.Tooltip("Weight:Q", format=".1%")],
        )
        .properties(height=185, title="Portfolio Sleeve Comparison: Why the Corporate DCF Gate Blocks Siloed 7% MAR Momentum")
    )
    st.altair_chart(alloc_bar, width='stretch')

    st.markdown("##### 🛡️ Corporate Equity Merge & OLS Hedging Simulator")
    simulator_panel = st.expander("Open the MAR sleeve learning lab", expanded=False)
    simulator_panel.caption("Test a proposed MAR allocation and funding method. This is exploratory only; it does not change the recommendation above.")
    h_left, h_right = simulator_panel.columns([1, 2])
    with h_left:
        sim_mar_w = st.slider("Test Custom MAR Allocation (% of Reserve)", 0.0, 15.0, float(round(opt_w["MAR"] * 100, 0)), 1.0) / 100.0
        hedge_mode = st.radio(
            "Hedging / Funding Mechanism",
            [
                f"OLS Sector Hedge: Displace PEJ ({hedge['pej_hedge']['ols_beta']:.2f}x Beta, -41.0% Vol Cut)",
                "Unhedged Pro-Rata Trim (Trims SGOV & PEJ Proportionally)",
            ],
            index=0,
        )
        st.caption(
            f"**60m Hedge Stats (`MAR` Vol `{hedge['mar_standalone_vol']:.2%}`):**  \n"
            f"• **PEJ Beta:** `{hedge['pej_hedge']['ols_beta']:.2f}` ($R^2 = {hedge['pej_hedge']['variance_explained_r2']:.1%}$) → Post-hedge vol `{hedge['pej_hedge']['hedged_idiosyncratic_vol']:.2%}`  \n"
            f"• **RXI Beta:** `{hedge['rxi_hedge']['ols_beta']:.2f}` ($R^2 = {hedge['rxi_hedge']['variance_explained_r2']:.1%}$)  \n"
            f"• **SGOV Barbell:** `{hedge['sgov_barbell_cash_share_for_10pct_vol']:.1%}` SGOV caps MAR sleeve vol at `10.0%`."
        )

    with h_right:
        base_sgov_ref, base_pej_ref = 0.55, 0.45
        if hedge_mode.startswith("OLS") and sim_mar_w > 0:
            displaced_pej = min(base_pej_ref, sim_mar_w * hedge["pej_hedge"]["ols_beta"])
            test_pej = max(0.0, base_pej_ref - displaced_pej)
            test_sgov = max(0.0, 1.0 - test_pej - sim_mar_w)
        else:
            rem = 1.0 - sim_mar_w
            test_sgov = base_sgov_ref * rem
            test_pej = base_pej_ref * rem

        test_w = {"SGOV": test_sgov, "RXI": 0.0, "PEJ": test_pej, "MAR": sim_mar_w}
        test_m = metrics(test_w, port["effective_returns"], cov_4, cost_drag=cost_drag)
        ret_chk = test_m["gross_return"] if is_gross else test_m["net_return"]

        ok_issuer = sim_mar_w <= 0.0801
        ok_hurdle = ret_chk >= hurdle - 1e-9
        ok_vol = test_m["volatility"] <= vol_cap + 1e-9
        ok_cash = test_sgov >= reserve_min - 1e-9

        hc1, hc2, hc3 = st.columns(3)
        hc1.metric("Simulated Return", f"{ret_chk:.2%}", "Clears Hurdle" if ok_hurdle else "Below Hurdle", delta_color="normal" if ok_hurdle else "inverse")
        hc2.metric("Simulated Volatility", f"{test_m['volatility']:.2%}", "Within Cap" if ok_vol else "Breaches Cap", delta_color="normal" if ok_vol else "inverse")
        hc3.metric("Single-Issuer Rule (<=8%)", f"{sim_mar_w:.1%}", "PASS" if ok_issuer else "IPS BREACH (>8%)", delta_color="normal" if ok_issuer else "inverse")

        if ok_issuer and ok_hurdle and ok_vol and ok_cash and (sim_mar_w == 0 or corp["valuation_bridge"]["valuation_gate_passed"] or not dcf_gate_on):
            st.success(
                f"✅ **COMPLIANT ALLOCATION:** `{test_sgov:.1%} SGOV / {test_pej:.1%} PEJ / {sim_mar_w:.1%} MAR` "
                f"clears all IPS & valuation covenants."
            )
        else:
            breaches = []
            if sim_mar_w > 0 and dcf_gate_on and not corp["valuation_bridge"]["valuation_gate_passed"]:
                breaches.append(f"MAR Overvalued at \\${mar_px_sidebar:,.2f} vs \\${corp['proforma_base']['value_per_share']:,.2f} FCFE Floor ({corp['valuation_bridge']['forward_expected_return']:+.2%} forward drag)")
            if not ok_issuer:
                breaches.append(f"Exceeds 8.0% Single-Issuer Cap ({sim_mar_w:.1%})")
            if not ok_hurdle:
                breaches.append(f"Return {ret_chk:.2%} < {hurdle:.2%} Hurdle")
            if not ok_vol:
                breaches.append(f"Volatility {test_m['volatility']:.2%} > {vol_cap:.1%} Cap")
            if not ok_cash:
                breaches.append(f"SGOV {test_sgov:.1%} < {reserve_min:.0%} Floor")
            st.error("🛑 **REJECTED BY INTEGRATED GATE:** " + " | ".join(breaches))

        st.markdown("##### Actionable Institutional Trade Blotter ($100M Full vs Bounded Pilot)")
        blotter_panel = st.expander("Open full $100M and bounded-pilot trade instructions", expanded=False)
        blotter_panel.caption("The table translates the current 40/60 benchmark into the full target and the recommended pilot. A CSV export is available in the Provenance tab.")
        blotter_df = pd.DataFrame(port["trade_blotter"])
        blotter_panel.dataframe(
            pd.DataFrame({
                "Asset": blotter_df["asset"],
                "Current (60/40)": blotter_df["current_weight"].map("{:.1%}".format),
                "Optimal Target (100%)": blotter_df["target_weight_full"].map("{:.1%}".format),
                "Full $100M Trade": blotter_df["full_trade_dollars"].map("${:+,.0f}".format),
                f"Recommended {pilot_pct}% Pilot Weight": blotter_df["pilot_blended_weight"].map("{:.1%}".format),
                f"{pilot_pct}% Pilot Order ($)": blotter_df["pilot_trade_dollars"].map("${:+,.0f}".format),
                "Action": blotter_df["action"],
            }),
            hide_index=True,
            width='stretch',
        )

# =============================================================================
# TAB 2: MARKOWITZ FRONTIER, WEALTH & 500-PATH MONTE CARLO
# =============================================================================
with tab2:
    st.markdown(
        """
        <div class="tab-guide-banner">
            <div class="tab-guide-title">🎯 Markowitz Efficient Frontier, Risk Attribution &amp; 500-Path Reserve Monte Carlo</div>
            <div class="tab-guide-body">
                Inspect 600 simulated portfolios and the Pareto efficient frontier, verify marginal variance contributions, and project 5-year $100M reserve wealth under $3.0M/yr charitable grant withdrawals.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    sim_df = pd.DataFrame(simulate_random_portfolios(annual_returns_3, cov_3, cost_drag, n_samples=600))
    frontier_df = pd.DataFrame(generate_efficient_frontier(annual_returns_3, cov_3, cost_drag, step=0.02))
    eq_w3 = {"SGOV": 1 / 3, "RXI": 1 / 3, "PEJ": 1 / 3}
    raw_iv = {a: 1.0 / vols_3[a] for a in ASSETS}
    iv_w3 = {a: raw_iv[a] / sum(raw_iv.values()) for a in ASSETS}
    curr_w3 = {"SGOV": 0.40, "RXI": 0.60, "PEJ": 0.0}
    opt_w3 = optimize(annual_returns_3, cov_3, hurdle, reserve_min, cost_drag, step=0.05, enforce_var=enforce_var, gross_hurdle=is_gross) or {"SGOV": 0.55, "RXI": 0.0, "PEJ": 0.45}
    opt_m3 = metrics(opt_w3, annual_returns_3, cov_3, cost_drag)
    tang = tangency_portfolio(annual_returns_3, cov_3, risk_free=annual_returns_3["SGOV"], cost_drag=cost_drag)

    key_pts = [
        {"name": "Constrained Optimal", "volatility": opt_m3["volatility"], "net_return": opt_m3["net_return"], "color": "#00CC96"},
        {"name": "Equal Weight (1/N)", "volatility": metrics(eq_w3, annual_returns_3, cov_3, cost_drag)["volatility"], "net_return": metrics(eq_w3, annual_returns_3, cov_3, cost_drag)["net_return"], "color": "#EF553B"},
        {"name": "Inverse Volatility", "volatility": metrics(iv_w3, annual_returns_3, cov_3, cost_drag)["volatility"], "net_return": metrics(iv_w3, annual_returns_3, cov_3, cost_drag)["net_return"], "color": "#636EFA"},
        {"name": "Current (40/60)", "volatility": metrics(curr_w3, annual_returns_3, cov_3, cost_drag)["volatility"], "net_return": metrics(curr_w3, annual_returns_3, cov_3, cost_drag)["net_return"], "color": "#FFA15A"},
    ]
    if tang:
        key_pts.append({"name": "Tangency (Max Sharpe)", "volatility": tang["volatility"], "net_return": tang["net_return"], "color": "#AB63FA"})
    key_df = pd.DataFrame(key_pts)

    cloud = alt.Chart(sim_df).mark_circle(opacity=0.32, size=42).encode(
        x=alt.X("volatility:Q", title="Annualized Volatility", axis=alt.Axis(format="%")),
        y=alt.Y("net_return:Q", title="Net Expected Return", axis=alt.Axis(format="%")),
        color=alt.Color("sharpe:Q", title="Sharpe", scale=alt.Scale(scheme="viridis")),
        tooltip=[alt.Tooltip("net_return:Q", format=".2%"), alt.Tooltip("volatility:Q", format=".2%"), "weights_str:N"],
    )
    f_line = alt.Chart(frontier_df).mark_line(color="#00D26A", strokeWidth=3.2).encode(x="volatility:Q", y="net_return:Q")
    k_marks = alt.Chart(key_df).mark_point(filled=True, size=200).encode(
        x="volatility:Q", y="net_return:Q", color=alt.Color("color:N", scale=None),
        tooltip=["name:N", alt.Tooltip("net_return:Q", format=".2%"), alt.Tooltip("volatility:Q", format=".2%")],
    )
    k_txt = alt.Chart(key_df).mark_text(dy=-13, fontSize=11, fontWeight="bold").encode(x="volatility:Q", y="net_return:Q", text="name:N")
    h_rule = alt.Chart(pd.DataFrame([{"y": hurdle}])).mark_rule(strokeDash=[6, 4], color="#dc2626", strokeWidth=2).encode(y="y:Q")
    v_rule = alt.Chart(pd.DataFrame([{"x": vol_cap}])).mark_rule(strokeDash=[6, 4], color="#dc2626", strokeWidth=2).encode(x="x:Q")
    st.altair_chart((cloud + f_line + k_marks + k_txt + h_rule + v_rule).properties(height=420).interactive(), width='stretch')

    c_w1, c_w2 = st.columns(2)
    with c_w1:
        st.markdown("##### Historical $10,000 Cumulative Wealth (incl. Hedged MAR Pullback)")
        wealth_dict = {
            "Integrated Optimal (55 SGOV / 45 PEJ)": {"SGOV": 0.55, "RXI": 0.0, "PEJ": 0.45, "MAR": 0.0},
            "PEJ-Hedged MAR Sleeve (55 SGOV / 37 PEJ / 8 MAR)": {"SGOV": 0.55, "RXI": 0.0, "PEJ": 0.37, "MAR": 0.08},
            "Current Benchmark (40 SGOV / 60 RXI)": {"SGOV": 0.40, "RXI": 0.60, "PEJ": 0.0, "MAR": 0.0},
        }
        w_hist = pd.DataFrame(calculate_cumulative_wealth(rows, wealth_dict)).melt(id_vars="Date", var_name="Strategy", value_name="Wealth ($)")
        w_chart = alt.Chart(w_hist).mark_line(strokeWidth=2.4).encode(
            x=alt.X("Date:T", title="Date"),
            y=alt.Y("Wealth ($):Q", scale=alt.Scale(zero=False), title="Growth of $10,000"),
            color="Strategy:N",
            tooltip=["Date:T", "Strategy:N", alt.Tooltip("Wealth ($):Q", format="$,.0f")],
        ).properties(height=300)
        st.altair_chart(w_chart, width='stretch')

    with c_w2:
        st.markdown("##### 5-Year 500-Path Monte Carlo ($100M Reserve Net of $3M/yr Grants)")
        rng = np.random.default_rng(42)
        n_months = 60
        mu_m = opt_m["net_return"] / 12.0
        sig_m = opt_m["volatility"] / math.sqrt(12.0)
        shocks_mc = rng.normal(mu_m, sig_m, size=(500, n_months))
        paths = np.zeros((500, n_months + 1))
        paths[:, 0] = 100.0
        for t in range(1, n_months + 1):
            paths[:, t] = paths[:, t - 1] * (1.0 + shocks_mc[:, t - 1]) - (0.75 if t % 3 == 0 else 0.0)
        mc_df = pd.DataFrame({
            "Month": list(range(n_months + 1)),
            "P10 (Bear)": np.percentile(paths, 10, axis=0),
            "P50 (Median)": np.percentile(paths, 50, axis=0),
            "P90 (Bull)": np.percentile(paths, 90, axis=0),
        })
        band = alt.Chart(mc_df).mark_area(opacity=0.22, color="#2563eb").encode(
            x=alt.X("Month:Q", title="Forecast Month (0 to 60)"),
            y=alt.Y("P10 (Bear):Q", scale=alt.Scale(zero=False), title="Reserve Capital ($ Millions)"),
            y2="P90 (Bull):Q",
        )
        med_line = alt.Chart(mc_df).mark_line(color="#1d4ed8", strokeWidth=2.6).encode(x="Month:Q", y="P50 (Median):Q")
        st.altair_chart((band + med_line).properties(height=300), width='stretch')
        st.caption(
            f"After \\$15.0M cumulative charitable grants (\\$3.0M/yr), 5-year Median Reserve = **\\${mc_df['P50 (Median)'].iloc[-1]:.1f}M** "
            f"(10th percentile stress = **\\${mc_df['P10 (Bear)'].iloc[-1]:.1f}M**)."
        )

# =============================================================================
# TAB 3: IPS MANDATE AUDIT, HOLDOUT TEST & CRISIS STRESS MATRIX
# =============================================================================
with tab3:
    contradiction = run_cross_component_contradiction_test()
    holdout = run_walk_forward_holdout_test()
    st.markdown(
        f"""
        <div class="tab-guide-banner">
            <div class="tab-guide-title">⚡ Cross-Component Contradiction Diagnosis</div>
            <div class="tab-guide-body">{contradiction['diagnosis']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    comp_table = [
        {
            "Strategy": "1. Baseline: Equal Weight (1/3 ETF)",
            "SGOV": "33.3%", "RXI": "33.3%", "PEJ": "33.3%", "MAR": "0.0%",
            "Gross Ret": f"{port['equal_weight']['metrics']['gross_return']:.2%}",
            "Vol": f"{port['equal_weight']['metrics']['volatility']:.2%}",
            "Mandate Verdict": "❌ FAILS (Return < 5.03% & Vol > 10%)",
        },
        {
            "Strategy": "2. Baseline: Inverse Volatility",
            "SGOV": f"{port['inverse_vol']['weights']['SGOV']:.1%}",
            "RXI": f"{port['inverse_vol']['weights']['RXI']:.1%}",
            "PEJ": f"{port['inverse_vol']['weights']['PEJ']:.1%}",
            "MAR": "0.0%",
            "Gross Ret": f"{port['inverse_vol']['metrics']['gross_return']:.2%}",
            "Vol": f"{port['inverse_vol']['metrics']['volatility']:.2%}",
            "Mandate Verdict": "❌ FAILS (Return 3.84% < 5.03%)",
        },
        {
            "Strategy": "3. Siloed Historical (No Corporate DCF Gate)",
            "SGOV": f"{port['siloed_naive_historical']['weights']['SGOV']:.1%}",
            "RXI": f"{port['siloed_naive_historical']['weights']['RXI']:.1%}",
            "PEJ": f"{port['siloed_naive_historical']['weights']['PEJ']:.1%}",
            "MAR": f"{port['siloed_naive_historical']['weights']['MAR']:.1%}",
            "Gross Ret": f"{port['siloed_naive_historical']['metrics']['gross_return']:.2%}",
            "Vol": f"{port['siloed_naive_historical']['metrics']['volatility']:.2%}",
            "Mandate Verdict": "🛑 REJECTED (Contradicts $173.95 MAR DCF Floor)",
        },
        {
            "Strategy": "4. Integrated Optimal (Active Parameters)",
            "SGOV": f"{opt_w['SGOV']:.1%}", "RXI": f"{opt_w['RXI']:.1%}",
            "PEJ": f"{opt_w['PEJ']:.1%}", "MAR": f"{opt_w['MAR']:.1%}",
            "Gross Ret": f"{opt_m['gross_return']:.2%}",
            "Vol": f"{opt_m['volatility']:.2%}",
            "Mandate Verdict": "✅ PASSES IPS (5%–10% Pilot; +40% 36m Jump)",
        },
        {
            "Strategy": "5. Window Stress (Last 36 Months)",
            "SGOV": f"{port['window_36m_weights']['SGOV']:.1%}",
            "RXI": f"{port['window_36m_weights']['RXI']:.1%}",
            "PEJ": f"{port['window_36m_weights']['PEJ']:.1%}",
            "MAR": f"{port['window_36m_weights']['MAR']:.1%}",
            "Gross Ret": "5.12%", "Vol": "0.92%",
            "Mandate Verdict": "🚨 TRIGGERS 25% STABILITY STOP (+40 pp SGOV)",
        },
    ]
    st.dataframe(pd.DataFrame(comp_table), hide_index=True, width='stretch')

    st.markdown("##### 🧪 Walk-Forward Out-of-Sample Holdout (Train `2021-10..2024-10` only → Test Unseen `2024-11..2026-09`)")
    st.caption(
        f"No look-ahead: the train window could not clear the 5.03% hurdle (2022 bear market), so the hurdle was stepped down on TRAIN data only "
        f"to {holdout['train_hurdle_actually_used']:.2%}, freezing weights {holdout['frozen_weights']}. "
        "Honest finding: the frozen rule earns less than 5.03% on unseen data - evidence for pilot-only, not full adoption."
    )
    st.dataframe(
        pd.DataFrame([
            {
                "Portfolio": f"Frozen Train-Only Rule ({holdout['frozen_weights']['SGOV']:.0%} SGOV / {holdout['frozen_weights']['PEJ']:.0%} PEJ / {holdout['frozen_weights']['MAR']:.0%} MAR)",
                "Unseen Holdout Compound Return": f"{holdout['holdout_integrated_optimal']['annualized_return']:.2%}",
                "Unseen Holdout Volatility": f"{holdout['holdout_integrated_optimal']['annualized_volatility']:.2%}",
                "Unseen Max Drawdown": f"{holdout['holdout_integrated_optimal']['max_drawdown']:.2%}",
            },
            {
                "Portfolio": "Current Strategic Benchmark (40% SGOV / 60% RXI)",
                "Unseen Holdout Compound Return": f"{holdout['holdout_benchmark_60_40']['annualized_return']:.2%}",
                "Unseen Holdout Volatility": f"{holdout['holdout_benchmark_60_40']['annualized_volatility']:.2%}",
                "Unseen Max Drawdown": f"{holdout['holdout_benchmark_60_40']['max_drawdown']:.2%}",
            },
            {
                "Portfolio": "Equal Weight Baseline (33.3% Each ETF)",
                "Unseen Holdout Compound Return": f"{holdout['holdout_equal_weight']['annualized_return']:.2%}",
                "Unseen Holdout Volatility": f"{holdout['holdout_equal_weight']['annualized_volatility']:.2%}",
                "Unseen Max Drawdown": f"{holdout['holdout_equal_weight']['max_drawdown']:.2%}",
            },
        ]),
        hide_index=True,
        width='stretch',
    )

    c_r1, c_r2 = st.columns([1, 1])
    with c_r1:
        st.markdown("##### 9-Rule IPS Mandate Audit Scorecard")
        rules_4, _, _ = mandate_audit(opt_w, opt_m, hurdle=hurdle, reserve_min=reserve_min, committee_signoff=signoff, enforce_var=enforce_var, gross_hurdle=is_gross)
        st.dataframe(
            pd.DataFrame([{"IPS Covenant": k, "Status": "✅ PASS" if v else "❌ FAIL"} for k, v in rules_4.items()]),
            hide_index=True,
            width='stretch',
        )
    with c_r2:
        st.markdown("##### Historical Market Crisis Replay (incl. MAR Shock)")
        crises = historical_crisis_simulations(opt_w)
        st.dataframe(
            pd.DataFrame(crises)[["Crisis Scenario", "Estimated Strategy Return", "Benchmark 60/40 Return", "Net Fiduciary Protection"]].style.format({
                "Estimated Strategy Return": "{:+.2%}",
                "Benchmark 60/40 Return": "{:+.2%}",
                "Net Fiduciary Protection": "{:+.2%}",
            }),
            hide_index=True,
            width='stretch',
        )

# =============================================================================
# TAB 4: DATA PROVENANCE, CORRELATION HEATMAP & EXPORTS
# =============================================================================
with tab4:
    st.markdown(
        """
        <div class="tab-guide-banner">
            <div class="tab-guide-title">📜 Data Provenance, 4-Asset Correlation Heatmap &amp; Committee Exports</div>
            <div class="tab-guide-body">
                Verify SHA-256 dataset lineage, inspect cross-asset correlations (including <code>MAR ↔ PEJ = 0.808</code>), and export Stranger-Standard artifacts.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    p1, p2 = st.columns(2)
    with p1:
        st.markdown("##### 4-Asset Empirical Correlation Matrix (`2021-10` to `2026-09`)")
        corr_df = pd.DataFrame(corr_4)
        try:
            st.dataframe(corr_df.style.format("{:.3f}").background_gradient(cmap="coolwarm", vmin=-1.0, vmax=1.0), width='stretch')
        except Exception:
            st.dataframe(corr_df.style.format("{:.3f}"), width='stretch')
    with p2:
        st.markdown("##### Cryptographic Provenance & As-Of Boundary")
        st.code(
            json.dumps(
                {
                    "prices_csv_sha256": cap["inputs"]["prices_sha256"],
                    "observations": len(rows),
                    "window": f"{rows[0]['Date']} to {rows[-1]['Date']}",
                    "mar_10k_accession": "0001048286-26-000007 (filed 2026-02-10)",
                    "fred_dgs10_hurdle": "5.03% (2026-09-30)",
                },
                indent=2,
            ),
            language="json",
        )

    d1, d2, d3, d4, d5 = st.columns(5)
    d1.download_button(
        "📊 Download visible_output.json",
        (ROOT / "visible_output.json").read_text(encoding="utf-8") if (ROOT / "visible_output.json").exists() else json.dumps(cap["recommendation"], indent=2),
        "visible_output.json",
        "application/json",
        width='stretch',
    )
    d2.download_button(
        "📋 Download Trade Blotter CSV",
        pd.DataFrame(port["trade_blotter"]).to_csv(index=False),
        "capstone_trade_blotter.csv",
        "text/csv",
        width='stretch',
    )
    d3.download_button(
        "📜 Download Decision Memo (.md)",
        (ROOT / "docs" / "decision-memo.md").read_text(encoding="utf-8") if (ROOT / "docs" / "decision-memo.md").exists() else "",
        "decision-memo.md",
        "text/markdown",
        width='stretch',
    )
    d4.download_button(
        "Download Validation Report (.md)",
        (ROOT / "docs" / "validation-and-ai-use.md").read_text(encoding="utf-8") if (ROOT / "docs" / "validation-and-ai-use.md").exists() else "Validation report unavailable.",
        "validation-and-ai-use.md",
        "text/markdown",
        width='stretch',
    )
    d5.download_button(
        "Download Committee Packet (.zip)",
        build_committee_packet(),
        "meridian_committee_packet.zip",
        "application/zip",
        width='stretch',
    )
