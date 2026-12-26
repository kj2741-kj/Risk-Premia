"""
Reusable Portfolio tab for the asset-class dashboards.

Two parts. Reference Strategies: the six locked, officially reported
strategy configurations (Momentum, Carry F1-F3, Carry F1-F13, CarryMom
F1-F3, CarryMom F1-F13, Value), shown read-only as a comparison baseline.
Portfolio Construction: a single draft spanning all four strategy families
(Momentum, Carry, Carry momentum, Value), each off by default. Toggling a
family on reveals its own editable leg list; leaving a family off excludes
it entirely. One Add Portfolio button combines whichever families are
toggled on -- equal-weighted at the return level if more than one -- into
a new, named, comparable entry, then resets the draft.

A year-range slider, a performance-metrics card section styled like the
standalone Momentum/Carry/Value tabs, and a cumulative equity chart draw
from the combined pool of reference strategies, the reference EW Portfolio,
and every custom portfolio the user has added.

Built on research/engine.py's log-return methodology rather than
common_engine.py's dollar-PnL convention, because portfolio construction
requires unit-normalized returns to combine legs, products, and strategies
correctly (see project_risk_premia_research_framework memory #16).
Consequently, the figures on this tab will not reconcile exactly with the
dollar-PnL Momentum, Carry, Value, and Comparison tabs elsewhere on the same
dashboard; the tab discloses this to the user directly.

Piloted on Metals (metals_dashboard/app.py). render_portfolio_tab() takes an
asset-class config module (research/configs/metals.py, or a future sibling
precious.py, energy.py, or ngl.py exposing the same interface: PRODUCTS,
load_curve(product), load_f1_series_logret(product), and the ex-ante
MOMENTUM_*, CARRY_*, and VALUE_* constants) plus a key_prefix for Streamlit
widget keys. Nothing here is Metals-specific, so the remaining three
dashboards can add the same tab later by importing their own config.

Combine-method roadmap: Equal Weight, Inverse Vol (rolling, trailing-
vol-window reweighting -- see combine_returns() in research/engine.py),
Risk Parity (rolling Equal Risk Contribution over the full covariance
matrix -- see research/risk_parity.py), and Dynamic Risk Parity (rolling
EWMA-vol/EWMA-covariance inverse-vol weighting with shrinkage and a
volatility target -- see research/drp.py) are all exposed for portfolio-level
combination -- the reference-strategy aggregate and any custom Portfolio
Construction entry, via one shared selector (_combine_sleeves() below).
Leg-level combination within one strategy family (combine_positions())
stays equal-weight only; reweighting raw position signs, rather than
realized returns, is a different and not-yet-implemented question.
"""

from __future__ import annotations

import os
import sys
import uuid

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

_REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
_RESEARCH_DIR = os.path.join(_REPO_ROOT, "research")
_RESEARCH_CONFIGS_DIR = os.path.join(_RESEARCH_DIR, "configs")
for _p in (_REPO_ROOT, _RESEARCH_DIR, _RESEARCH_CONFIGS_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from common_shared import CHART_LAYOUT, dollar100_curve, metric_card, section_header, show_dollar_chart  # noqa: E402
from engine import (combine_positions, combine_returns, exec_shift,  # noqa: E402
                     log_return_daily, raw_signal_carry_v1, raw_signal_carry_v2,
                     raw_signal_carrymom, raw_signal_momentum, raw_signal_skewness, raw_signal_value)
from carry_zsum import carry_slope_change, carry_z, combined_carry_signal, combined_carrymom_signal, summed_signal  # noqa: E402  (2026-10-13: V2 legs are combined by summing z-scores, see research/carry_zsum.py)
from risk_parity import rolling_erc_combine  # noqa: E402
from drp import rolling_drp_combine  # noqa: E402
from netting import (inverse_vol_weights, combine_with_weights, apply_schedule,  # noqa: E402
                     netted_strategy_portfolio)

COMBINE_METHODS = ["Equal Weight", "Inverse Vol", "Risk Parity (ERC, rolling)", "Dynamic Risk Parity (DRP, rolling)"]

FAR_NEAR_OPTIONS = [f"F{i}" for i in range(1, 16)]
CARRY_TYPES = ["V1 - Carry slope", "V2 - Z-score on carry slope", "V3 - Carry momentum"]
V2_TYPE = "V2 - Z-score on carry slope"

FAMILY_ORDER = ["Momentum", "Carry", "CarryMom", "Value", "Skewness"]
FAMILY_TITLE = {"Momentum": "Momentum", "Carry": "Carry", "CarryMom": "Carry momentum", "Value": "Value",
                "Skewness": "Skewness"}
# Skewness (added 2026-10-12, Fernandez-Perez, Fuertes and Miffre 2021 Table 1, time-series form): window and lag
# are the research settings (Analysis/Skewness_Research.html); a config may override via SKEWNESS_WINDOW / SKEWNESS_SHIFT_N.
SKEWNESS_WINDOW_DEFAULT = 252
# "Value": 1, changed from 2 -- user's decision 2026-08-04: shift_n=1 is now the locked
# default for every strategy family, project-wide. See research/configs/metals.py's
# VALUE_SHIFT_N comment for the full rationale.
DEFAULT_SHIFT_N = {"Momentum": 1, "Carry": 1, "CarryMom": 1, "Value": 1, "Skewness": 1}

PALETTE = ["#B87333", "#C9A84C", "#3D8F8A", "#5BAD72", "#B85450",
           "#A07898", "#6A6460", "#9BAAB3", "#7A8E9A", "#C8D0D8"]


# Data loading. This is the one genuinely expensive step (Excel parsing plus
# roll-adjustment across every product), so it is cached and the rest of the
# tab recomputes freely on every widget interaction.

@st.cache_data(show_spinner="Loading asset-class data for Portfolio tab...")
def _load_products(_cfg, cfg_name: str, excluded_products: tuple[str, ...] = ()):
    """Load curve and log-return F1 series for every product in
    _cfg.PRODUCTS, then truncate all of them to the common date window
    across products (the latest start, the earliest end). This matches the
    convention already used by research/run_regime_table.py's build_table(),
    so the figures here are directly comparable to the regime-table results
    already reported elsewhere. `cfg_name` is a plain string so Streamlit's
    cache has something hashable to key on; the leading underscore on `_cfg`
    tells it to skip hashing the module object itself.

    `excluded_products`, if given, drops those product names from this
    dashboard-layer view only -- `_cfg.PRODUCTS` itself (and therefore the
    research pipeline / run_regime_table.py) is untouched. A tuple, not a
    list, so it stays hashable for @st.cache_data's key.
    """
    data = {}
    for product in _cfg.PRODUCTS:
        if product in excluded_products:
            continue
        f1 = _cfg.load_f1_series_logret(product)
        curve = _cfg.load_curve(product)
        data[product] = {"f1r": f1["F1_raw"], "log_price": f1["log_price"],
                          "phase": f1["Phase"], "curve": curve}

    common_start = max(d["f1r"].index.min() for d in data.values())
    common_end = min(d["f1r"].index.max() for d in data.values())
    for d in data.values():
        d["f1r"] = d["f1r"].loc[common_start:common_end]
        d["log_price"] = d["log_price"].loc[common_start:common_end]
        d["phase"] = d["phase"].loc[common_start:common_end]
        d["curve"] = d["curve"].loc[common_start:common_end]
    return data, common_start, common_end


# Leg construction, shared by the reference strategies and the draft sleeves.

def _new_leg(family: str, near: str = "F1", far: str = "F3") -> dict:
    leg_id = uuid.uuid4().hex[:8]
    if family == "Momentum":
        return {"leg_id": leg_id, "fast": 5, "slow": 60}
    if family == "Carry":
        return {"leg_id": leg_id, "type": "V2 - Z-score on carry slope", "near": near, "far": far,
                "zwindow": 252, "horizon": 20}
    if family == "CarryMom":
        return {"leg_id": leg_id, "near": near, "far": far, "horizon": 20}
    if family == "Value":
        return {"leg_id": leg_id, "contract": "F3", "lookback": 1260, "threshold": 0.10}
    if family == "Skewness":
        return {"leg_id": leg_id, "window": SKEWNESS_WINDOW_DEFAULT}
    raise ValueError(f"Unknown family {family!r}")


def _build_reference_strategies(cfg) -> list[dict]:
    """The six locked, officially reported strategy configurations. Fixed
    and read-only: not a starting point to edit in place, so the numbers
    already reported elsewhere for this asset class always stay
    reproducible on this tab."""
    instances = [{
        "id": "mom", "family": "Momentum", "label": "Momentum",
        "legs": [{"leg_id": uuid.uuid4().hex[:8], "fast": f, "slow": s} for f, s in cfg.MOMENTUM_PAIRS],
        "shift_n": cfg.MOMENTUM_SHIFT_N, "combine_method": "equal_weight",
    }]
    for near, far in cfg.CARRY_TENOR_PAIRS:
        instances.append({
            "id": f"carry_{near}{far}", "family": "Carry", "label": f"Carry ({near}-{far})",
            # 2026-10-13: V2 is the default and the reference Carry is V2 only (as in the dashboards since 10 Oct); the tenor pairs are combined by summing z-scores
            "legs": [
                {"leg_id": uuid.uuid4().hex[:8], "type": "V2 - Z-score on carry slope", "near": near, "far": far,
                 "zwindow": cfg.CARRY_ZSCORE_WINDOW, "horizon": cfg.CARRY_MOMENTUM_HORIZON},
            ],
            "shift_n": cfg.CARRY_SHIFT_N, "combine_method": "equal_weight",
        })
    for near, far in cfg.CARRY_TENOR_PAIRS:
        instances.append({
            "id": f"carrymom_{near}{far}", "family": "CarryMom", "label": f"CarryMom ({near}-{far})",
            "legs": [{"leg_id": uuid.uuid4().hex[:8], "near": near, "far": far,
                      "horizon": cfg.CARRY_MOMENTUM_HORIZON}],
            "shift_n": cfg.CARRY_MOMENTUM_SHIFT_N, "combine_method": "equal_weight",
        })
    instances.append({
        "id": "value", "family": "Value", "label": "Value",
        "legs": [{"leg_id": uuid.uuid4().hex[:8], "contract": cfg.VALUE_CONTRACT,
                  "lookback": cfg.VALUE_LOOKBACK_DAYS, "threshold": cfg.VALUE_THRESHOLD}],
        "shift_n": cfg.VALUE_SHIFT_N, "combine_method": "equal_weight",
    })
    instances.append({
        "id": "skew", "family": "Skewness", "label": "Skewness",
        "legs": [{"leg_id": uuid.uuid4().hex[:8], "window": getattr(cfg, "SKEWNESS_WINDOW", SKEWNESS_WINDOW_DEFAULT)}],
        "shift_n": getattr(cfg, "SKEWNESS_SHIFT_N", DEFAULT_SHIFT_N["Skewness"]), "combine_method": "equal_weight",
    })
    return instances


def _default_sleeve(family: str) -> dict:
    """A blank, disabled draft sleeve for one strategy family. `enabled`
    starts False and `legs` starts empty -- a family contributes nothing to
    the portfolio being built until the user explicitly switches it on."""
    return {
        "family": family, "enabled": False, "legs": [],
        "shift_n": DEFAULT_SHIFT_N[family], "combine_method": "equal_weight",
        "shared_tenor": True if family in ("Carry", "CarryMom") else None,
    }


def _reference_leg_seed(cfg, family: str) -> list[dict]:
    """The official reference leg configuration for one family, used to
    pre-fill a draft sleeve the moment it is switched on -- so toggling a
    family on and clicking Add Portfolio with no further edits reproduces
    that family's own reference strategy exactly, directly answering "can I
    just add from the reference strategies". Carry and Carry momentum use
    the FIRST locked tenor pair (matching "Carry (F1-F3)"/"CarryMom
    (F1-F3)"); a second tenor variant, where the asset class has one, stays
    available as its own reference row for comparison, not as a second
    slot within one portfolio -- a portfolio has at most one Carry sleeve
    and one Carry momentum sleeve at a time, by design."""
    if family == "Momentum":
        return [{"leg_id": uuid.uuid4().hex[:8], "fast": f, "slow": s} for f, s in cfg.MOMENTUM_PAIRS]
    near, far = cfg.CARRY_TENOR_PAIRS[0] if getattr(cfg, "CARRY_TENOR_PAIRS", None) else ("F1", "F3")
    if family == "Carry":
        return [
            {"leg_id": uuid.uuid4().hex[:8], "type": "V2 - Z-score on carry slope", "near": near, "far": far,
             "zwindow": cfg.CARRY_ZSCORE_WINDOW, "horizon": cfg.CARRY_MOMENTUM_HORIZON},
        ]
    if family == "CarryMom":
        return [{"leg_id": uuid.uuid4().hex[:8], "near": near, "far": far,
                 "horizon": cfg.CARRY_MOMENTUM_HORIZON}]
    if family == "Value":
        return [{"leg_id": uuid.uuid4().hex[:8], "contract": cfg.VALUE_CONTRACT,
                 "lookback": cfg.VALUE_LOOKBACK_DAYS, "threshold": cfg.VALUE_THRESHOLD}]
    if family == "Skewness":
        return [{"leg_id": uuid.uuid4().hex[:8], "window": getattr(cfg, "SKEWNESS_WINDOW", SKEWNESS_WINDOW_DEFAULT)}]
    raise ValueError(f"Unknown family {family!r}")


def _reference_shift_n(cfg, family: str) -> int:
    return {"Momentum": cfg.MOMENTUM_SHIFT_N, "Carry": cfg.CARRY_SHIFT_N,
            "CarryMom": cfg.CARRY_MOMENTUM_SHIFT_N, "Value": cfg.VALUE_SHIFT_N,
            "Skewness": getattr(cfg, "SKEWNESS_SHIFT_N", DEFAULT_SHIFT_N["Skewness"])}[family]


def _blank_draft() -> dict:
    return {family: _default_sleeve(family) for family in FAMILY_ORDER}


def _safe_index(options: list, value, fallback: int = 0) -> int:
    return options.index(value) if value in options else fallback


# Signal dispatch.

def _leg_raw_signal(family: str, leg: dict, product_data: dict) -> pd.Series:
    """Dispatch one leg to its raw-signal formula.

    A leg with a required field still unset is skipped rather than raised
    on, so an incompletely configured leg never crashes the app; it simply
    contributes nothing until completed.
    """
    curve, f1r = product_data["curve"], product_data["f1r"]
    if family == "Momentum":
        fast, slow = leg.get("fast"), leg.get("slow")
        if fast is None or slow is None:
            return pd.Series(dtype=float)
        return raw_signal_momentum(f1r, int(fast), int(slow))
    if family == "Carry":
        near, far = leg.get("near"), leg.get("far")
        if near is None or far is None:
            return pd.Series(dtype=float)
        leg_type = leg.get("type", "V1 - Carry slope")
        if leg_type == "V1 - Carry slope":
            return raw_signal_carry_v1(curve, near, far)
        if leg_type == "V2 - Z-score on carry slope":
            return raw_signal_carry_v2(curve, near, far, int(leg.get("zwindow") or 252))
        if leg_type == "V3 - Carry momentum":
            horizon = leg.get("horizon")
            if horizon is None:
                return pd.Series(dtype=float)
            return raw_signal_carrymom(curve, near, far, int(horizon))
        return pd.Series(dtype=float)
    if family == "CarryMom":
        near, far, horizon = leg.get("near"), leg.get("far"), leg.get("horizon")
        if near is None or far is None or horizon is None:
            return pd.Series(dtype=float)
        return raw_signal_carrymom(curve, near, far, int(horizon))
    if family == "Value":
        contract, lookback, threshold = leg.get("contract"), leg.get("lookback"), leg.get("threshold")
        if contract is None or lookback is None or threshold is None:
            return pd.Series(dtype=float)
        lb_ = int(lookback)   # 2026-11-01: same minimum history as the Final Research Dashboard (two years at most), see common_engine.VALUE_MIN_PERIODS_CAP
        return raw_signal_value(curve, contract, lb_, float(threshold), min_periods=min(max(lb_ // 2, min(lb_, 60)), 504))
    if family == "Skewness":
        window = leg.get("window")
        if window is None:
            return pd.Series(dtype=float)
        return raw_signal_skewness(product_data["log_price"], int(window))
    raise ValueError(f"Unknown family {family!r}")


def _leg_z(leg: dict, product_data: dict) -> pd.Series:
    """Raw (unsigned) V2 z-score of one Carry leg, for combining several V2 legs by SUMMING z-scores (2026-10-13). Empty if the leg is not a complete V2 leg."""
    near, far = leg.get("near"), leg.get("far")
    if leg.get("type") != V2_TYPE or near is None or far is None:
        return pd.Series(dtype=float)
    return carry_z(product_data["curve"], near, far, int(leg.get("zwindow") or 252))


def _instance_product_raw_signal(instance: dict, product_data: dict) -> pd.Series:
    """Pre-shift combined raw signal for one strategy family on one product --
    the leg-combination step shared by _instance_product_returns, exposed
    separately so a caller can combine this signal further with ANOTHER
    instance's raw signal before a single execution shift is applied (e.g.
    Combined Carry's across-tenor-pair combination, which must average two
    tenor pairs' raw composite signals, shift ONCE, then compute PnL --
    not average two tenor pairs' already-shifted PnL series)."""
    if not instance["legs"]:
        return pd.Series(dtype=float)
    legs = instance["legs"]
    v2_legs = [leg for leg in legs if instance["family"] == "Carry" and leg.get("type") == V2_TYPE]
    if len(v2_legs) >= 2:
        # Two or more V2 legs in one Carry sleeve: SUM their z-scores into ONE combined V2 signal (sign of the sum, last signal kept if a z-score is
        # missing). V1 / V3 legs stay sign legs and are averaged with it as before.
        zs = [z for z in (_leg_z(leg, product_data) for leg in v2_legs) if not z.empty]
        raws = [_leg_raw_signal(instance["family"], leg, product_data) for leg in legs if leg not in v2_legs]
        raws = [r for r in raws if not r.empty]
        if zs:
            raws.append(summed_signal(zs, product_data["log_price"].index))
    elif instance["family"] == "CarryMom" and len(legs) >= 2:
        # Two or more Carry-momentum legs in one sleeve: SUM their raw slope changes into ONE signal (sign of the sum, last signal kept if a value is missing).
        parts = [carry_slope_change(product_data["curve"], leg["near"], leg["far"], int(leg["horizon"]))
                 for leg in legs if leg.get("near") is not None and leg.get("far") is not None and leg.get("horizon") is not None]
        parts = [p_ for p_ in parts if not p_.empty]
        raws = [summed_signal(parts, product_data["log_price"].index)] if parts else []
    else:
        raws = [_leg_raw_signal(instance["family"], leg, product_data) for leg in legs]
        raws = [r for r in raws if not r.empty]
    if not raws:
        return pd.Series(dtype=float)
    return raws[0] if len(raws) == 1 else combine_positions(raws, instance.get("combine_method", "equal_weight"))


def _instance_product_returns(instance: dict, product_data: dict, tc_bps: int, _pos_out: list | None = None) -> tuple[pd.Series, pd.Series]:
    """Gross and net daily log-return contribution of one strategy family
    (a reference strategy or a draft sleeve) on one product. `_pos_out` (2026-11-15): if a list is given, the position series is appended to it
    (product-level netting of the cost needs the positions)."""
    empty = pd.Series(dtype=float)
    combo = _instance_product_raw_signal(instance, product_data)
    if combo.empty:
        return empty, empty
    pos = exec_shift(combo, int(instance["shift_n"])).fillna(0)
    if _pos_out is not None:
        _pos_out.append(pos)
    return log_return_daily(pos, product_data["log_price"], tc_bps, product_data["phase"])


def _instance_asset_returns(instance: dict, data: dict, tc_bps: int, detail: dict | None = None) -> tuple[pd.Series, pd.Series]:
    """Gross and net asset-class-level return for one strategy family,
    equal-weighted across every product in `data`. `detail` (2026-11-15): if a dict is given it is filled with the per-product
    nets, positions and phases, for product-level netting (research/netting.py)."""
    grosses, nets = [], []
    for product, product_data in data.items():
        po = []
        g, n = _instance_product_returns(instance, product_data, tc_bps, po)
        if not n.empty:
            grosses.append(g)
            nets.append(n)
            if detail is not None:
                detail.setdefault("nets", {})[product] = n
                detail.setdefault("pos", {})[product] = po[0]
                detail.setdefault("phase", {})[product] = product_data["phase"]
    empty = pd.Series(dtype=float)
    gross_agg = combine_returns(grosses, "equal_weight") if grosses else empty
    net_agg = combine_returns(nets, "equal_weight") if nets else empty
    return gross_agg, net_agg


def _per_product_pairs(cfg) -> bool:
    """True for Precious Metals and Agriculture (2026-10-13): their Carry / Carry-Momentum use the short pair F1-F2 plus a long pair that differs by product
    (cfg.CARRY_LONG_FAR_BY_PRODUCT, e.g. Gold F1-F7, Corn F1-F6), as in the Final dashboard; cfg.carry_pairs(product) gives each product's list.
    A bucket whose pairs differ by product in another way sets PER_PRODUCT_CARRY_PAIRS (NGL: Naphtha has F2-F4 only)."""
    return hasattr(cfg, "carry_pairs") and bool(getattr(cfg, "CARRY_LONG_FAR_BY_PRODUCT", None) or getattr(cfg, "PER_PRODUCT_CARRY_PAIRS", False))


def _combined_tenor_family_returns(family: str, cfg, tenor_instances: list[dict],
                                    data: dict, tc_bps: int, detail: dict | None = None) -> tuple[pd.Series, pd.Series]:
    """Signal-level Combined Carry / Combined CarryMom (Dimil's construction,
    Methodology doc Section 7): for each product, equal-weight this asset
    class's Carry tenor pairs' raw (pre-shift) composite signals into ONE
    combined raw signal, apply the execution shift ONCE to that combined
    result, then compute PnL -- NOT a return-level average of each tenor
    pair's own already-shifted, already-PnL'd series (that was tonight's
    earlier, incorrect version; this one is verified to reproduce Dimil's
    real Metals numbers exactly). `tenor_instances` are this family's
    per-tenor-pair reference instances (e.g. "Carry (F1-F3)", "Carry
    (F1-F13)"), each contributing one raw composite signal per product."""
    shift_n = cfg.CARRY_SHIFT_N if family == "Carry" else cfg.CARRY_MOMENTUM_SHIFT_N
    grosses, nets = [], []
    for product, product_data in data.items():
        if _per_product_pairs(cfg):
            # Precious Metals / Agriculture: each product's own tenor pairs (short F1-F2 plus its long pair), summed z-scores for Carry, summed slope changes for CarryMom
            pairs_p = [(str(n_), str(f_)) for n_, f_ in cfg.carry_pairs(product)]
            idx = product_data["log_price"].index
            if family == "Carry":
                combo, _, _ = combined_carry_signal(product_data["curve"], pairs_p, cfg.CARRY_ZSCORE_WINDOW, ("V2",), idx)
            else:
                combo, _ = combined_carrymom_signal(product_data["curve"], pairs_p, cfg.CARRY_MOMENTUM_HORIZON, idx)
            if combo.empty:
                continue
        elif family == "Carry":
            # 2026-10-13: V1 legs of all tenor pairs form ONE signal (sign-vote across the pairs, as before); the V2 legs form ONE signal by SUMMING their
            # z-scores across the pairs; the two (plus any other leg type, as one group) are averaged with equal weight, so V1 and V2 keep their 50/50 balance.
            v1, v2z, other = [], [], []
            for inst in tenor_instances:
                for leg in inst["legs"]:
                    t = leg.get("type", "V1 - Carry slope")
                    if t == V2_TYPE:
                        z = _leg_z(leg, product_data)
                        if not z.empty:
                            v2z.append(z)
                    else:
                        r_ = _leg_raw_signal("Carry", leg, product_data)
                        if not r_.empty:
                            (v1 if t == "V1 - Carry slope" else other).append(r_)
            groups = [g_[0] if len(g_) == 1 else combine_positions(g_, "equal_weight") for g_ in (v1, other) if g_]
            if v2z:
                groups.append(summed_signal(v2z, product_data["log_price"].index))
            if not groups:
                continue
            combo = groups[0] if len(groups) == 1 else combine_positions(groups, "equal_weight")
        elif family == "CarryMom":
            # 2026-10-13: the tenor pairs' raw slope changes are SUMMED, then the sign (last signal kept if a value is missing)
            parts = [carry_slope_change(product_data["curve"], leg["near"], leg["far"], int(leg["horizon"]))
                     for inst in tenor_instances for leg in inst["legs"]
                     if leg.get("near") is not None and leg.get("far") is not None and leg.get("horizon") is not None]
            parts = [p_ for p_ in parts if not p_.empty]
            if not parts:
                continue
            combo = summed_signal(parts, product_data["log_price"].index)
        else:
            raws = [_instance_product_raw_signal(inst, product_data) for inst in tenor_instances]
            raws = [r for r in raws if not r.empty]
            if not raws:
                continue
            combo = raws[0] if len(raws) == 1 else combine_positions(raws, "equal_weight")
        pos = exec_shift(combo, shift_n).fillna(0)
        g, n = log_return_daily(pos, product_data["log_price"], tc_bps, product_data["phase"])
        if not n.empty:
            grosses.append(g)
            nets.append(n)
            if detail is not None:
                detail.setdefault("nets", {})[product] = n
                detail.setdefault("pos", {})[product] = pos
                detail.setdefault("phase", {})[product] = product_data["phase"]
    empty = pd.Series(dtype=float)
    gross_agg = combine_returns(grosses, "equal_weight") if grosses else empty
    net_agg = combine_returns(nets, "equal_weight") if nets else empty
    return gross_agg, net_agg


@st.cache_data(show_spinner="Computing reference strategy returns...")
def _compute_reference_returns(_cfg, cfg_name: str, tc_bps: int,
                                excluded_products: tuple[str, ...] = ()) -> tuple[dict[str, pd.Series], dict[str, pd.Series]]:
    """Gross/net return series for all six locked reference strategies.

    These never change for a given tc_bps (the six configurations are
    fixed, read-only), so recomputing them on every rerun -- including
    reruns triggered by something unrelated, like ticking a checkbox in
    the draft below -- was pure waste. `cfg_name`/`tc_bps`/`excluded_products`
    are the cache key; `_cfg`'s leading underscore tells Streamlit to skip
    hashing the module object itself, same convention as _load_products().
    `excluded_products` is forwarded to `_load_products()` -- see its
    docstring for what it does.
    """
    reference_strategies = _build_reference_strategies(_cfg)
    data, _, _ = _load_products(_cfg, cfg_name, excluded_products)
    gross: dict[str, pd.Series] = {}
    net: dict[str, pd.Series] = {}
    detail: dict[str, dict] = {}       # 2026-11-15: per-product nets / positions / phases for product-level netting
    for instance in reference_strategies:
        d = {}
        g, n = _instance_asset_returns(instance, data, tc_bps, d)
        if not n.empty:
            gross[instance["label"]] = g
            net[instance["label"]] = n
            detail[instance["label"]] = d
    return gross, net, detail


def _window_metrics(gross: pd.Series, net: pd.Series, yr_start: int, yr_end: int, geometric: bool = True) -> dict:
    """Sharpe, annualized return, vol, and max drawdown over [yr_start, yr_end],
    in the same shape as common_engine.py's pos_metrics_generic() so the
    metric cards read the same way as the standalone tabs. Once returns are
    equal-weighted across products, "active day" is no longer a single
    well-defined concept (a day can be active for one product and flat for
    another), so vol takes the place of the standalone tabs' "% Flat" card.
    """
    def _slice(s):
        return s[(s.index.year >= yr_start) & (s.index.year <= yr_end)].dropna()

    def _true_ann_vol(s):
        """True compounded annual return and true annualized volatility of
        SIMPLE returns, not log-return figures -- see research/
        run_regime_table.py::_metrics for the full derivation of both."""
        if len(s) > 20 and s.std(ddof=1) > 0:
            if not geometric:
                # Arithmetic basis: mean simple daily return x 252, no compounding
                r = np.expm1(s)
                return float(r.mean() * 252 * 100), float(r.std(ddof=1) * np.sqrt(252) * 100)
            log_ann = float(s.mean() * 252)
            ann = float((np.exp(log_ann) - 1) * 100)
            vol = float(np.expm1(s).std(ddof=1) * np.sqrt(252) * 100)
            return ann, vol
        return np.nan, np.nan

    def _sharpe(ann_pct, vol_pct):
        """IR from the SAME true-% ann/vol (same units) -- see
        research/run_regime_table.py::_metrics for the full rationale."""
        return float(ann_pct / vol_pct) if pd.notna(vol_pct) and vol_pct > 0 else np.nan

    g, n = _slice(gross), _slice(net)
    gross_ann, gross_vol = _true_ann_vol(g)
    ann, vol = _true_ann_vol(n)
    # True value-based drawdown, not log-space peak-to-trough -- see
    # research/run_regime_table.py::_metrics for the full derivation.
    if geometric:
        cum = n.cumsum()
        value = np.exp(cum)
        mdd = float((value / value.cummax() - 1).min() * 100) if len(cum) else np.nan
    else:
        # Arithmetic basis: additive equity (cumulative sum of simple returns), drawdown in % points
        cum = np.expm1(n).cumsum()
        mdd = float((cum - cum.cummax()).min() * 100) if len(cum) else np.nan
    return dict(gross=_sharpe(gross_ann, gross_vol), net=_sharpe(ann, vol), ann=ann, vol=vol, mdd=mdd)


def _fmt(x, fmt_spec: str) -> str:
    return "N/A" if x is None or (isinstance(x, float) and np.isnan(x)) else fmt_spec.format(x)


def _describe_leg(family: str, leg: dict) -> str:
    """Plain-text summary of one leg's parameters, for the read-only
    display of a reference strategy."""
    if family == "Momentum":
        return f"MA crossover, fast={leg.get('fast')}, slow={leg.get('slow')}"
    if family == "Carry":
        leg_type = leg.get("type", "V1 - Carry slope")
        text = f"{leg_type} ({leg.get('near')}-{leg.get('far')})"
        if leg_type == "V2 - Z-score on carry slope":
            text += f", z-window={leg.get('zwindow')}"
        elif leg_type == "V3 - Carry momentum":
            text += f", horizon={leg.get('horizon')}"
        return text
    if family == "CarryMom":
        return f"Carry momentum ({leg.get('near')}-{leg.get('far')}), horizon={leg.get('horizon')}"
    if family == "Value":
        return (f"contract={leg.get('contract')}, lookback={leg.get('lookback')}d, "
                f"threshold=+-{leg.get('threshold')}")
    if family == "Skewness":
        return f"Minus rolling skewness of daily log returns, window={leg.get('window')}d (long if negative skew)"
    return str(leg)


def _render_reference_strategy(instance: dict) -> None:
    """Read-only card for one of the six locked reference strategies."""
    with st.expander(instance["label"], expanded=False):
        for leg in instance["legs"]:
            st.markdown(f"- {_describe_leg(instance['family'], leg)}")
        st.caption(f"Execution lag (shift_n): {instance['shift_n']}  |  Combine legs via: Equal Weight")


def _render_combined_reference_card(label: str, tenor_pairs: list[tuple[str, str]], note: str, extra: str = "") -> None:
    """Read-only card for a Combined Carry / Combined CarryMom reference row --
    equal-weight of the per-tenor-pair legs it's built from."""
    with st.expander(label, expanded=False):
        for near, far in tenor_pairs:
            st.markdown(f"- {note} ({near}-{far})")
        if extra:
            st.markdown(f"- plus each product's long pair: {extra}")
        st.caption("Combine tenor pairs via: sum of z-scores, then the sign" if "z-score" in note else "Combine tenor pairs via: sum of slope changes, then the sign" if "slope changes" in note else "Combine tenor pairs via: Equal Weight")


# Leg rendering (shared by every editable leg list -- currently only the
# Portfolio Construction draft's sleeves).

def _render_leg(family: str, leg: dict, key_prefix: str,
                 shared_near: str | None, shared_far: str | None) -> bool:
    """Render one leg's parameter widgets inline. Returns True if its
    Remove button was clicked."""
    uses_shared = shared_near is not None

    if family == "Momentum":
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1:
            leg["fast"] = st.number_input("Fast MA", min_value=1, max_value=500,
                                           value=int(leg.get("fast", 5)), step=1, key=f"{key_prefix}_fast")
        with c2:
            leg["slow"] = st.number_input("Slow MA", min_value=2, max_value=500,
                                           value=int(leg.get("slow", 60)), step=1, key=f"{key_prefix}_slow")
        with c3:
            st.write("")
            return st.button("Remove", key=f"{key_prefix}_rm", use_container_width=True)

    if family == "Carry":
        widths = [2, 1.6, 1] if uses_shared else [2, 1.3, 1.3, 1.6, 1]
        cols = st.columns(widths)
        i = 0
        with cols[i]:
            leg_type = st.selectbox("Type", CARRY_TYPES,
                                     index=_safe_index(CARRY_TYPES, leg.get("type", V2_TYPE)),
                                     key=f"{key_prefix}_type")
            leg["type"] = leg_type
        i += 1
        if uses_shared:
            leg["near"], leg["far"] = shared_near, shared_far
        else:
            with cols[i]:
                leg["near"] = st.selectbox("Near", FAR_NEAR_OPTIONS,
                                            index=_safe_index(FAR_NEAR_OPTIONS, leg.get("near", "F1")),
                                            key=f"{key_prefix}_near")
            i += 1
            with cols[i]:
                leg["far"] = st.selectbox("Far", FAR_NEAR_OPTIONS,
                                           index=_safe_index(FAR_NEAR_OPTIONS, leg.get("far", "F3"), fallback=2),
                                           key=f"{key_prefix}_far")
            i += 1
        with cols[i]:
            if leg_type == "V2 - Z-score on carry slope":
                leg["zwindow"] = st.number_input("Z-Window", min_value=20, max_value=756,
                                                  value=int(leg.get("zwindow") or 252), step=1,
                                                  key=f"{key_prefix}_zwindow")
            elif leg_type == "V3 - Carry momentum":
                leg["horizon"] = st.number_input("Horizon", min_value=1, max_value=252,
                                                  value=int(leg.get("horizon") or 20), step=1,
                                                  key=f"{key_prefix}_horizon")
            else:
                st.caption("No additional parameter for V1 - Carry slope.")
        i += 1
        with cols[i]:
            st.write("")
            return st.button("Remove", key=f"{key_prefix}_rm", use_container_width=True)

    if family == "CarryMom":
        widths = [2.5, 1] if uses_shared else [1.6, 1.6, 1.6, 1]
        cols = st.columns(widths)
        i = 0
        if uses_shared:
            leg["near"], leg["far"] = shared_near, shared_far
        else:
            with cols[i]:
                leg["near"] = st.selectbox("Near", FAR_NEAR_OPTIONS,
                                            index=_safe_index(FAR_NEAR_OPTIONS, leg.get("near", "F1")),
                                            key=f"{key_prefix}_near")
            i += 1
            with cols[i]:
                leg["far"] = st.selectbox("Far", FAR_NEAR_OPTIONS,
                                           index=_safe_index(FAR_NEAR_OPTIONS, leg.get("far", "F3"), fallback=2),
                                           key=f"{key_prefix}_far")
            i += 1
        with cols[i]:
            leg["horizon"] = st.number_input("Horizon", min_value=1, max_value=252,
                                              value=int(leg.get("horizon", 20)), step=1,
                                              key=f"{key_prefix}_horizon")
        i += 1
        with cols[i]:
            st.write("")
            return st.button("Remove", key=f"{key_prefix}_rm", use_container_width=True)

    if family == "Value":
        c1, c2, c3, c4 = st.columns([1.4, 1.6, 1.6, 1])
        with c1:
            leg["contract"] = st.selectbox("Contract", FAR_NEAR_OPTIONS,
                                            index=_safe_index(FAR_NEAR_OPTIONS, leg.get("contract", "F3"), fallback=2),
                                            key=f"{key_prefix}_contract")
        with c2:
            leg["lookback"] = st.number_input("Lookback (days)", min_value=20, max_value=2520,
                                               value=int(leg.get("lookback", 1260)), step=1,
                                               key=f"{key_prefix}_lookback")
        with c3:
            leg["threshold"] = st.number_input("Threshold", min_value=0.0, max_value=1.0,
                                                value=float(leg.get("threshold", 0.10)), step=0.01,
                                                format="%.2f", key=f"{key_prefix}_threshold")
        with c4:
            st.write("")
            return st.button("Remove", key=f"{key_prefix}_rm", use_container_width=True)

    if family == "Skewness":
        c1, c2 = st.columns([4, 1])
        with c1:
            leg["window"] = st.number_input("Window (days)", min_value=20, max_value=1000,
                                             value=int(leg.get("window", SKEWNESS_WINDOW_DEFAULT)), step=1,
                                             key=f"{key_prefix}_window")
        with c2:
            st.write("")
            return st.button("Remove", key=f"{key_prefix}_rm", use_container_width=True)

    raise ValueError(f"Unknown family {family!r}")


def _render_draft_sleeve(sleeve: dict, cfg, key_prefix: str) -> None:
    """Render one family's slot in the Portfolio Construction draft: an
    Include toggle, and -- once toggled on -- its editable leg list,
    pre-filled with that family's reference configuration so the family can
    be added exactly as reported with no further edits. A family left off
    contributes nothing when Add Portfolio is clicked."""
    family = sleeve["family"]
    with st.container(border=True):
        enabled = st.checkbox(f"Include {FAMILY_TITLE[family]}", value=sleeve["enabled"],
                               key=f"{key_prefix}_enabled")
        sleeve["enabled"] = enabled
        if not enabled:
            return

        if not sleeve["legs"]:
            sleeve["legs"] = _reference_leg_seed(cfg, family)
            sleeve["shift_n"] = _reference_shift_n(cfg, family)

        st.caption("Pre-filled with the reference parameters for this family; edit below to "
                   "customize, or leave as-is to use it exactly as reported.")

        shared_near = shared_far = None
        if family in ("Carry", "CarryMom"):
            shared = st.checkbox("Shared tenor pair across legs (uncheck to set near/far per leg)",
                                  value=bool(sleeve.get("shared_tenor", True)), key=f"{key_prefix}_shared")
            sleeve["shared_tenor"] = shared
            if shared:
                default_near = sleeve["legs"][0].get("near", "F1")
                default_far = sleeve["legs"][0].get("far", "F3")
                sc1, sc2 = st.columns(2)
                with sc1:
                    shared_near = st.selectbox("Near", FAR_NEAR_OPTIONS,
                                                index=_safe_index(FAR_NEAR_OPTIONS, default_near),
                                                key=f"{key_prefix}_near")
                with sc2:
                    shared_far = st.selectbox("Far", FAR_NEAR_OPTIONS,
                                               index=_safe_index(FAR_NEAR_OPTIONS, default_far, fallback=2),
                                               key=f"{key_prefix}_far")

        st.caption("Each leg below is averaged into this family's composite signal.")
        leg_to_remove = None
        for leg in sleeve["legs"]:
            if _render_leg(family, leg, key_prefix=f"{key_prefix}_leg_{leg['leg_id']}",
                            shared_near=shared_near, shared_far=shared_far):
                leg_to_remove = leg["leg_id"]
        if leg_to_remove is not None:
            sleeve["legs"] = [leg for leg in sleeve["legs"] if leg["leg_id"] != leg_to_remove]
            st.rerun()

        if st.button("Add leg", key=f"{key_prefix}_addleg"):
            sleeve["legs"].append(_new_leg(family, shared_near or "F1", shared_far or "F3"))
            st.rerun()

        sleeve["shift_n"] = st.number_input("Execution lag (shift_n)", min_value=0, max_value=5,
                                             value=int(sleeve["shift_n"]), step=1, key=f"{key_prefix}_shift")


def _next_portfolio_number(key_prefix: str) -> int:
    counter_key = f"{key_prefix}_portfolio_counter"
    n = st.session_state.get(counter_key, 1)
    st.session_state[counter_key] = n + 1
    return n


def _apply_weight_schedule(returns_by_name: dict[str, pd.Series], weights_over_time: pd.DataFrame) -> pd.Series:
    """Apply an already-solved weight schedule (from rolling_erc_combine's
    second return value) to a second dict of return series sharing the
    same names -- used so gross returns are weighted by the SAME
    risk-parity schedule decided from net returns, rather than solving ERC
    a second time on gross (risk allocation should be decided on the
    tradeable, cost-inclusive series; gross is only for reporting)."""
    names = list(weights_over_time.columns)
    aligned = pd.concat([returns_by_name[k].reindex(weights_over_time.index).fillna(0.0)
                          for k in names], axis=1, keys=names)
    return pd.Series((aligned.values * weights_over_time.values).sum(axis=1), index=weights_over_time.index)


def _combine_sleeves(gross_by_name: dict[str, pd.Series], net_by_name: dict[str, pd.Series],
                      combine_method: str, vol_window: int = 63,
                      tilt: float = 0.0, detail: dict | None = None, tc_bps: int = 5) -> tuple[pd.Series, pd.Series]:
    """Combine several strategies' gross/net return series under the selected UI method.

    Risk Parity and Dynamic Risk Parity both solve weights on the tradeable NET series only,
    then apply that exact schedule to gross via _apply_weight_schedule -- risk allocation
    should be decided on the cost-inclusive series, not a second, independent solve on gross.
    Equal Weight is also the fallback with fewer than two series, since none of the weighting
    schemes have anything to weight in that case (matches each method's own single-series
    pass-through/fallback).

    `tilt` only applies to Risk Parity (0 = pure ERC, the default; see
    risk_parity.sharpe_tilted_budget for what higher values do) and is ignored by the other
    methods, including Dynamic Risk Parity, which has no tilt concept of its own (inverse-vol
    weighting only, no risk-contribution solve to tilt)."""
    if len(net_by_name) < 2:
        return (combine_returns(list(gross_by_name.values()), "equal_weight"),
                combine_returns(list(net_by_name.values()), "equal_weight"))
    if detail is not None and all(k in detail and detail[k] for k in net_by_name):
        # 2026-11-15: product-level netting of the cost (research/netting.py). Weights are solved on the standalone strategy series exactly as below;
        # each product then trades only the change in its net position across the strategies, with those weights. Gross is unchanged.
        det = {k: detail[k] for k in net_by_name}
        if combine_method == "Inverse Vol":
            w = inverse_vol_weights(list(net_by_name.values()), vol_window)
            adj = netted_strategy_portfolio(det, w.set_axis(list(net_by_name), axis=1), tc_bps)
            return (combine_returns(list(gross_by_name.values()), "inverse_vol", vol_window=vol_window),
                    combine_with_weights([adj[k] for k in net_by_name], w))
        if combine_method in ("Risk Parity (ERC, rolling)", "Dynamic Risk Parity (DRP, rolling)"):
            if combine_method == "Risk Parity (ERC, rolling)":
                _, W = rolling_erc_combine(net_by_name, tilt=tilt)
            else:
                _, W = rolling_drp_combine(net_by_name)
            adj = netted_strategy_portfolio(det, W, tc_bps)
            return _apply_weight_schedule(gross_by_name, W), apply_schedule(adj, W)
        adj = netted_strategy_portfolio(det, None, tc_bps)
        return (combine_returns(list(gross_by_name.values()), "equal_weight"),
                combine_returns([adj[k] for k in net_by_name], "equal_weight"))
    if combine_method == "Inverse Vol":
        return (combine_returns(list(gross_by_name.values()), "inverse_vol", vol_window=vol_window),
                combine_returns(list(net_by_name.values()), "inverse_vol", vol_window=vol_window))
    if combine_method == "Risk Parity (ERC, rolling)":
        net_combined, weights_over_time = rolling_erc_combine(net_by_name, tilt=tilt)
        gross_combined = _apply_weight_schedule(gross_by_name, weights_over_time)
        return gross_combined, net_combined
    if combine_method == "Dynamic Risk Parity (DRP, rolling)":
        net_combined, weights_over_time = rolling_drp_combine(net_by_name)
        gross_combined = _apply_weight_schedule(gross_by_name, weights_over_time)
        return gross_combined, net_combined
    return (combine_returns(list(gross_by_name.values()), "equal_weight"),
            combine_returns(list(net_by_name.values()), "equal_weight"))


def _reset_sleeve_widget_state(family: str, key_prefix: str) -> None:
    """Reset one family's FIXED widget keys (checkbox, shift, shared-tenor,
    near/far) to their default values, so the draft's data reset is also
    genuinely reflected on screen. Streamlit widgets keep their last value
    by `key` regardless of the `value=`/`index=` argument passed on a later
    rerun, so reassigning the sleeve dict alone would leave the checkbox
    still showing checked.

    Deliberately SETS these keys rather than deleting them (`st.session_
    state[key] = default`, not `.pop(key)`) -- per-leg widget keys are left
    alone entirely and are never reset here. Two reasons: (1) a fresh leg
    always gets a brand-new random leg_id (see _new_leg), so its widget key
    has never been seen before and naturally starts at its own default --
    there is nothing stale to fix; (2) deleting a widget's session_state
    entry in the same run that widget was previously rendered, immediately
    followed by st.rerun(), was found to break Streamlit's own AppTest
    harness (KeyError deep inside its widget-state bookkeeping, not in this
    module) -- setting a value ahead of a widget's next instantiation is
    the standard, safe pattern; deleting mid-lifecycle is not."""
    fam_prefix = f"{key_prefix}_draft_{family}"
    st.session_state[f"{fam_prefix}_enabled"] = False
    st.session_state[f"{fam_prefix}_shift"] = DEFAULT_SHIFT_N[family]
    if family in ("Carry", "CarryMom"):
        st.session_state[f"{fam_prefix}_shared"] = True
        st.session_state[f"{fam_prefix}_near"] = "F1"
        st.session_state[f"{fam_prefix}_far"] = "F3"


def render_portfolio_tab(cfg, key_prefix: str, excluded_products: tuple[str, ...] = ()) -> None:
    """Render the full Portfolio tab for one asset class.

    `key_prefix` should be stable and asset-class-level, not tied to
    whichever single product a sidebar radio has selected elsewhere on the
    page, because this tab always combines across every product in
    cfg.PRODUCTS (minus `excluded_products`, if any).

    `excluded_products`: product names (matching cfg.PRODUCTS' own strings)
    to drop from this dashboard/portfolio view only -- cfg.PRODUCTS itself,
    and therefore the research pipeline, is untouched. Use this to hide a
    product from one dashboard's tabs without removing it from the engine.
    """
    st.caption(
        "Log-return methodology (research/engine.py), not the dollar-PnL convention used by the "
        "Momentum, Carry, Value, and Comparison tabs above. This is deliberate: strategies, "
        "products, and asset classes can only be combined into a portfolio without a "
        "price-level-scale distortion in log-return terms. Figures here will not reconcile "
        "exactly with those other tabs."
    )

    data, common_start, common_end = _load_products(cfg, cfg.ASSET_CLASS, excluded_products)
    st.caption(f"Common data window across all {len(data)} {cfg.ASSET_CLASS} products: "
               f"{common_start.date()} to {common_end.date()}.")

    tc_bps = st.number_input("Transaction cost (bps, round-trip)", min_value=0, max_value=50,
                              value=5, step=1, key=f"{key_prefix}_pf_tcbps")

    combine_method = st.selectbox(
        "Combine strategies via", COMBINE_METHODS, index=0, key=f"{key_prefix}_pf_combine_method",
        help="Applies to both the reference-strategy aggregate below and any portfolio you "
             "build in Portfolio Construction. Equal Weight: fixed equal capital split. "
             "Inverse Vol: reweights every day using each strategy's own trailing realized vol "
             "(lower-vol strategies get more weight), ignoring correlation. Risk Parity (ERC): "
             "each strategy contributes equal RISK, solved from the full rolling covariance "
             "matrix and rebalanced every ~21 trading days from the trailing 252 days. Dynamic "
             "Risk Parity (DRP): inverse-EWMA-vol weighting (20-day half-life vol, 60-day "
             "half-life covariance, correlations shrunk 50% toward zero), rescaled to match "
             "Equal Weight's own full-sample volatility, rebalanced every ~21 trading days. All "
             "four are identical with only one strategy enabled.")
    vol_window = 63
    if combine_method == "Inverse Vol":
        vol_window = st.number_input(
            "Inverse-vol lookback (trading days)", min_value=5, max_value=252,
            value=63, step=1, key=f"{key_prefix}_pf_vol_window")

    return_tilt = 0.0
    if combine_method == "Risk Parity (ERC, rolling)":
        return_tilt = st.slider(
            "Return tilt", min_value=0.0, max_value=1.0, value=0.0, step=0.05,
            key=f"{key_prefix}_pf_return_tilt",
            help="0 = pure Equal Risk Contribution (risk only, no return awareness). Sliding "
                 "up blends in a risk budget proportional to each sleeve's own trailing Sharpe "
                 "(same rolling window as the covariance, never looking ahead); a weak or "
                 "negative-Sharpe sleeve still keeps a small floor of risk budget rather than "
                 "being fully excluded, so even tilt=1 stays diversified, not concentrated in "
                 "a single sleeve. Trailing Sharpe over any one rolling window is a genuinely "
                 "noisy estimate, and this does not guarantee a higher return; it only tilts risk "
                 "toward whichever sleeve looked stronger recently.")

    section_header("Reference strategies")
    st.caption("The officially reported parameter set for this asset class, shown here for "
               "comparison. Read-only; use Portfolio Construction below to combine them: "
               "switching a family on there pre-fills it with these exact same parameters.")

    per_product_pairs = _per_product_pairs(cfg)
    has_multi_tenor = len(getattr(cfg, "CARRY_TENOR_PAIRS", [])) >= 2 or per_product_pairs
    separate_tenor_carry = False
    if has_multi_tenor and not per_product_pairs:
        separate_tenor_carry = st.checkbox(
            "Treat Carry / Carry momentum tenor pairs as separate strategies",
            value=False, key=f"{key_prefix}_pf_separate_tenor",
            help="Off (default): this asset class's two Carry tenor pairs are equal-weighted "
                 "into one Combined Carry row, and the two CarryMom tenor pairs into one "
                 "Combined CarryMom row: four reference strategies total (Momentum, "
                 "Combined Carry, Combined CarryMom, Value). On: show each tenor pair as "
                 "its own row instead: six total (Momentum, Carry x2, CarryMom x2, Value); "
                 "this project's original convention. Applies to the reference strategies "
                 "below, the strategy pickers further down, and the reference-strategy "
                 "portfolio aggregate.")

    if per_product_pairs:
        st.caption(getattr(cfg, "CARRY_CAPTION", None) or "Carry and Carry momentum for this asset class combine the short pair F1-F2 with a long pair that differs by product ("
                   + ", ".join(f"{p_} F1-{f_}" for p_, f_ in cfg.CARRY_LONG_FAR_BY_PRODUCT.items()) + "), as in the Final dashboard.")
    reference_strategies = _build_reference_strategies(cfg)
    if separate_tenor_carry or not has_multi_tenor:
        for instance in reference_strategies:
            _render_reference_strategy(instance)
    else:
        by_id = {inst["id"]: inst for inst in reference_strategies}
        _render_reference_strategy(by_id["mom"])
        _long = ", ".join(f"{p_} F1-{f_}" for p_, f_ in getattr(cfg, "CARRY_LONG_FAR_BY_PRODUCT", {}).items()) if per_product_pairs else ""
        _render_combined_reference_card("Combined Carry", cfg.CARRY_TENOR_PAIRS, "Carry V2 (z-scores summed across the pairs)", _long)
        _render_combined_reference_card("Combined CarryMom", cfg.CARRY_TENOR_PAIRS, "Carry momentum (slope changes summed across the pairs)", _long)
        _render_reference_strategy(by_id["value"])
        _render_reference_strategy(by_id["skew"])

    section_header("Portfolio construction")
    st.caption("Switch on whichever strategy families belong in this portfolio. Each one "
               "pre-fills with its reference parameters above; leave it as-is to add that "
               "reference strategy directly, or edit its legs to customize. One family alone "
               f"becomes a single-strategy portfolio; several together are combined via "
               f"{combine_method} (set above). Add Portfolio saves the "
               "current draft as a new, comparable entry and clears the draft for the next one.")

    draft_key = f"{key_prefix}_pf_draft"
    reset_pending_key = f"{key_prefix}_pf_draft_reset_pending"

    # Apply any reset requested by a PREVIOUS run's Add Portfolio click here,
    # before any draft widget below is instantiated this run. Clearing a
    # widget's session_state entry in the very same run that widget was
    # rendered (then immediately st.rerun()-ing) is not a safe sequence --
    # deferring the actual clear to the top of the NEXT run, ahead of
    # rendering, keeps every widget's state deleted before it is ever
    # touched in that run rather than mid-lifecycle.
    if st.session_state.get(reset_pending_key):
        for family in FAMILY_ORDER:
            _reset_sleeve_widget_state(family, key_prefix)
        st.session_state[draft_key] = _blank_draft()
        st.session_state[reset_pending_key] = False

    if draft_key not in st.session_state:
        st.session_state[draft_key] = _blank_draft()
    draft: dict = st.session_state[draft_key]

    for family in FAMILY_ORDER:
        _render_draft_sleeve(draft[family], cfg, key_prefix=f"{key_prefix}_draft_{family}")

    portfolios_key = f"{key_prefix}_pf_portfolios"
    st.session_state.setdefault(portfolios_key, [])

    if st.button("Add Portfolio", key=f"{key_prefix}_add_portfolio", type="primary"):
        enabled_sleeves = [draft[f] for f in FAMILY_ORDER if draft[f]["enabled"] and draft[f]["legs"]]
        if not enabled_sleeves:
            st.warning("Switch on at least one strategy family with at least one leg before adding a portfolio.")
        else:
            gross_by_name, net_by_name, sleeve_names, detail_by_name = {}, {}, [], {}
            for sleeve in enabled_sleeves:
                d = {}
                g, n = _instance_asset_returns(sleeve, data, tc_bps, d)
                if not n.empty:
                    label = FAMILY_TITLE[sleeve["family"]]
                    gross_by_name[label] = g
                    net_by_name[label] = n
                    detail_by_name[label] = d
                    sleeve_names.append(label)
            if not net_by_name:
                st.warning("No valid output from the selected families; check leg parameters "
                           "(a tenor pair or contract that does not exist in the curve data "
                           "returns an empty series).")
            else:
                gross_combined, net_combined = _combine_sleeves(
                    gross_by_name, net_by_name, combine_method, vol_window, tilt=return_tilt,
                    detail=detail_by_name, tc_bps=tc_bps)
                method_note = (f"{combine_method}, tilt={return_tilt:.2f}"
                               if combine_method == "Risk Parity (ERC, rolling)" and return_tilt > 0
                               else combine_method)
                n = _next_portfolio_number(key_prefix)
                st.session_state[portfolios_key].append({
                    "label": f"Portfolio {n}", "sleeves": sleeve_names, "combine_method": method_note,
                    "gross": gross_combined, "net": net_combined,
                })
                st.session_state[reset_pending_key] = True
                st.rerun()

    portfolios: list[dict] = st.session_state[portfolios_key]
    if portfolios:
        section_header("Your portfolios")
        to_remove = None
        for i, p in enumerate(portfolios):
            c1, c2 = st.columns([5, 1])
            with c1:
                method_note = p.get("combine_method", "Equal Weight")
                st.markdown(f"**{p['label']}**: {' + '.join(p['sleeves'])}  \n"
                            f"<span style='color:#7A7068;font-size:0.82rem'>{method_note}</span>",
                            unsafe_allow_html=True)
            with c2:
                if st.button("Remove", key=f"{key_prefix}_pfremove_{i}", use_container_width=True):
                    to_remove = i
        if to_remove is not None:
            portfolios.pop(to_remove)
            st.rerun()

    raw_gross, raw_net, raw_detail = _compute_reference_returns(cfg, cfg.ASSET_CLASS, tc_bps, excluded_products)

    # "Combined Carry" alternative construction (added 2026-08-04, corrected to signal-level
    # 2026-08-04): equal-weight this asset class's two Carry tenor pairs' raw signals into one
    # Combined Carry row, and the two CarryMom tenor pairs' raw signals into one Combined
    # CarryMom row, shifting once -- Dimil's construction from Research_Dashboard_CombinedCarry
    # .html / Methodology doc Section 7, verified to reproduce his real Metals numbers exactly
    # (see research/_validate_signal_combine.py). This is now the DEFAULT view (four reference
    # strategies: Momentum, Combined Carry, Combined CarryMom, Value); the `separate_tenor_carry`
    # checkbox above switches back to the original six-row breakdown. Only meaningful with >=2
    # Carry tenor pairs, so this always falls through to the raw six-row set for Precious Metals
    # (one pair only, nothing to combine).
    if raw_net and has_multi_tenor and not separate_tenor_carry:
        by_id = {inst["id"]: inst for inst in reference_strategies}
        carry_tenor_instances = [by_id[f"carry_{near}{far}"] for near, far in cfg.CARRY_TENOR_PAIRS
                                  if f"carry_{near}{far}" in by_id]
        carrymom_tenor_instances = [by_id[f"carrymom_{near}{far}"] for near, far in cfg.CARRY_TENOR_PAIRS
                                     if f"carrymom_{near}{far}" in by_id]
        if len(carry_tenor_instances) == len(cfg.CARRY_TENOR_PAIRS) and \
           len(carrymom_tenor_instances) == len(cfg.CARRY_TENOR_PAIRS):
            cc_det, ccm_det = {}, {}
            cc_gross, cc_net = _combined_tenor_family_returns("Carry", cfg, carry_tenor_instances, data, tc_bps, cc_det)
            ccm_gross, ccm_net = _combined_tenor_family_returns("CarryMom", cfg, carrymom_tenor_instances, data, tc_bps, ccm_det)
            instance_detail = {"Momentum": raw_detail.get("Momentum"), "Combined Carry": cc_det, "Combined CarryMom": ccm_det,
                               "Value": raw_detail.get("Value"), "Skewness": raw_detail.get("Skewness")}
            instance_gross = {"Momentum": raw_gross["Momentum"], "Combined Carry": cc_gross,
                               "Combined CarryMom": ccm_gross, "Value": raw_gross["Value"]}
            instance_net = {"Momentum": raw_net["Momentum"], "Combined Carry": cc_net,
                             "Combined CarryMom": ccm_net, "Value": raw_net["Value"]}
            if "Skewness" in raw_net:
                instance_gross["Skewness"] = raw_gross["Skewness"]
                instance_net["Skewness"] = raw_net["Skewness"]
        else:
            instance_gross, instance_net = dict(raw_gross), dict(raw_net)
            instance_detail = dict(raw_detail)
    else:
        instance_gross, instance_net = dict(raw_gross), dict(raw_net)
        instance_detail = dict(raw_detail)

    if instance_net:
        # Stable key, deliberately NOT combine_method-dependent (was
        # f"{combine_method} Portfolio (all reference strategies)" until
        # 2026-09-23): that made switching the "Combine strategies via"
        # dropdown mint a brand-new dict key every time, so the sticky
        # `applied` selection state below (which only updates on "Refresh
        # Results") silently fell back to metric_labels[0] ("Momentum") for
        # the metric cards and dropped the aggregate row out of `shown`
        # entirely -- the dropdown recomputed DRP/ERC correctly under the
        # hood, but the chart and cards kept showing whatever unaffected
        # individual strategy happened to still match the stale sticky
        # state, silently reverting instead of erroring. Keeping this key
        # fixed lets `applied["metric_strategy"]`/`applied["shown"]` keep
        # pointing at the SAME row across a combine_method switch, so the
        # existing selection just updates in place.
        agg_label = "Portfolio (all reference strategies)"
        # Skewness (added 2026-10-12) is kept OUT of the original aggregate so that row still reproduces
        # the four-strategy numbers reported before; a separate row below adds it as a fifth sleeve.
        core_gross = {k: v for k, v in instance_gross.items() if k != "Skewness"}
        core_net = {k: v for k, v in instance_net.items() if k != "Skewness"}
        agg_gross, agg_net = _combine_sleeves(core_gross, core_net, combine_method, vol_window,
                                               tilt=return_tilt, detail=instance_detail, tc_bps=tc_bps)
        skew_agg = None
        if "Skewness" in instance_net:
            skew_agg = _combine_sleeves(instance_gross, instance_net, combine_method, vol_window,
                                         tilt=return_tilt, detail=instance_detail, tc_bps=tc_bps)
        instance_gross[agg_label] = agg_gross
        instance_net[agg_label] = agg_net
        agg5_label = "Portfolio (all reference strategies + Skewness)"
        if skew_agg is not None:
            instance_gross[agg5_label], instance_net[agg5_label] = skew_agg
        st.caption(f"\"{agg_label}\" (Momentum, Carry, Carry momentum, Value) and \"{agg5_label}\" "
                   f"(the same four plus Skewness) below are currently combined via **{combine_method}** "
                   f"(change it with the \"Combine strategies via\" dropdown above).")

    for p in portfolios:
        instance_gross[p["label"]] = p["gross"]
        instance_net[p["label"]] = p["net"]

    if not instance_net:
        st.warning("No valid strategy output.")
        return

    min_year, max_year = int(common_start.year), int(common_end.year)
    metric_labels = list(instance_net.keys())
    metric_default = portfolios[-1]["label"] if portfolios else metric_labels[0]

    # Everything below reads from `applied`, a snapshot only updated when
    # Refresh Results is clicked -- not from the form's live widget values --
    # so editing a leg or toggling a family elsewhere on the page (which
    # reruns the script, as every Streamlit interaction does) redraws this
    # section with UNCHANGED content instead of recomputing it against
    # whatever the slider/dropdown/multiselect happen to be sitting at
    # mid-adjustment. st.form() is what actually suppresses the rerun for
    # the widgets inside it; `applied` is what the drawing code below reads.
    applied_key = f"{key_prefix}_pf_applied"
    if applied_key not in st.session_state:
        st.session_state[applied_key] = {
            "yr_start": min_year, "yr_end": max_year,
            "metric_strategy": metric_default, "shown": list(metric_labels),
        }
    applied = st.session_state[applied_key]

    section_header("Year range, performance metrics, and cumulative equity")
    st.caption("Adjust the controls below, then click Refresh Results to redraw the chart, "
               "table, and metric cards with the new choices; nothing recomputes until you do.")
    with st.form(key=f"{key_prefix}_pf_results_form"):
        yr_start_input, yr_end_input = st.slider(
            "Year range", min_value=min_year, max_value=max_year,
            value=(applied["yr_start"], applied["yr_end"]), step=1, key=f"{key_prefix}_pf_years")

        default_metric = applied["metric_strategy"] if applied["metric_strategy"] in metric_labels else metric_labels[0]
        metric_strategy_input = st.selectbox(
            "Strategy (for the metric cards below)", metric_labels,
            index=metric_labels.index(default_metric), key=f"{key_prefix}_pf_metric_strategy")

        shown_default = [s for s in applied["shown"] if s in metric_labels] or metric_labels
        shown_input = st.multiselect("Strategies shown (in the chart and table below)", metric_labels,
                                      default=shown_default, key=f"{key_prefix}_pf_shown")

        if st.form_submit_button("Refresh Results", type="primary"):
            st.session_state[applied_key] = {
                "yr_start": yr_start_input, "yr_end": yr_end_input,
                "metric_strategy": metric_strategy_input, "shown": shown_input,
            }
            applied = st.session_state[applied_key]

    yr_start, yr_end = applied["yr_start"], applied["yr_end"]
    metric_strategy = applied["metric_strategy"] if applied["metric_strategy"] in metric_labels else metric_labels[0]
    shown = [s for s in applied["shown"] if s in metric_labels] or metric_labels

    section_header("Performance metrics")
    basis = st.radio("Return basis", ["Geometric (% return)", "Arithmetic (% return)"], horizontal=True,
                     key=f"{key_prefix}_pf_basis",
                     help="Geometric (default, the locked portfolio convention): compounded, equity = exp(cumsum of "
                          "log returns) - 1. Arithmetic: simple daily returns summed, no compounding.")
    geometric = basis.startswith("Geometric")
    m = _window_metrics(instance_gross[metric_strategy], instance_net[metric_strategy], yr_start, yr_end, geometric)
    mc1, mc2, mc3, mc4, mc5 = st.columns(5)
    with mc1:
        metric_card("Gross Sharpe", _fmt(m["gross"], "{:+.2f}"))
    with mc2:
        metric_card("Net Sharpe", _fmt(m["net"], "{:+.2f}"))
    with mc3:
        metric_card("Ann Return (Net)", _fmt(m["ann"], "{:+.2f}"), unit="%")
    with mc4:
        metric_card("Ann Vol", _fmt(m["vol"], "{:.2f}"), unit="%")
    with mc5:
        metric_card("Max DD (Net)", _fmt(m["mdd"], "{:+.2f}"), unit="%")
    st.caption("Vol replaces the standalone tabs' \"% Flat\" card here: once returns are "
               "equal-weighted across products, a single day can be active for one product "
               "and flat for another, so \"active day\" no longer has one well-defined meaning.")

    section_header("Cumulative equity")

    fig = go.Figure()
    rows = []
    curves = {}
    for i, label in enumerate(shown):
        s = instance_net[label]
        window = s[(s.index.year >= yr_start) & (s.index.year <= yr_end)].dropna()
        if window.empty:
            continue
        # True cumulative %, not log-return % -- see research/run_regime_table.py::_metrics for
        # the full derivation. Matches the metric cards above (ann/mdd already true %).
        eq = dollar100_curve(window) if geometric else np.expm1(window).cumsum() * 100
        curves[label] = eq
        fig.add_trace(go.Scatter(x=eq.index, y=eq.values, name=label, mode="lines",
                                  line=dict(color=PALETTE[i % len(PALETTE)], width=1.6)))
        if len(window) > 20 and window.std(ddof=1) > 0:
            log_ret = float(window.mean() * 252)
            ret = (np.exp(log_ret) - 1) * 100 if geometric else float(np.expm1(window).mean() * 252 * 100)
            # True annualized volatility of simple returns, not the log-return
            # distribution's spread -- see research/run_regime_table.py::
            # _metrics for the full derivation.
            vol = float(np.expm1(window).std(ddof=1) * np.sqrt(252) * 100)
            # IR from the SAME true-% ret/vol above (same units) -- see
            # research/run_regime_table.py::_metrics for the full rationale.
            ir = ret / vol if vol > 0 else np.nan
        else:
            ret = vol = ir = np.nan
        rows.append({"Strategy": label, "Return (%/yr)": ret, "Vol (%/yr)": vol, "IR": ir})

    layout = dict(CHART_LAYOUT)
    layout["yaxis_title"] = "Value of $100 invested (USD)" if geometric else "Cumulative Return (%)"
    fig.update_layout(**layout, title=f"Cumulative Equity, {yr_start} to {yr_end}", height=460)
    if geometric and curves:
        show_dollar_chart(fig, pd.DataFrame(curves), f"{key_prefix}_pt_equity", f"equity_{yr_start}_{yr_end}")
    else:
        st.plotly_chart(fig, use_container_width=True)

    if rows:
        metrics_df = pd.DataFrame(rows).set_index("Strategy")
        st.dataframe(
            metrics_df.style.format({"Return (%/yr)": "{:+.2f}", "Vol (%/yr)": "{:.2f}", "IR": "{:+.3f}"}),
            use_container_width=True)
