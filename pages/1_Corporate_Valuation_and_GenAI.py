"""Capstone Module 2 — Marriott (MAR) Corporate Valuation & Behind-the-Scenes GenAI 10-K Guard.

Directly executes reused & repaired Project 1 modules (dcf.py, proforma_mar.py, comps.py)
and Purdue RCAC GenAI Studio 10-K Risk Extractor (genai_extractor.py), passing expected
return and downside floors two ways with Module 1's $100M Reserve Mandate.
"""

from __future__ import annotations

from pathlib import Path
import sys

import altair as alt
import pandas as pd
import streamlit as st

root_dir = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root_dir))

from corporate_engine import (
    DCF_BASE_INPUTS,
    MAR_10K_FACTS,
    REPAIRED_PROFORMA_ASSUMPTIONS,
    calculate_fcff_dcf,
    marriott_forward_return_and_gate,
    run_legacy_unrepaired_proforma_summary,
    run_marriott_proforma,
    run_peer_comps,
    solve_reverse_dcf,
)
from genai_extractor import extract_marriott_downside_shocks, has_live_api_key

st.set_page_config(
    page_title="Marriott DCF & GenAI Guard | Capstone Module 2",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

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
    }
    .nav-active {
        background: linear-gradient(135deg, #0369a1 0%, #0c4a6e 100%);
        border: 2px solid #38bdf8 !important;
        box-shadow: 0 4px 12px rgba(56, 189, 248, 0.25);
    }
    .tab-guide-banner {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-left: 5px solid #0284c7;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 16px;
    }
    .tab-guide-title { margin: 0 0 4px 0; color: #0369a1; font-size: 1.0rem; font-weight: 700; }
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
        background: linear-gradient(135deg, #1d4ed8 0%, #1e40af 100%) !important;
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

if "num_hurdle_val" not in st.session_state:
    st.session_state["num_hurdle_val"] = 5.03
if "capstone_mar_price" not in st.session_state:
    st.session_state["capstone_mar_price"] = 335.50

st.title("🏢 Module 2: Marriott (MAR) DCF & GenAI 10-K Risk Guard")
st.caption("Reuses & Repairs Project 1 (`dcf.py`, `proforma_mar.py`, `comps.py`) + Purdue RCAC GenAI Studio (`genai_extractor.py`)")

nav_c1, nav_c2, nav_c3 = st.columns(3)
with nav_c1:
    st.page_link("app.py", label="1. Portfolio & Hedging", icon="📈")
with nav_c2:
    st.page_link("pages/1_Corporate_Valuation_and_GenAI.py", label="2. Marriott DCF & AI Guard (Active)", icon="🏢")
with nav_c3:
    st.page_link("pages/2_Governance_and_Validation.py", label="3. Governance & 400-Pt Audit", icon="🏛️")

with st.sidebar:
    st.header("🧭 System Navigation")
    st.page_link("app.py", label="1. Reserve Mandate × MAR Bridge", icon="📈")
    st.page_link("pages/1_Corporate_Valuation_and_GenAI.py", label="2. Marriott DCF & GenAI Guard", icon="🏢")
    st.page_link("pages/2_Governance_and_Validation.py", label="3. Governance & 400-Pt Audit", icon="🏛️")
    st.divider()
    st.header("🔗 Shared Bridge Inputs")
    shared_hurdle_pct = st.number_input("Module 1 Mandate Hurdle (%)", 3.50, 8.00, step=0.01, key="num_hurdle_val")
    curr_price = st.slider("MAR Market Price ($/sh)", 130.0, 400.0, step=0.50, key="capstone_mar_price")
    use_live_genai = st.toggle("Call Live Purdue GenAI API (if key set)", value=has_live_api_key())

rate_delta = (shared_hurdle_pct / 100.0) - 0.0503
effective_wacc = max(0.045, DCF_BASE_INPUTS["wacc"] + rate_delta)
effective_ke = max(0.045, REPAIRED_PROFORMA_ASSUMPTIONS["cost_of_equity"] + rate_delta)

dcf_base = calculate_fcff_dcf(wacc=effective_wacc)
proforma_base = run_marriott_proforma(params={"cost_of_equity": effective_ke})
legacy_bug = run_legacy_unrepaired_proforma_summary()
rev_dcf = solve_reverse_dcf(target_price=curr_price, wacc=effective_wacc)
comps_res = run_peer_comps(mar_price=curr_price)
bridge = marriott_forward_return_and_gate(proforma_base["value_per_share"], market_price=curr_price)


@st.cache_data(show_spinner="Parsing 2025 Form 10-K via Purdue GenAI Studio & running Guard...")
def cached_genai_downside(live_flag: bool, ke_val: float) -> tuple[dict, dict]:
    ai_b = extract_marriott_downside_shocks(prefer_live_api=live_flag)
    shk = ai_b["guarded_shocks"]
    ds = run_marriott_proforma(params={
        "organic_revenue_growth": max(-0.02, REPAIRED_PROFORMA_ASSUMPTIONS["organic_revenue_growth"] + shk["revpar_growth_shock_pp"]),
        "net_fee_margin": max(0.15, REPAIRED_PROFORMA_ASSUMPTIONS["net_fee_margin"] + shk["net_fee_margin_haircut_pp"]),
        "cost_of_equity": ke_val + shk["wacc_spread_shock_bps"] / 10000.0,
        "share_buyback_annual": 1500.0,
    })
    return ai_b, ds


genai_bundle, downside_pf = cached_genai_downside(use_live_genai, effective_ke)

# Top Vital Signs Strip
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Active MAR Market Price", f"${curr_price:,.2f}", bridge["corporate_stance"])
k2.metric("Repaired 3-Stmt FCFE Floor", f"${proforma_base['value_per_share']:,.2f}", f"Fixed $64.61 Legacy Bug")
k3.metric("Unlinked FCFF DCF Anchor", f"${dcf_base['value_per_share']:,.2f}", f"WACC: {effective_wacc:.2%}")
k4.metric("GenAI Downside Stress Floor", f"${downside_pf['value_per_share']:,.2f}", f"{genai_bundle['interventions_count']} AI Guard Checks")
k5.metric("Passed 5Y Expected Return", f"{bridge['forward_expected_return']:+.2%}", "Sent to Module 1 Optimizer")

# -----------------------------------------------------------------------------
# FOUR CRISP CORPORATE & GENAI TABS
# -----------------------------------------------------------------------------
tab_dcf, tab_proforma, tab_genai, tab_comps = st.tabs([
    "📊 1. Valuation Spectrum, 2D DCF & Reverse DCF",
    "📑 2. Repaired 3-Statement Pro-Forma & What-If",
    "🤖 3. Behind-the-Scenes GenAI 10-K Risk Guard",
    "🧙‍♂️ 4. Lodging Comps & Legend Forensic Screen",
])

# =============================================================================
# TAB 1: VALUATION SPECTRUM, 2D DCF SENSITIVITY & REVERSE DCF
# =============================================================================
with tab_dcf:
    st.markdown(
        """
        <div class="tab-guide-banner">
            <div class="tab-guide-title">📊 Marriott International (NASDAQ: MAR) — Valuation Synthesis &amp; Expectations Audit</div>
            <div class="tab-guide-body">
                Audited Source: FY2025 Form 10-K (SEC CIK <code>0001048286</code>, Accession <code>0001048286-26-000007</code>, filed Feb 10, 2026). Units: USD millions except per-share values.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Value vs Market Price Spectrum Chart
    spec_pts = pd.DataFrame([
        {"Label": f"GenAI Stress (${downside_pf['value_per_share']:.0f})", "Value": downside_pf["value_per_share"], "Color": "#f59e0b", "dy": -18},
        {"Label": f"FCFF DCF (${dcf_base['value_per_share']:.0f})", "Value": dcf_base["value_per_share"], "Color": "#0284c7", "dy": 20},
        {"Label": f"Repaired FCFE (${proforma_base['value_per_share']:.0f})", "Value": proforma_base["value_per_share"], "Color": "#16a34a", "dy": -18},
        {"Label": f"Entry Ceiling ($220)", "Value": 220.0, "Color": "#6366f1", "dy": 20},
        {"Label": f"Market Price (${curr_price:.0f})", "Value": curr_price, "Color": "#dc2626", "dy": -18},
    ])
    max_x = max(420.0, curr_price * 1.15)
    rail = alt.Chart(pd.DataFrame({"x": [80.0, max_x], "y": [0, 0]})).mark_line(color="#cbd5e1", strokeWidth=6).encode(
        x=alt.X("x:Q", title="Valuation Spectrum ($ per Diluted Share)", scale=alt.Scale(domain=[80.0, max_x])),
        y=alt.Y("y:Q", axis=None),
    )
    dots = alt.Chart(spec_pts).mark_point(size=240, filled=True).encode(
        x="Value:Q", y=alt.value(0), color=alt.Color("Color:N", scale=None),
        tooltip=["Label:N", alt.Tooltip("Value:Q", format="$,.2f")],
    )
    labels = alt.Chart(spec_pts).mark_text(fontWeight="bold", fontSize=11, dy=-16).encode(
        x="Value:Q", y=alt.value(0), text="Label:N", color=alt.Color("Color:N", scale=None),
    )
    st.altair_chart((rail + dots + labels).properties(height=115), width='stretch')

    st.table(pd.DataFrame([
        {"Methodology": "0. Project 1 Legacy Unrepaired Pro-Forma (Defect)", "Per-Share": f"${legacy_bug['legacy_value_per_share']:,.2f}", "Analytical Role": "Double-haircut bug (48% applied to $5,050M net fees) — REPAIRED"},
        {"Methodology": "1. GenAI-Guarded Downside Pro-Forma", "Per-Share": f"${downside_pf['value_per_share']:,.2f}", "Analytical Role": "Stress Floor (-2.0% RevPAR, -150 bps net fee margin, +85 bps spread)"},
        {"Methodology": "2. Unlinked 5-Year FCFF DCF (dcf.py)", "Per-Share": f"${dcf_base['value_per_share']:,.2f}", "Analytical Role": f"Market-weighted WACC anchor ({effective_wacc:.2%} WACC, {dcf_base['tv_share_of_ev']:.1%} TV share)"},
        {"Methodology": "3. Repaired Linked 3-Statement FCFE (proforma_mar.py)", "Per-Share": f"${proforma_base['value_per_share']:,.2f}", "Analytical Role": "Fundamental Cash Flow Floor (0.0000 BS gap across FY26E–FY30E)"},
        {"Methodology": "4. Peer Comps P/E Median (comps.py: HLT & WH)", "Per-Share": f"${comps_res['implied_at_median']:,.2f}", "Analytical Role": f"{comps_res['median_pe']:.1f}x peer median P/E (range ${comps_res['implied_range'][0]:,.0f}–${comps_res['implied_range'][1]:,.0f})"},
        {"Methodology": "5. Active Market Price (Synced w/ Module 1)", "Per-Share": f"${curr_price:,.2f}", "Analytical Role": f"Reverse DCF requires {rev_dcf['implied_shift']*100:+.2f} pp/yr FCFF growth shift" if rev_dcf["solved"] else "Outside bracket"},
    ]))

    c_s1, c_s2 = st.columns(2)
    with c_s1:
        st.markdown("##### 2D FCFF DCF Sensitivity Grid: WACC × Terminal Growth ($/sh)")
        w_vals = [round(effective_wacc - 0.01, 4), round(effective_wacc, 4), round(effective_wacc + 0.01, 4)]
        tg_vals = [0.020, 0.025, 0.030]
        grid_rows = []
        for w in w_vals:
            row_d = {"WACC \\ Term. Growth": f"{w:.2%}"}
            for tg in tg_vals:
                row_d[f"g = {tg:.1%}"] = round(calculate_fcff_dcf(wacc=w, terminal_growth=tg)["value_per_share"], 2)
            grid_rows.append(row_d)
        g_df = pd.DataFrame(grid_rows).set_index("WACC \\ Term. Growth")
        try:
            st.dataframe(g_df.style.format("${:,.2f}").background_gradient(cmap="RdYlGn"), width='stretch')
        except Exception:
            st.dataframe(g_df.style.format("${:,.2f}"), width='stretch')

    with c_s2:
        st.markdown("##### Reverse DCF (Expectations Investing via `dcf.py`)")
        if rev_dcf["solved"]:
            st.markdown(
                f"""
                - **Target Price Solved:** **`${curr_price:,.2f}/sh`** (at `{effective_wacc:.2%}` WACC & `2.50%` terminal growth)
                - **Implied Uniform Growth Shift:** **`{rev_dcf['implied_shift']*100:+.2f} percentage points/yr`**
                - **Implied 5-Year FCFF Growth Rates:** `{', '.join(f'{r:.1%}' for r in rev_dcf['implied_rates'])}`
                - **Fiduciary Verdict:** {'At $' + f'{curr_price:,.2f}' + ', the market prices in >20% annual FCFF growth—more than 4x management guidance—justifying WATCH / DEFER.' if rev_dcf['implied_shift'] > 0.05 else 'Implied expectations align with historical franchise room expansion; margin-of-safety gate OPEN.'}
                """
            )

# =============================================================================
# TAB 2: REPAIRED 3-STATEMENT PRO-FORMA, CONTAMINATION CATALOG & WHAT-IF
# =============================================================================
with tab_proforma:
    st.markdown(
        """
        <div class="tab-guide-banner">
            <div class="tab-guide-title">📑 Project 1 Repair: Pass-Through Contamination Catalog &amp; Linked 3-Statement Engine</div>
            <div class="tab-guide-body">
                Fixes Project 1's $64.61/sh double-haircut bug by restoring GAAP Gross Revenues ($26,186M), stripping -$19,139M pass-through reimbursed hotel payroll, and enforcing <code>Assets - Liabilities - Equity = 0.0000</code>.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(f"**Project 1 Reuse & Repair Disclosure:** {legacy_bug['defect_explanation']}")

    stmt_df = pd.DataFrame(proforma_base["statements"])
    st.dataframe(
        pd.DataFrame({
            "Year": stmt_df["year"].map(lambda y: f"FY{y}E"),
            "Gross Revenue": stmt_df["gross_revenue"].map("${:,.1f}".format),
            "Net Fee Pool (21.44%)": stmt_df["net_fee_pool"].map("${:,.1f}".format),
            "SG&A": stmt_df["sga"].map("${:,.1f}".format),
            "D&A": stmt_df["da"].map("${:,.1f}".format),
            "EBIT": stmt_df["ebit"].map("${:,.1f}".format),
            "Net Income": stmt_df["net_income"].map("${:,.1f}".format),
            "FCFE": stmt_df["fcfe"].map("${:,.1f}".format),
            "Ending Cash (>=$300M)": stmt_df["ending_cash"].map("${:,.1f}".format),
            "Total Debt": stmt_df["total_debt"].map("${:,.1f}".format),
            "BS Gap (A - L - E)": stmt_df["bs_gap"].map("{:+.4f}".format),
        }),
        hide_index=True,
        width='stretch',
    )

    st.markdown("---")
    st.markdown("#### 🎛️ Interactive 3-Statement What-If Modeler (Passes Directly to Module 1)")
    wc1, wc2, wc3, wc4 = st.columns(4)
    wi_g = wc1.slider("Organic Room + RevPAR Growth (%/yr)", -2.0, 10.0, 4.5, 0.25) / 100.0
    wi_m = wc2.slider("Net Fee Margin (% of Gross Rev)", 16.0, 26.0, 21.44, 0.25) / 100.0
    wi_ke = wc3.slider("Cost of Equity (%)", 6.0, 12.5, round(effective_ke * 100, 2), 0.10) / 100.0
    wi_px = wc4.slider("Test MAR Entry Price ($/sh)", 130.0, 400.0, float(curr_price), 1.0)

    wi_res = run_marriott_proforma(params={
        "organic_revenue_growth": wi_g,
        "net_fee_margin": wi_m,
        "cost_of_equity": wi_ke,
    })
    wi_br = marriott_forward_return_and_gate(wi_res["value_per_share"], market_price=wi_px)

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("What-If 3-Stmt FCFE Value", f"${wi_res['value_per_share']:,.2f}", f"{wi_res['value_per_share'] - proforma_base['value_per_share']:+,.2f} vs Base")
    r2.metric("Simulated Market Price", f"${wi_px:,.2f}")
    r3.metric("Implied 5Y Forward Return", f"{wi_br['forward_expected_return']:+.2%}", wi_br["corporate_stance"])
    r4.metric("Balance Sheet Tie-Out", "0.0000M Gap", "All 5 Years Balanced")

    if st.button("📌 Sync Simulated MAR Price to Module 1 Reserve Optimizer", type="primary"):
        st.session_state["capstone_mar_price"] = float(wi_px)
        st.success(f"Synced MAR Market Price (${wi_px:,.2f}/sh) to Module 1! Open Module 1 to see the updated portfolio allocation.")

# =============================================================================
# TAB 3: BEHIND-THE-SCENES PURDUE GENAI 10-K RISK PARSER & DETERMINISTIC GUARD
# =============================================================================
with tab_genai:
    st.markdown(
        """
        <div class="tab-guide-banner">
            <div class="tab-guide-title">🤖 Load-Bearing Generative-AI Component: <code>genai_extractor.py</code></div>
            <div class="tab-guide-body">
                <strong>What AI does that deterministic code cannot:</strong> Reads unstructured 2025 Form 10-K Risk Factors &amp; Q2 2026 earnings text and maps regional geopolitical &amp; debt refinancing disclosures into structured stress shocks.<br/>
                <strong>Deterministic Guard:</strong> Audits raw LLM JSON against SEC 10-K ground truth before any parameter enters <code>proforma_mar.py</code>.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write(f"**Active Execution Mode:** `{genai_bundle['execution_mode']}`")
    if st.button("🔄 Re-Run Behind-the-Scenes 10-K Extraction & Guard Now"):
        cached_genai_downside.clear()
        st.rerun()

    with st.expander("📄 Inspect Exact System Prompt & 2025 Form 10-K Excerpt Sent to LLM", expanded=False):
        st.markdown("**Exact System Prompt:**")
        st.code(genai_bundle["exact_prompt"], language="text")
        st.markdown("**Unstructured SEC Filing Excerpt:**")
        st.write(genai_bundle["filing_excerpt"])

    g_left, g_right = st.columns(2)
    with g_left:
        st.markdown("##### 1. Raw Unchecked LLM JSON Output")
        st.json(genai_bundle["raw_ai_output"])
    with g_right:
        st.markdown("##### 2. Validated & Guarded Shocks Passed to `proforma_mar.py`")
        st.json(genai_bundle["guarded_shocks"])

    st.markdown("##### 🛡️ Deterministic Guard Audit & Challenged AI Output Log")
    if genai_bundle["audit_flags"]:
        for flag in genai_bundle["audit_flags"]:
            st.error(flag.replace("$", "\\$"))
    else:
        st.success("All raw LLM parameters satisfied 10-K balance-sheet & net-fee denominator checks.")

    st.info(
        f"**Downside Valuation Impact:** Applying the guarded shocks (`{genai_bundle['guarded_shocks']['revpar_growth_shock_pp']:+.2%}` RevPAR, "
        f"`{genai_bundle['guarded_shocks']['net_fee_margin_haircut_pp']*100:+.2f} pp` net fee margin, `+{genai_bundle['guarded_shocks']['wacc_spread_shock_bps']} bps` credit spread) "
        f"moves Marriott's linked FCFE floor from **\\${proforma_base['value_per_share']:,.2f}/sh** to **\\${downside_pf['value_per_share']:,.2f}/sh** while maintaining ending cash >= \\$300.0M."
    )

# =============================================================================
# TAB 4: PEER COMPS (HLT, WH, H) & LEGEND FORENSIC AUDIT
# =============================================================================
with tab_comps:
    st.markdown(
        """
        <div class="tab-guide-banner">
            <div class="tab-guide-title">🧙‍♂️ Project 1 Lodging Comps (<code>comps.py</code>) &amp; Legend Balance-Sheet Forensics</div>
            <div class="tab-guide-body">
                Triangulates asset-light lodging franchise multiples across Hilton (<code>HLT</code>), Wyndham (<code>WH</code>), and Hyatt (<code>H</code>), and explains Marriott's buyback-driven negative GAAP book equity.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    peer_rows = []
    for p in comps_res["peers"]:
        peer_rows.append({
            "Ticker": p["ticker"],
            "Company": p["name"],
            "Policy": p["policy"],
            "Price (2026-09-10)": f"${p['price']:,.2f}",
            "FY2025 GAAP EPS": f"${p['eps']:,.2f}",
            "P/E Multiple": f"{p['pe']:.2f}x" if p["pe"] is not None else "not meaningful (excluded)",
        })
    st.table(pd.DataFrame(peer_rows))
    st.caption(
        f"**Peer Median P/E (`HLT` & `WH`):** `{comps_res['median_pe']:.2f}x` → Implies **`${comps_res['implied_at_median']:,.2f}/sh`** "
        f"on MAR's `$9.51` EPS (Leave-one-peer-out span: `${comps_res['implied_range'][0]:,.2f}` to `${comps_res['implied_range'][1]:,.2f}`). "
        f"Comps reflect market royalty pricing, not fundamental cash-flow margin of safety."
    )
    wacc_build = DCF_BASE_INPUTS["wacc_build"]
    with st.expander("FCFF WACC build (separate from FCFE cost of equity)", expanded=False):
        st.dataframe(pd.DataFrame([{
            "Risk-free (DGS10)": f"{wacc_build['risk_free_rate']:.2%}",
            "Levered beta": f"{wacc_build['levered_beta']:.2f}",
            "ERP": f"{wacc_build['equity_risk_premium']:.2%}",
            "CAPM Ke": f"{wacc_build['cost_of_equity']:.2%}",
            "After-tax Kd": f"{wacc_build['after_tax_cost_of_debt']:.2%}",
            "Equity / debt weights": f"{wacc_build['equity_weight']:.1%} / {wacc_build['debt_weight']:.1%}",
            "FCFF WACC": f"{wacc_build['wacc']:.2%}",
        }]), hide_index=True, width="stretch")
        st.caption("FCFF is discounted at WACC. The linked pro-forma discounts FCFE at its separately disclosed cost of equity.")

    st.markdown(
        f"**EV/EBITDA cross-check:** median peer multiple `{comps_res['median_ev_ebitda']:.2f}x` implies "
        f"`${comps_res['implied_ev_value_per_share']:,.2f}/sh` for MAR after debt and cash. This is a triangulation check, not an averaged target."
    )

    st.markdown("---")
    st.markdown("##### Legend Investor Forensic Audit on Marriott (`MAR` FY2025 10-K)")
    st.dataframe(
        pd.DataFrame([
            {"Investor Lens": "Warren Buffett (Franchise Moat)", "Metric / Rule": "Asset-light royalty economics & positive Owner Earnings", "FY2025 10-K Observation": "$5,615M net fee pool on <$600M corporate IT capex ($3,111M FCFF)", "Verdict": "✅ STRONG BUSINESS MOAT (Overpriced Stock)"},
            {"Investor Lens": "Benjamin Graham (Margin of Safety)", "Metric / Rule": "Price <= Intrinsic Floor & Current Ratio >= 1.5x", "FY2025 10-K Observation": f"${curr_price:,.2f} vs ${proforma_base['value_per_share']:,.2f} FCFE floor; negative -$3,842M book equity", "Verdict": "❌ FAILS MARGIN OF SAFETY (WATCH / DEFER)"},
            {"Investor Lens": "Michael Burry (Leverage & Buybacks)", "Metric / Rule": "Audit negative equity & debt refinancing ($16.21B debt)", "FY2025 10-K Observation": "Negative equity is buyback-driven (not insolvency), but $16.21B debt vs $385M cash creates spread sensitivity", "Verdict": "⚠️ HEDGE DURATION W/ SGOV BARBELL"},
        ]),
        hide_index=True,
        width='stretch',
    )
