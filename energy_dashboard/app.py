"""
Petroleum Dashboard - Stage 2   (this folder keeps its old name, energy_dashboard/, so the Streamlit Cloud deployment and its URL do not change)
============================
Standalone Streamlit app, its own separate deployment. WTI Crude, Brent Crude, RBOB Gasoline, Heating Oil ULSD, Gas Oil (ICE Low Sulphur Gasoil, QS; added 2026-11-11): the Petroleum bucket (2026-10-31). Henry Hub moved to the
Gas and Emissions dashboard (pen_dashboard/); Fuel Oil stays out of every dashboard. Momentum / Carry / Value / Skewness, same
format as the Metals Stage 2 rebuild -- reuses the identical shared
engine (common_engine.py) so both dashboards behave identically.

NOTE: ICE Gasoil London (GO), Singapore Jet Kerosene (SJ), and Naphtha
(NFY) are in the source price data but excluded here -- no usable
expiry-calendar coverage in data/06-30/expiry_calendars_20260701.xlsx
to build F1_continuous for them (GO/NFY: zero contracts with expiry
dates; SJ: too sparse, fails to build). See scripts/rolling_continuous.py
ENERGY_CONFIG for details.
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
                                 ENERGY_CONFIG, ENERGY_FUTURES_FILE, ENERGY_CALENDAR_FILE)
from rolling_continuous_5td import get_rolling_f1 as get_rolling_f1_5td
from dashboard_portfolio_tab import render_portfolio_tab
import petroleum as energy_research_cfg     # Petroleum bucket (WTI, Brent, RBOB, Heating Oil, Gas Oil); thin wrapper of configs/energy.py

st.set_page_config(
    page_title="Petroleum Risk Premia - Stage 2",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()

# unit_label: the product's natural pricing unit, used only for the
# TC-per-flip $ display in the sidebar -- has no effect on the Sharpe/PnL math.
# Fuel Oil (FO) removed from this dashboard 2026-08-03 (Singapore Gasoil, QS, was removed too and came back on 2026-11-11 as Gas Oil)
# (user's explicit decision) -- across the product selector, every standalone
# tab, and the Portfolio tab below. Both remain fully intact in research/
# configs/energy.py's own PRODUCTS list and the research pipeline; this is a
# dashboard-display-only exclusion, not an engine change.
PRODUCT_UNITS = {
    "CL": "/bbl", "CO": "/bbl", "XB": "/gal", "HO": "/gal", "QS": "/t",
}
PRODUCT_ORDER = ["CL", "CO", "XB", "HO", "QS"]       # Nat Gas (NG) moved to the Gas and Emissions dashboard on 2026-10-31
ENERGY_PORTFOLIO_EXCLUDED = ()                  # petroleum.PRODUCTS holds exactly the five products above

with st.sidebar:
    st.markdown('<p class="main-title">🛢️ Petroleum Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="main-subtitle">Stage 2: Momentum, Carry, Value, Skewness</p>', unsafe_allow_html=True)
    st.divider()
    return_basis_selector()
    st.divider()
    product_code = st.radio(
        "Product", PRODUCT_ORDER, key="energy_product_choice",
        format_func=lambda c: ENERGY_CONFIG[c]["name"],
    )
    st.divider()
    st.markdown("**Rolling Configuration**")
    roll_method = st.selectbox(
        "Rolling Logic",
        ["N days before last trading day", "Nth trading day of the expiry month"],
        index=1, key="energy_roll_method",   # default: Nth trading day of the expiry month (same roll as the research numbers), 2026-10-11
    )
    roll_n = st.number_input("N", min_value=1, max_value=10, value=5, step=1, key="energy_roll_n")
    st.caption("Petroleum bucket: WTI, Brent, RBOB Gasoline, Heating Oil, Gas Oil (ICE Low Sulphur Gasoil). Henry Hub natural gas moved to the Gas and Emissions "
               "dashboard on 2026-10-31. GO (ICE Gasoil London), SJ (Jet Kerosene) and NFY (Naphtha) have no usable expiry-calendar "
               "coverage; Fuel Oil is excluded from every dashboard (it remains in the underlying research "
               "config). Same Momentum/Carry/Value/Skewness format as the Metals and Precious Metals dashboards.")

cfg = ENERGY_CONFIG[product_code]
unit = PRODUCT_UNITS[product_code]

if roll_method == "N days before last trading day":
    f1_df = get_metal_rolling_f1(product_code, futures_file=ENERGY_FUTURES_FILE,
                                  calendar_file=ENERGY_CALENDAR_FILE, verbose=False,
                                  config=ENERGY_CONFIG, roll_day=roll_n)
else:
    f1_df = get_rolling_f1_5td(product_code, futures_file=ENERGY_FUTURES_FILE,
                                calendar_file=ENERGY_CALENDAR_FILE, verbose=False,
                                config=ENERGY_CONFIG, roll_day=roll_n)
if f1_df.empty:
    st.error(f"Could not build F1_continuous for {cfg['name']}.")
    st.stop()
f1_df = reanchor_f1_continuous(f1_df[f1_df.index.year >= 2006])
f1r, f1c = f1_df["F1_raw"], f1_df["F1_continuous"]
phase = f1_df["Phase"]
register_geo_inputs(f1_df)

curve = load_curve_simple(ENERGY_FUTURES_FILE, cfg["price_sheet"])
curve = curve[curve.index.year >= 2006]

st.markdown(f'<p class="main-title">🛢️ Petroleum Risk Premia: {cfg["name"]}</p>', unsafe_allow_html=True)
st.caption(f"Data: {f1r.index[0].date()} to {f1r.index[-1].date()}. "
           "PnL on F1_continuous, TC on F1_raw, active-day Sharpe, no look-ahead.")

tab_mom, tab_carry, tab_val, tab_skew, tab_compare, tab_portfolio = st.tabs(
    ["⚡ Momentum", "📐 Carry", "📏 Value", "📉 Skewness", "🔀 Comparison", "🧮 Portfolio"])

key_prefix = f"energy_{product_code}"

with tab_mom:
    mom_positions = render_momentum_tab(f1r, f1c, cfg["name"], unit, key_prefix=key_prefix, phase=phase)

with tab_carry:
    carry_positions = render_carry_tab(curve, f1r, f1c, cfg["name"], unit, key_prefix=key_prefix, phase=phase)

with tab_val:
    contracts = [c for c in curve.columns if c.startswith("F") and c[1:].isdigit() and int(c[1:]) <= 15]
    value_positions = render_value_tab(curve, f1r, f1c, cfg["name"], unit, key_prefix=key_prefix,
                                        contracts=contracts, phase=phase)

with tab_skew:
    skew_positions = render_skewness_tab(f1r, f1c, cfg["name"], unit, key_prefix=key_prefix, phase=phase,
                                       f2r=f1_df["F2_raw"])

with tab_compare:
    render_comparison_tab(f1r, f1c, cfg["name"], unit, key_prefix=key_prefix, phase=phase,
                           strategy_groups={"Momentum": mom_positions, "Carry": carry_positions,
                                            "Value": value_positions, "Skewness": skew_positions})

with tab_portfolio:
    st.caption("Combines the 5 Petroleum products (WTI, Brent, RBOB, Heating Oil, Gas Oil) into one "
               "bucket-level portfolio, independent of the sidebar's Product selection above, "
               "which only affects the Momentum/Carry/Value/Skewness/Comparison tabs. Does not "
               "include the StatArb sleeve (the 8-spread cross-asset book, shared with NGL, which still uses Henry Hub); "
               "this tab covers Momentum, Carry, Carry momentum, Value and Skewness only.")
    render_portfolio_tab(energy_research_cfg, key_prefix="energy_portfolio",
                          excluded_products=ENERGY_PORTFOLIO_EXCLUDED)
