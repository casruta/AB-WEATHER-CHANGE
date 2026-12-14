"""Rebuild Alberta summaries from two ECCC NetCDF files and GoA polygons."""

import csv
import json
import tarfile
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from shutil import copyfileobj
from urllib.request import urlopen

import netCDF4
import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
REGIONS = ("Alberta", "North", "Central", "South")
SEASONS = ("Winter", "Spring", "Summer", "Autumn")
YEARS = np.arange(1948, 2025)


def get_sources(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name, record in json.loads((HERE / "sources.json").read_text()).items():
        path = folder / name
        if not path.exists():
            temp = path.with_suffix(".part")
            with urlopen(record["url"], timeout=180) as source, temp.open("wb") as output:
                copyfileobj(source, output, 1024 * 1024)
            temp.replace(path)
        digest = sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != record["sha256"]:
            raise ValueError(f"{path} differs from the reviewed snapshot. Inspect revisions.")


def rows(path, labels, data):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(labels.split())
        for row in data:
            writer.writerow(
                [
                    ("" if np.isnan(v) else f"{v:.6f}")
                    if isinstance(v, (float, np.floating))
                    else v
                    for v in row
                ]
            )


def mask(path, lon, lat):
    features = json.loads(path.read_text())["features"]
    if len(features) != 1:
        raise ValueError("Expected one Alberta boundary")
    polygon = shapely.geometry.shape(features[0]["geometry"])
    if not polygon.is_valid or not np.allclose(polygon.bounds, [-120, 49, -110, 60], atol=0.01):
        raise ValueError("Review provincial boundary")
    return shapely.contains_xy(polygon, lon, lat)


def subset(variable, index):
    # Read a contiguous rectangle and then use paired cell indices.
    i, j = index
    data = np.empty((variable.shape[0], len(i)))
    for month in range(variable.shape[0]):
        block = variable[month, i.min() : i.max() + 1, j.min() : j.max() + 1]
        data[month] = block[i - i.min(), j - j.min()].filled(np.nan)
    if not np.isfinite(data).all():
        raise ValueError("Monthly coverage changed across Alberta")
    return data


def read_data(folder):
    with netCDF4.Dataset(folder / "total.nc") as p:
        lat, lon = (p[x][:].filled(np.nan) for x in ("lat", "lon"))
        if not np.isfinite([lat, lon]).all():
            raise ValueError("Missing grid coordinates")
        assert p["time"].units == "months since 1948-11-01"
        np.testing.assert_array_equal(p["time"][:], np.arange(1, 902))
        assert p["precip"].units == "millimeters"
        assert p["grid area"].units == "square km"
        primary = mask(folder / "ab.json", lon, lat)
        exact = mask(folder / "full.json", lon, lat)
        idx = np.where(primary | exact)
        w = p["grid area"][:][idx].filled(np.nan)
        if not (
            np.isfinite(w).all() and (w > 0).all() and (p["land"][:][idx].filled(0) == 1).all()
        ):
            raise ValueError("Expected valid land grid weights")
        annual = []
        with tarfile.open(folder / "tmean.tar.gz", mode="r|gz", bufsize=1024 * 1024) as archive:
            for year in YEARS:
                item = archive.next()
                if item.name != f"tmean_CanGridTmlyV4_GA_{year}.nc":
                    raise ValueError("Unexpected annual grid")
                with netCDF4.Dataset("temperature", memory=archive.extractfile(item).read()) as t:
                    np.testing.assert_array_equal(t["lat"][:], lat)
                    np.testing.assert_array_equal(t["lon"][:], lon)
                    assert t["temp_anomaly"].units == "degreeC"
                    dt = netCDF4.num2date(t["time"][:], t["time"].units)
                    assert [(d.year, d.month) for d in dt] == [(year, m) for m in range(1, 13)]
                    annual.append(subset(t["temp_anomaly"], idx))
            assert archive.next() is None
        temp = np.array(annual)
        temp -= temp[13:43].mean(axis=0)  # Rebase January to January, etc. 1961–1990.
        precip = subset(p["precip"], idx)
        if precip.min() < 0:
            raise ValueError("Negative precipitation")
        return lat[idx], lon[idx], w, primary[idx], exact[idx], temp, precip


def slope(years, data):
    x = years - years.mean()
    return 10 * (x @ data) / (x @ x)


def build(folder, output):
    lat, lon, w, ab, full, t, p = read_data(folder)
    north, central, south = ab & (lat >= 56), ab & (lat >= 53) & (lat < 56), ab & (lat < 53)
    np.testing.assert_array_equal(north.astype(int) + central + south, ab)
    cases = dict(zip(REGIONS, (ab, north, central, south)))
    annual, monthly, seasonal, weights, checks = [], [], [], [], []
    for region, keep in {**cases, "full_boundary": full, "equal_cells": ab}.items():
        area = w[keep]
        weights.append([region, keep.sum(), area.sum(), area.sum() / w[ab].sum()])
        weights_used = np.ones_like(area) if region == "equal_cells" else area
        ts = np.average(t[:, :, keep], axis=-1, weights=weights_used)
        ps = np.average(p[:, keep], axis=-1, weights=weights_used)
        p_year = np.full((len(YEARS), 12), np.nan)
        p_year[1:76] = ps[1:].reshape(75, 12)
        p_year[0, 11] = ps[0]  # Keep the first December for the winter 1949 calculation.
        checks.append([region, slope(YEARS, ts.mean(1)), slope(YEARS[1:76], p_year[1:76].sum(1))])
        if region not in REGIONS:
            continue
        for k, y in enumerate(YEARS):
            annual.append([y, region, ts[k].mean(), p_year[k].sum()])
            for m in range(12):
                monthly.append([y, m + 1, region, ts[k, m], p_year[k, m]])
            for s, label in enumerate(SEASONS):
                if k == s == 0:
                    continue
                start = 12 * k + 3 * s - 1
                # The initial December 1948 total completes winter 1949.
                wet = (
                    ps[start - 11 : start - 8].sum()
                    if start >= 11 and start - 8 <= len(ps)
                    else np.nan
                )
                seasonal.append([y, label, region, ts.ravel()[start : start + 3].mean(), wet])
    output.mkdir(exist_ok=True, parents=True)
    for name, fields, data in [
        ("annual", "year", annual),
        ("monthly", "year month", monthly),
        ("seasonal", "year season", seasonal),
    ]:
        rows(output / f"{name}.csv", fields + " region temp_anomaly_c precip_mm", sorted(data))
    rows(output / "weights.csv", "region cells area_km2 fraction", weights[:4])
    rows(output / "sensitivity.csv", "region temp_c_decade precip_mm_decade", checks)
    temp_slopes = slope(YEARS, t.mean(axis=1))
    precip_slopes = slope(YEARS[1:76], p[1:].reshape(75, 12, -1).sum(axis=1))
    rows(
        output / "map.csv",
        "lat lon temp_c_decade precip_mm_decade area_km2",
        zip(lat[ab], lon[ab], temp_slopes[ab], precip_slopes[ab], w[ab]),
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    get_sources(args.cache)
    build(args.cache, args.output)
