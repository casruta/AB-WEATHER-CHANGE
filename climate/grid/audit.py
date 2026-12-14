"""Recompute every provincial month with SciPy and Matplotlib from the reviewed raw cache."""

import json
import tarfile
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.path import Path as Polygon
from scipy.io import netcdf_file

HERE = Path(__file__).resolve().parent


def audit(cache):
    # This approach requires a polygon with one exterior ring and no holes.
    geo = json.loads((HERE / "ab.json").read_text())["features"][0]["geometry"]
    assert geo["type"] == "Polygon" and len(geo["coordinates"]) == 1
    shape = Polygon(geo["coordinates"][0])
    with netcdf_file(cache / "total.nc", "r") as p:
        lon = p.variables["lon"].data.copy()
        lat = p.variables["lat"].data.copy()
        mask = shape.contains_points(np.c_[lon.ravel(), lat.ravel()]).reshape(lon.shape)
        assert mask.sum() == 7021
        w = p.variables["grid area"].data[mask]
        rain = [np.dot(row[mask], w) / w.sum() for row in p.variables["precip"].data]
    temperatures = []
    with tarfile.open(cache / "tmean.tar.gz", "r|gz", bufsize=1024 * 1024) as f:
        for member in f:
            with netcdf_file(BytesIO(f.extractfile(member).read()), "r", mmap=False) as g:
                temperatures.extend(
                    np.dot(row[mask], w) / w.sum() for row in g.variables["temp_anomaly"].data
                )
    # Rebase the area averages instead of rebasing individual grid cells.
    values = np.array(temperatures).reshape(-1, 12)
    values -= values[13:43].mean(axis=0)
    monthly = pd.read_csv(HERE / "monthly.csv")
    df = monthly[monthly.region == "Alberta"].sort_values(["year", "month"])
    np.testing.assert_allclose(df.temp_anomaly_c, values.ravel(), atol=5.1e-7, rtol=0)
    np.testing.assert_allclose(df.precip_mm.dropna(), rain, atol=5.1e-7, rtol=0)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    audit(parser.parse_args().cache)
    print("The second extraction matched all monthly Alberta records.")
