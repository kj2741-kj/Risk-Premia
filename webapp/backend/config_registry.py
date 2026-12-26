"""
Per-asset-class config for the generic Momentum/Carry/Value/Comparison router.

Hoists the same per-file dict of defaults each Streamlit dashboard's app.py
already passes as kwargs (see metals_dashboard/app.py vs ngl_dashboard/app.py)
into one shared structure, so one generic router can serve all five asset
classes instead of duplicating route code per asset class.
"""

import rolling_continuous as rc
import emissions as _em
import precious as _pr_cfg
import agri as _ag_cfg
import softs as _so_cfg

METALS = {
    "asset_class": "metals",
    "label": "Metals",
    "rolling_config": rc.METALS_CONFIG,
    "futures_file": rc.METALS_FUTURES_FILE,
    "calendar_file": rc.METALS_CALENDAR_FILE,
    "products": {
        "Copper": {"code": "LP", "unit": "/MT"},
        "Aluminium": {"code": "LA", "unit": "/MT"},
        "Lead": {"code": "LL", "unit": "/MT"},
        "Zinc": {"code": "LX", "unit": "/MT"},
    },
    "skip_front_contract": False,
    "momentum_default_feature": {},
    "carry_default_near": None,
    "carry_default_far": None,
    "carry_default_feature_label": None,
    "value_default_combo": None,
}

_DEFAULTS = {
    "skip_front_contract": False,
    "momentum_default_feature": {},
    "carry_default_near": None,
    "carry_default_far": None,
    "carry_default_feature_label": None,
    "value_default_combo": None,
}

# Petroleum bucket (matches energy_dashboard/app.py): WTI, Brent, RBOB, Heating Oil and, since 2026-11-11, Gas Oil (ICE Low Sulphur Gasoil, QS).
# Henry Hub is in Gas and Emissions. Fuel Oil stays out of every dashboard (they remain in research/configs/energy.py only).
PETROLEUM = {
    "asset_class": "petroleum",
    "label": "Petroleum",
    "rolling_config": rc.ENERGY_CONFIG,
    "futures_file": rc.ENERGY_FUTURES_FILE,
    "calendar_file": rc.ENERGY_CALENDAR_FILE,
    "products": {
        "WTI Crude": {"code": "CL", "unit": "/bbl"},
        "Brent Crude": {"code": "CO", "unit": "/bbl"},
        "RBOB Gasoline": {"code": "XB", "unit": "/gal"},
        "Heating Oil": {"code": "HO", "unit": "/gal"},
        "Gas Oil": {"code": "QS", "unit": "/t"},
    },
    **_DEFAULTS,
}

# Gas and Emissions bucket (matches pen_dashboard/app.py; key stays "pen"). Each product has its own price file, calendar,
# config registry and first date: Henry Hub from the energy files (2006), TTF from the emissions files (2006), EUA from the
# emissions files from 2008-04-01 (first EU ETS Phase II day).
PEN = {
    "asset_class": "pen",
    "label": "Gas & Emissions",
    "rolling_config": rc.ENERGY_CONFIG,
    "futures_file": rc.ENERGY_FUTURES_FILE,
    "calendar_file": rc.ENERGY_CALENDAR_FILE,
    "products": {
        "Nat Gas Henry Hub": {"code": "NG", "unit": "/MMBtu", "start": "2006-01-01"},
        "TTF Natural Gas": {"code": "TZT", "unit": "/MWh", "start": _em.ANALYSIS_STARTS["TTF"],
                            "rolling_config": rc.EMISSIONS_CONFIG, "futures_file": rc.EMISSIONS_FUTURES_FILE,
                            "calendar_file": rc.EMISSIONS_CALENDAR_FILE},
        "UK Gas": {"code": "FN", "unit": "p/therm", "start": _em.ANALYSIS_STARTS["UKGas"],
                   "rolling_config": rc.EMISSIONS_CONFIG, "futures_file": rc.EMISSIONS_FUTURES_FILE,
                   "calendar_file": rc.EMISSIONS_CALENDAR_FILE},
        "EUA Carbon": {"code": "MO", "unit": "/t", "start": _em.ANALYSIS_STARTS["EUA"],
                       "rolling_config": rc.EMISSIONS_CONFIG, "futures_file": rc.EMISSIONS_FUTURES_FILE,
                       "calendar_file": rc.EMISSIONS_CALENDAR_FILE},
    },
    **_DEFAULTS,
}

PRECIOUS = {
    "asset_class": "precious",
    "label": "Precious Metals",
    "rolling_config": rc.PRECIOUS_CONFIG,
    "futures_file": rc.PRECIOUS_FUTURES_FILE,
    "calendar_file": rc.PRECIOUS_CALENDAR_FILE,
    # Copper (CME/HG) removed 2026-08-05 (matching precious_metals_dashboard/app.py) -- remains in
    # research/configs/precious.py's PRODUCTS; excluded from the portfolio route via
    # portfolio.EXCLUDED_PRODUCTS.
    "products": {
        "Gold": {"code": "GC", "unit": "/oz"},
        "Silver": {"code": "SI", "unit": "/oz"},
        "Platinum": {"code": "PL", "unit": "/oz"},
        "Palladium": {"code": "PA", "unit": "/oz"},
    },
    "skip_front_contract": False,
    "momentum_default_feature": {},
    "carry_default_near": None,
    "carry_default_far": None,
    "carry_default_feature_label": None,
    "value_default_combo": {"contract": _pr_cfg.VALUE_CONTRACT, "lookback": "5yr", "threshold": _pr_cfg.VALUE_THRESHOLD},   # F2, as research/configs/precious.py
}

# NGL swaps are monthly-averaging instruments where the nominal F1 can be a
# stale/partial-month price, so the whole asset class treats F2 as the
# effective front contract (skip_front_contract=True, matching Bogorad's
# NGL_SKIP_FRONT convention and ngl_dashboard/app.py exactly). Carry/Value
# defaults also shift to far-tenor / different anchors because near-tenor
# carry here is dominated by heating-season seasonality, not genuine term
# structure -- see ngl_dashboard/app.py's CARRY_DEFAULT_ACTIVE/VALUE_DEFAULT_ACTIVE.
NGL = {
    "asset_class": "ngl",
    "label": "NGL / Refined",
    "rolling_config": rc.NGL_CONFIG,
    "futures_file": rc.NGL_FUTURES_FILE,
    "calendar_file": rc.NGL_CALENDAR_FILE,
    "products": {
        "Ethane": {"code": "CAP", "unit": "/gal"},
        "Propane": {"code": "BAP", "unit": "/gal"},
        "Butane": {"code": "DAE", "unit": "/gal"},
        # Isobutane removed 2026-11-09 (least liquid product); Naphtha and CME natural gasoline have their own files (ngl_dashboard/app.py).
        "Naphtha": {"code": "KI", "unit": "/t", "rolling_config": rc.NAPHTHA_CONFIG, "futures_file": rc.NAPHTHA_FUTURES_FILE,
                    "calendar_file": rc.NAPHTHA_CALENDAR_FILE, "carry_default": ("F2", "F4")},      # single carry pair F2-F4 (research/configs/naphtha.py)
        "Natural Gasoline": {"code": "MMB", "unit": "/gal", "rolling_config": rc.MMB_CONFIG, "futures_file": rc.MMB_FUTURES_FILE,
                             "calendar_file": rc.MMB_CALENDAR_FILE},
    },
    # Ethylene and Propylene removed 2026-08-03 (matching the Streamlit
    # ngl_dashboard's own exclusion, same day) -- both remain in
    # research/configs/ngl.py's own PRODUCTS list for the portfolio route,
    # excluded there via portfolio.EXCLUDED_PRODUCTS instead of here.
    "skip_front_contract": True,
    # Per-product override of which of the 3 default MA pairs is initially
    # featured in the Momentum tab's Performance Metrics card (all 4 values
    # are already members of the standard default active-pair set, so this
    # never needs to add a new pair -- only changes which one is highlighted).
    "momentum_default_feature": {
        "CAP": (1, 20), "BAP": (20, 250), "DAE": (5, 60), "IBD": (20, 250),
    },
    # Changed 2026-08-03 from F4-F15 to F2-F14 (user's decision, 12mo span) --
    # NOT yet re-verified for liquidity/seasonality at this new pair, see
    # ngl_dashboard/app.py's matching comment for the caveat.
    "carry_default_near": "F2",
    "carry_default_far": "F14",
    "carry_default_feature_label": "V1 (F2-F14)",
    # No NGL-specific override as of 2026-08-03 -- falls back to services/
    # value.py's own generic default (F3 / 5yr / 10%), matching the Streamlit
    # ngl_dashboard's same-day change (see that file's history: previously
    # F12/10yr, empirically tuned, superseded by the user's decision to force
    # F3 uniformly across all four asset classes, not by new evidence).
    "value_default_combo": None,
}

# Agriculture and Softs, split 2026-11-10 (agri_dashboard/app.py, softs_dashboard/app.py): same price and calendar files.
AGRI = {
    "asset_class": "agri",
    "label": "Agriculture",
    "rolling_config": rc.AGRI1110_CONFIG,
    "futures_file": rc.AGRI1110_FUTURES_FILE,
    "calendar_file": rc.AGRI1110_CALENDAR_FILE,
    "products": {
        "Corn": {"code": "C", "unit": "¢/bu"},
        "Wheat": {"code": "W", "unit": "¢/bu"},
        "Soybean": {"code": "S", "unit": "¢/bu"},
        "Live Cattle": {"code": "LC", "unit": "¢/lb"},
    },
    **_DEFAULTS,
    "value_default_combo": {"contract": _ag_cfg.VALUE_CONTRACT, "lookback": "5yr", "threshold": _ag_cfg.VALUE_THRESHOLD},   # F2, as research/configs/agri.py
}

SOFTS = {
    "asset_class": "softs",
    "label": "Softs",
    "rolling_config": rc.AGRI1110_CONFIG,
    "futures_file": rc.AGRI1110_FUTURES_FILE,
    "calendar_file": rc.AGRI1110_CALENDAR_FILE,
    "products": {
        "Sugar No.11": {"code": "SB", "unit": "¢/lb"},
        "Cocoa": {"code": "CC", "unit": "$/MT"},
        "Coffee": {"code": "KC", "unit": "¢/lb"},
        "Cotton": {"code": "CT", "unit": "¢/lb"},
    },
    **_DEFAULTS,
    "value_default_combo": {"contract": _so_cfg.VALUE_CONTRACT, "lookback": "5yr", "threshold": _so_cfg.VALUE_THRESHOLD},   # F2, as research/configs/softs.py
}

REGISTRY: dict[str, dict] = {
    "metals": METALS,
    "petroleum": PETROLEUM,
    "pen": PEN,
    "ngl": NGL,
    "precious": PRECIOUS,
    "agri": AGRI,
    "softs": SOFTS,
}


def get_asset_config(asset_class: str) -> dict:
    if asset_class not in REGISTRY:
        raise KeyError(f"Unknown asset class: {asset_class!r}")
    return REGISTRY[asset_class]


def get_product_code(asset_class: str, product: str) -> str:
    ac = get_asset_config(asset_class)
    if product not in ac["products"]:
        raise KeyError(f"Unknown product {product!r} for asset class {asset_class!r}")
    return ac["products"][product]["code"]


def get_product_source(asset_class: str, product: str) -> dict:
    """Price file, calendar, config registry and first date for one product (a product may override the asset class's own)."""
    ac = get_asset_config(asset_class)
    p = ac["products"][product]
    return {
        "rolling_config": p.get("rolling_config", ac["rolling_config"]),
        "futures_file": p.get("futures_file", ac["futures_file"]),
        "calendar_file": p.get("calendar_file", ac["calendar_file"]),
        "start": p.get("start", "2006-01-01"),
    }
