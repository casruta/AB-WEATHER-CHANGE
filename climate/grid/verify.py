"""Check arithmetic and fixed geography offline using the published climate tables."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def compare(a, b, tolerance=1.1e-6):
    np.testing.assert_allclose(a, b, atol=tolerance, rtol=0, equal_nan=True)


def verify(root=HERE):
    files = json.loads((root / "sources.json").read_text())
    if sha256((root / "ab.json").read_bytes()).hexdigest() != files["ab.json"]["sha256"]:
        raise ValueError("Reviewed provincial boundary has changed")
    monthly = pd.read_csv(root / "monthly.csv").sort_values(["region", "year", "month"])
    annual = pd.read_csv(root / "annual.csv").set_index(["region", "year"], verify_integrity=True)
    seasons = pd.read_csv(root / "seasonal.csv").set_index(
        ["region", "year", "season"], verify_integrity=True
    )
    weights = pd.read_csv(root / "weights.csv").set_index("region", verify_integrity=True)
    grid = pd.read_csv(root / "map.csv")
    cases = pd.read_csv(root / "sensitivity.csv").set_index("region", verify_integrity=True)
    assert len(grid) == 7021 and not grid.duplicated(["lat", "lon"]).any()
    assert np.isfinite(grid).all().all() and (grid.area_km2 > 0).all()
    assert grid.lat.between(48.99, 60.01).all() and grid.lon.between(-120.01, -110).all()
    assert len(annual) == 77 * 4 and len(seasons) == (77 * 4 - 1) * 4 and len(monthly) == 77 * 48
    assert monthly.month.between(1, 12).all()
    assert not monthly.duplicated(["region", "year", "month"]).any()
    assert np.isfinite(monthly.temp_anomaly_c).all()
    covered = monthly.year.between(1949, 2023) | ((monthly.year == 1948) & (monthly.month == 12))
    assert monthly.precip_mm.notna().equals(covered)
    assert monthly.loc[covered, "precip_mm"].ge(0).all()
    regions = {
        "Alberta": grid,
        "North": grid[grid.lat >= 56],
        "Central": grid[(grid.lat >= 53) & (grid.lat < 56)],
        "South": grid[grid.lat < 53],
    }
    for name, cells in regions.items():
        assert weights.loc[name, "cells"] == len(cells)
        compare(weights.loc[name, "area_km2"], cells.area_km2.sum())
        compare(weights.loc[name, "fraction"], cells.area_km2.sum() / grid.area_km2.sum())
        sample = monthly[monthly.region == name].copy()
        reference = sample[sample.year.between(1961, 1990)]
        compare(reference.groupby("month").temp_anomaly_c.mean(), 0)
        yearbook = annual.loc[name].sort_index()
        np.testing.assert_array_equal(yearbook.index, np.arange(1948, 2025))
        sample["season"] = np.array(["Winter", "Spring", "Summer", "Autumn"])[
            (sample.month % 12) // 3
        ]
        sample["winter_year"] = sample.year + (sample.month == 12)
        for periods, keys, n in [
            (yearbook, ["year"], 12),
            (seasons.loc[name].sort_index(), ["winter_year", "season"], 3),
        ]:
            group = sample.groupby(keys)
            temp = group.temp_anomaly_c.mean().reindex(periods.index)
            wet = group.precip_mm.sum(min_count=n).reindex(periods.index)
            compare(periods.temp_anomaly_c, temp)
            compare(periods.precip_mm, wet, 7e-6)
        for col, rate in [("temp_anomaly_c", "temp_c_decade"), ("precip_mm", "precip_mm_decade")]:
            series = yearbook[col].dropna()
            trend = np.polyfit(series.index, series, 1)[0] * 10
            compare(cases.loc[name, rate], trend)
            compare(np.average(cells[rate], weights=cells.area_km2), trend)
    for col in ["temp_anomaly_c", "precip_mm"]:
        data = monthly.pivot(index=["year", "month"], columns="region", values=col)
        rest = data.drop(columns="Alberta")
        compare(
            data.Alberta, np.average(rest, axis=1, weights=weights.loc[rest.columns, "area_km2"])
        )


if __name__ == "__main__":
    verify()
    print("All grid tables reconcile with the fixed area weights and monthly records.")
