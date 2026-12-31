"""
Metals Dashboard - Stage 2 (simplified 3-tab rebuild)
========================================================
Standalone Streamlit app, its own separate deployment. LME Copper,
Aluminium, Lead, and Zinc, Momentum / Carry / Value only (no Market
Overview, Term Structure, Volume, Statistics, or Portfolio tabs -- those live in the
original Stage 1 dashboard at github.com/kj2741-kj/Metals-Risk-Premia,
untouched). Deliberately simple per spec: MA-crossover momentum only,
Carry V1-V3, Value V1 MA-reversion only. No walk-forward OOS yet.
"""

import os
import sys

import streamlit as st

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO_ROOT)
sys.path.insert(0, os.path.join(_REPO_ROOT, "scripts"))
sys.path.insert(0, os.path.join(_REPO_ROOT, "research"))
sys.path.insert(0, os.path.join(_REPO_ROOT, "research", "configs"))
# 2026-10-31: the Streamlit apps read the latest merged data (29-Oct pull on top of the 24-Sep history), not data/Prices_0924. scripts/rolling_continuous.py reads this env var;
# the research scripts leave it unset and keep their own data folders.
os.environ.setdefault("RP_PRICES_DIR", "Prices_1218")      # 2026-12-25: prices to 2026-12-18 (was Prices_1029_merged)

def _refresh_repo_modules(root=_REPO_ROOT):
    """Streamlit Cloud keeps imported modules alive across a git pull and reloads only files inside the app's own folder, so a push that
    changes a shared module (common_engine, research/*, scripts/*) breaks the running app until someone reboots it. Drop the repo's
    modules when any of their files changed since the last run (and on the first run of a process); the imports below then read the
    current code."""
    current = {}
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None)
        if f and name != "__main__" and os.path.abspath(f).startswith(root + os.sep):
            try:
                current[name] = os.stat(f).st_mtime_ns
            except OSError:
                pass
    previous = getattr(sys, "_rp_module_stamps", None)
    if previous is None or any(previous.get(n, s) != s for n, s in current.items()):
        for name in current:
            sys.modules.pop(name, None)
        sys._rp_module_stamps = dict(current)
    else:
        sys._rp_module_stamps = {**current, **previous}


_refresh_repo_modules()


from common_shared import inject_css, section_header, return_basis_selector, register_geo_inputs
from common_curve_loader import load_curve_simple
from common_engine import (render_momentum_tab, render_carry_tab, render_value_tab, render_skewness_tab,
                           render_comparison_tab)
from rolling_continuous import (get_metal_rolling_f1, reanchor_f1_continuous,
                                 METALS_CONFIG, METALS_FUTURES_FILE, METALS_CALENDAR_FILE)
from rolling_continuous_5td import get_rolling_f1 as get_rolling_f1_5td
from dashboard_portfolio_tab import render_portfolio_tab
import metals as metals_research_cfg

st.set_page_config(
    page_title="Metals Risk Premia - Stage 2",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()

# Data refreshed through 2026-06-30 (data/06-30/Metals_Futures_Curve_Updated.xlsx,
# same "simple" single-header-row format as Energy/Precious). Replaces the older
# "Metals Futures Curve.csv" (Copper LME sheet there stopped 2025-12-31).
CURVE_FILE = METALS_FUTURES_FILE
CALENDAR_FILE = METALS_CALENDAR_FILE

METAL_OPTIONS = {
    "Copper": {"code": "LP", "curve_sheet": METALS_CONFIG["LP"]["price_sheet"], "unit": "/MT"},
    "Aluminium": {"code": "LA", "curve_sheet": METALS_CONFIG["LA"]["price_sheet"], "unit": "/MT"},
    "Lead": {"code": "LL", "curve_sheet": METALS_CONFIG["LL"]["price_sheet"], "unit": "/MT"},
    "Zinc": {"code": "LX", "curve_sheet": METALS_CONFIG["LX"]["price_sheet"], "unit": "/MT"},
}

with st.sidebar:
    st.markdown('<p class="main-title">⚙️ Metals Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="main-subtitle">Stage 2: Momentum, Carry, Value, Skewness</p>', unsafe_allow_html=True)
    st.divider()
    return_basis_selector()
    st.divider()
    metal = st.radio("Metal", list(METAL_OPTIONS.keys()), key="metal_choice")
    st.divider()
    st.markdown("**Rolling Configuration**")
    roll_method = st.selectbox(
        "Rolling Logic",
        ["N days before last trading day", "Nth trading day of the expiry month"],
        index=1, key="metals_roll_method",   # default: Nth trading day of the expiry month (same roll as the research numbers), 2026-10-11
    )
    roll_n = st.number_input("N", min_value=1, max_value=10, value=5, step=1, key="metals_roll_n")
    st.caption("Full 10-tab Stage 1 dashboard (Market Overview, Portfolio, etc.) lives at the original "
               "Metals-Risk-Premia deployment; this is the simplified Stage 2 rebuild, matching the "
               "format used for Energy / Precious Metals / NGL.")

cfg = METAL_OPTIONS[metal]

if roll_method == "N days before last trading day":
    f1_df = get_metal_rolling_f1(cfg["code"], futures_file=CURVE_FILE, calendar_file=CALENDAR_FILE,
                                  verbose=False, config=METALS_CONFIG, roll_day=roll_n)
else:
    f1_df = get_rolling_f1_5td(cfg["code"], futures_file=CURVE_FILE, calendar_file=CALENDAR_FILE,
                                verbose=False, config=METALS_CONFIG, roll_day=roll_n)
if f1_df.empty:
    st.error(f"Could not build F1_continuous for {metal}. Check data/06-30/Metals_Futures_Curve_Updated.xlsx "
             "and the expiry calendar file paths.")
    st.stop()
f1_df = reanchor_f1_continuous(f1_df[f1_df.index.year >= 2006])
f1r, f1c = f1_df["F1_raw"], f1_df["F1_continuous"]
phase = f1_df["Phase"]
register_geo_inputs(f1_df)

curve = load_curve_simple(CURVE_FILE, cfg["curve_sheet"])
curve = curve[curve.index.year >= 2006]

st.markdown(f'<p class="main-title">⚙️ Metals Risk Premia: {metal}</p>', unsafe_allow_html=True)
st.caption(f"Data: {f1r.index[0].date()} to {f1r.index[-1].date()}. "
           "PnL on F1_continuous, TC on F1_raw, active-day Sharpe, no look-ahead.")

tab_mom, tab_carry, tab_val, tab_skew, tab_compare, tab_portfolio = st.tabs(
    ["⚡ Momentum", "📐 Carry", "📏 Value", "📉 Skewness", "🔀 Comparison", "🧮 Portfolio"])

key_prefix = f"metals_{cfg['code']}"

with tab_mom:
    mom_positions = render_momentum_tab(f1r, f1c, metal, cfg["unit"], key_prefix=key_prefix, phase=phase)

with tab_carry:
    carry_positions = render_carry_tab(curve, f1r, f1c, metal, cfg["unit"], key_prefix=key_prefix, phase=phase)

with tab_val:
    contracts = [c for c in curve.columns if c.startswith("F") and int(c[1:]) <= 15]
    value_positions = render_value_tab(curve, f1r, f1c, metal, cfg["unit"], key_prefix=key_prefix,
                                        contracts=contracts, phase=phase)

with tab_skew:
    skew_positions = render_skewness_tab(f1r, f1c, metal, cfg["unit"], key_prefix=key_prefix, phase=phase,
                                       f2r=f1_df["F2_raw"])

with tab_compare:
    render_comparison_tab(f1r, f1c, metal, cfg["unit"], key_prefix=key_prefix, phase=phase,
                           strategy_groups={"Momentum": mom_positions, "Carry": carry_positions,
                                            "Value": value_positions, "Skewness": skew_positions})

with tab_portfolio:
    st.caption("Combines all 4 Metals products (Copper, Aluminium, Lead, Zinc) into one "
               "asset-class-level portfolio, independent of the sidebar's Metal selection above, "
               "which only affects the Momentum/Carry/Value/Skewness/Comparison tabs.")
    render_portfolio_tab(metals_research_cfg, key_prefix="metals_portfolio")
