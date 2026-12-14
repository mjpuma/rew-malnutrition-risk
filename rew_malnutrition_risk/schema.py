"""The monthly unit-level panel that every part of the pipeline reads.

One row per administrative unit and calendar month. Drivers are dense (one value per
month, possibly missing); outcomes are sparse (a survey happens in a few months only).
Adapters in :mod:`rew_malnutrition_risk.adapters` turn source files into this shape.
"""
from __future__ import annotations

import pandas as pd

# name -> (required?, description)
PANEL_COLUMNS: dict[str, tuple[bool, str]] = {
    "unit_id": (True, "Stable identifier of the admin unit (e.g. admin-2 p-code)."),
    "date": (True, "First day of the calendar month."),
    "livelihood": (True, "Livelihood type: pastoral, agropastoral, agricultural, urban, ..."),
    "pop_u5": (True, "Children 6-59 months in the unit (e.g. WorldPop age-sex grids)."),
    # drivers
    "rain_mm": (False, "Monthly precipitation, unit mean (CHIRPS)."),
    "tmax_anom": (False, "Monthly mean maximum-temperature anomaly, deg C (e.g. ERA5, CHIRTS)."),
    "assistance_share": (False, "Share of population reached by food/cash assistance or nutrition response (WFP/cluster 4W). Response suppresses outcomes; omit it and the model can learn that crises are benign where response worked."),
    "ndvi_anom": (False, "NDVI anomaly vs. multi-year same-dekad/month mean (eMODIS/VIIRS)."),
    "price_anom": (False, "Log ratio of staple retail price to its 5-year same-month median (WFP VAM / FEWS NET)."),
    "conflict_events": (False, "Count of political violence events (ACLED)."),
    "disease_rate": (False, "Diarrhoea/AWD/cholera/measles cases per 10,000 (DHIS2, EWARS)."),
    "seasfc_below": (False, "Issued probability of below-normal rainfall for the next season (e.g. ICPAC/IRI tercile forecast)."),
    "ipc_phase": (False, "Current IPC acute food insecurity phase of the unit (1-5)."),
    # outcomes
    "gam": (False, "Observed GAM prevalence (proportion, 0-1) from a representative survey (SMART)."),
    "gam_definition": (False, "'whz', 'muac' or 'combined' — which case definition `gam` uses."),
    "sam": (False, "Observed SAM prevalence (proportion)."),
    "n_children": (False, "Children measured in the survey (for sampling-error weighting)."),
    "sam_admissions": (False, "New SAM admissions to treatment in the month (CMAM/DHIS2)."),
}

DRIVERS = ["rain_mm", "tmax_anom", "assistance_share", "ndvi_anom", "price_anom", "conflict_events", "disease_rate",
           "seasfc_below", "ipc_phase"]


def validate_panel(df: pd.DataFrame) -> pd.DataFrame:
    """Check columns, types and uniqueness; return a sorted copy."""
    missing = [c for c, (req, _) in PANEL_COLUMNS.items() if req and c not in df.columns]
    if missing:
        raise ValueError(f"panel is missing required columns: {missing}")
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"]).dt.to_period("M").dt.to_timestamp()
    if out.duplicated(["unit_id", "date"]).any():
        raise ValueError("panel has duplicate (unit_id, date) rows")
    for c in ("gam", "sam"):
        if c in out and ((out[c] < 0) | (out[c] > 1)).any():
            raise ValueError(f"`{c}` must be a proportion in [0, 1], not a percentage")
    if "gam_definition" in out:
        defs = set(out["gam_definition"].dropna().unique())
        if len(defs) > 1:
            raise ValueError(
                "mixed GAM case definitions in one panel "
                f"({sorted(defs)}); WHZ- and MUAC-based GAM differ systematically, "
                "so model them separately or harmonise first")
    return out.sort_values(["unit_id", "date"]).reset_index(drop=True)
