"""Compare two weather releases without updating either one.

Run python climate_refresh.py PREVIOUS [--current CURRENT] [--out changes.json].
Supply checkout roots or their climate directories. The report uses the full
precision available in published CSVs. Regenerate and review the source index
and results before using it. A clean comparison does not verify upstream data.
"""

import argparse
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "docs/tools"))
from revisions import conclusion_change, revisions


# Stable identities distinguish a changed observation from a new period or site.
KEYS = {
    "sources.csv": "id",
    "drought/annual.csv": "year",
    "drought/monthly.csv": "date",
    "grid/annual.csv": "year region",
    "grid/monthly.csv": "year month region",
    "grid/seasonal.csv": "year season region",
    "grid/map.csv": "lat lon",
    "grid/weights.csv": "region",
    "grid/sensitivity.csv": "region",
    "rain/annual.csv": "station year",
    "rain/coverage.csv": "station",
    "rain/extended.csv": "station year",
    "rain/monthly.csv": "station year month",
    "rain/snow_season.csv": "station end_year",
    "temp/annual.csv": "station year",
    "temp/stations.csv": "Id",
    "results/annual.csv": "year",
    "results/temperature_years.csv": "year",
    "results/temperature_decades.csv": "start_year end_year",
    "results/temperature_rolling.csv": "start_year end_year",
    "results/annual_flags.csv": "year",
    "results/indicators.csv": "sample metric start end",
    "results/models.csv": "term lag",
    "results/primary.csv": "metric",
    "results/sensitivity.csv": "sample metric start end",
    "results/spi12.csv": "year month",
    "results/unusual.csv": "start end",
}
ESTIMATES = {"results/primary.csv": "per_decade", "results/models.csv": "estimate"}


def inventory(directory):
    folder = Path(directory)
    if (folder / "climate").is_dir():
        folder /= "climate"
    if not (folder / "sources.csv").is_file():
        raise ValueError(f"Missing climate source register in {folder}")
    tables = {path.relative_to(folder).as_posix(): path for path in folder.rglob("*.csv")}
    unknown = sorted(tables.keys() - KEYS.keys())
    if unknown:
        raise ValueError(f"Define comparison keys for {unknown}")
    return tables


def read(path, keys):
    if path is None:
        return set(), []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames or []
        if (
            len(header) != len(set(header))
            or not all(h.strip() for h in header)
            or not set(keys) < set(header)
        ):
            raise ValueError(f"Check header and required keys {keys} in {path}")
        rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(f"Inconsistent row length in {path}")
    return set(header) - set(keys), rows


def findings(rows, keys, estimate):
    out = {}
    for row in rows:
        key = tuple(row[k] for k in keys)
        try:
            item = dict(
                estimate=float(row[estimate]), lower=float(row["low"]), upper=float(row["high"])
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Check estimate and interval for {key}") from exc
        for field in ("start", "end", "n", "unit", "decision"):
            if field in row:
                item[field] = row[field]
        out[key] = item
    return out


def compare(previous, current=ROOT):
    old, new = inventory(previous), inventory(current)
    tables, conclusions = {}, []
    for name in sorted(old.keys() | new.keys()):
        keys = KEYS[name].split()
        left, before = read(old.get(name), keys)
        right, after = read(new.get(name), keys)
        # Keep an absent column (null) distinct from a recorded blank ("").
        for row in before + after:
            for missing in left ^ right:
                row.setdefault(missing, None)
        changes = revisions(before, after, keys, sorted(left | right))
        if changes or left != right:
            tables[name] = {
                "keys": keys,
                "columns_added": sorted(right - left),
                "columns_removed": sorted(left - right),
                "rows": {
                    kind: len({r["key"] for r in changes if r["kind"] == kind})
                    for kind in ("added", "removed", "revised")
                },
                "changes": changes,
            }
        if name in ESTIMATES:
            a, b = (findings(rows, keys, ESTIMATES[name]) for rows in (before, after))
            for key in sorted(a.keys() | b.keys()):
                result = conclusion_change(a.get(key), b.get(key))
                if result["review"]:
                    conclusions.append(dict(table=name, key=dict(zip(keys, key)), **result))
    return {
        "review_required": bool(tables or conclusions),
        "tables_checked": len(old.keys() | new.keys()),
        "tables": tables,
        "conclusions": conclusions,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("--current", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    result = compare(args.previous, args.current)
    text = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.out:
        if args.out.suffix.lower() != ".json":
            parser.error("Choose a JSON file for the comparison report")
        for location in (args.previous, args.current):
            data = location / "climate" if (location / "climate").is_dir() else location
            if args.out.resolve().is_relative_to(data.resolve()):
                parser.error("Write the report outside both climate data directories")
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
