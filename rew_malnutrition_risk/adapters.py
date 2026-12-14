"""Turn common source exports into the unit-month panel (see schema.py).

These work on files you have downloaded; they do not call APIs, so runs are
reproducible from archived inputs. Column names follow the public export layouts
(HDX WFP food prices, ACLED, SMART/ENA summary tables, DHIS2 pivot exports). They were
written against those documented layouts and unit-tested on small synthetic files; check
them against your actual exports before first use.

Mapping source place names to ``unit_id`` is the step most likely to go wrong. Pass an
explicit ``name_to_unit`` dict (or join on p-codes) rather than matching names loosely.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _month(s):
    return pd.to_datetime(s).dt.to_period("M").dt.to_timestamp()


def _map_units(df, col, name_to_unit):
    if name_to_unit is None:
        return df[col]
    u = df[col].map(name_to_unit)
    bad = sorted(df.loc[u.isna(), col].dropna().unique())
    if bad:
        raise ValueError(f"unmapped place names (add them to name_to_unit): {bad[:20]}")
    return u


def smart_surveys(df: pd.DataFrame, unit_col="unit_id", date_col="survey_end_date",
                  gam_col="gam_whz", sam_col="sam_whz", n_col="n_children",
                  definition="whz", name_to_unit=None) -> pd.DataFrame:
    """One row per survey -> unit-month outcomes. Percentages are converted to proportions."""
    out = pd.DataFrame({
        "unit_id": _map_units(df, unit_col, name_to_unit),
        "date": _month(df[date_col]),
        "gam": df[gam_col].astype(float),
        "sam": df[sam_col].astype(float) if sam_col in df else np.nan,
        "n_children": df[n_col] if n_col in df else np.nan,
    })
    for c in ("gam", "sam"):
        if out[c].max() > 1:
            out[c] = out[c] / 100
    out["gam_definition"] = definition
    # two surveys in one unit-month: keep the larger one
    out = out.sort_values("n_children").drop_duplicates(["unit_id", "date"], keep="last")
    return out


def wfp_prices(df: pd.DataFrame, commodity: str, unit_col="admin2", name_to_unit=None,
               pricetype="Retail", years=5) -> pd.DataFrame:
    """HDX WFP food-price export -> log ratio to the median of the same calendar month
    in the previous ``years`` years (unit median across markets)."""
    d = df[(df["commodity"] == commodity)]
    if "pricetype" in d:
        d = d[d["pricetype"] == pricetype]
    d = d.assign(unit_id=_map_units(d, unit_col, name_to_unit), date=_month(d["date"]),
                 price=pd.to_numeric(d["price"], errors="coerce"))
    m = d.groupby(["unit_id", "date"])["price"].median().rename("p").reset_index()
    rows = []
    for uid, g in m.groupby("unit_id"):
        s = g.set_index("date")["p"].asfreq("MS")
        lp = np.log(s)
        ref = pd.concat([lp.shift(12 * k) for k in range(1, years + 1)], axis=1).median(axis=1)
        rows.append(pd.DataFrame({"unit_id": uid, "date": s.index, "price_anom": lp - ref}))
    return pd.concat(rows, ignore_index=True)


POLITICAL_VIOLENCE = ("Battles", "Violence against civilians", "Explosions/Remote violence",
                      "Riots")


def acled_counts(df: pd.DataFrame, unit_col="admin2", name_to_unit=None,
                 event_types=POLITICAL_VIOLENCE) -> pd.DataFrame:
    d = df[df["event_type"].isin(event_types)]
    d = d.assign(unit_id=_map_units(d, unit_col, name_to_unit), date=_month(d["event_date"]))
    return d.groupby(["unit_id", "date"]).size().rename("conflict_events").reset_index()


def dhis2_admissions(df: pd.DataFrame, unit_col="orgunit", period_col="period",
                     value_col="value", name_to_unit=None) -> pd.DataFrame:
    """DHIS2 pivot export of new SAM admissions (periods like '202301')."""
    per = pd.to_datetime(df[period_col].astype(str), format="%Y%m")
    return pd.DataFrame({"unit_id": _map_units(df, unit_col, name_to_unit),
                         "date": per, "sam_admissions": pd.to_numeric(df[value_col])})


def zonal_monthly_mean(raster_paths: dict, geojson_path: str, id_field: str,
                       column: str = "rain_mm") -> pd.DataFrame:
    """Mean of monthly rasters (e.g. CHIRPS) over unit polygons. ``raster_paths`` maps
    month (YYYY-MM) -> GeoTIFF path. Requires ``rasterstats`` (optional dependency)."""
    try:
        from rasterstats import zonal_stats
        import json
    except ImportError as e:  # pragma: no cover
        raise ImportError("pip install rasterstats rasterio") from e
    with open(geojson_path) as fh:
        feats = json.load(fh)["features"]
    rows = []
    for month, path in sorted(raster_paths.items()):
        zs = zonal_stats(feats, path, stats=["mean"])
        for f, z in zip(feats, zs):
            rows.append({"unit_id": f["properties"][id_field], "date": pd.Timestamp(month),
                         column: z["mean"]})
    return pd.DataFrame(rows)


def assemble_panel(units: pd.DataFrame, start: str, end: str, *sources: pd.DataFrame
                   ) -> pd.DataFrame:
    """Left-join sources onto the full unit x month grid.

    ``units`` needs unit_id, livelihood, pop_u5. Missing driver months stay missing
    (the model handles NaN); conflict months with no events should be zero, so they
    are filled.
    """
    grid = pd.MultiIndex.from_product(
        [units["unit_id"], pd.period_range(start, end, freq="M").to_timestamp()],
        names=["unit_id", "date"]).to_frame(index=False)
    panel = grid.merge(units, on="unit_id", how="left")
    for s in sources:
        panel = panel.merge(s, on=["unit_id", "date"], how="left")
    if "conflict_events" in panel:
        panel["conflict_events"] = panel["conflict_events"].fillna(0)
    return panel
