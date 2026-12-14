"""Independently check ECCC evidence and matched means without importing the refresh code."""

import calendar
import csv
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
from statistics import mean
import unittest
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
CLEAN = ROOT / "Clean Data"
EDA = ROOT / "Exploratory Data Analysis"
NETWORK = {"27214", "27793", "1870", "27492"}
CLIMATE = {"27214": "3012209", "27793": "3012206", "1870": "301222F",
           "27492": "301A001", "50149": "3012216", "51758": "3012229"}
# The ECCC export uses abbreviated names. Keep a separate crosswalk for the audit.
FIELDS = {
    "Maximum Temperature (C)": "Max Temp (°C)",
    "Minimum Temperature (C)": "Min Temp (°C)",
    "Mean Temperature (C)": "Mean Temp (°C)",
    "Total Rain (mm)": "Total Rain (mm)",
    "Total Snow (cm)": "Total Snow (cm)",
    "Total Precipitation (mm)": "Total Precip (mm)",
    "Snow on Ground (cm)": "Snow on Grnd (cm)",
}


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def value(text):
    return Decimal(text) if text else None


class SourceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = max(CLEAN.glob("????_eccc_sources.zip"))
        with ZipFile(cls.archive) as z:
            cls.manifest = json.loads(z.read("manifest.json"))
        cls.end = date.fromisoformat(cls.manifest["through"])
        cls.start = cls.end.replace(month=1, day=1)
        cls.days = (cls.end - cls.start).days + 1
        cls.raw = {}
        cls.history = defaultdict(list)
        cls.current = {}
        seen = set()
        for row in read_rows(CLEAN / "edmonton_weather_clean.csv"):
            station = row["Station ID"]
            day = date.fromisoformat(row["Date"].replace("/", "-"))
            key = station, day
            if key in seen:
                raise ValueError(f"Repeated clean station-day {key}")
            seen.add(key)
            if day.year == cls.end.year:
                cls.current[key] = tuple(value(row[m]) for m in FIELDS)
            if 2000 <= day.year <= 2024 and station in NETWORK:
                for metric in FIELDS:
                    if row[metric]:
                        cls.history[station, day.month, day.day, metric].append(Decimal(row[metric]))
        with ZipFile(cls.archive) as z:
            for station in CLIMATE:
                content = z.read(f"{station}.csv")
                try:
                    text = content.decode("utf-8-sig")
                except UnicodeDecodeError:
                    text = content.decode("latin-1")
                cls.raw[station] = list(csv.DictReader(io.StringIO(text)))

    def test_archived_measurements(self):
        self.assertEqual(self.archive.name, f"{self.end.year}_eccc_sources.zip")
        self.assertEqual(self.manifest["publisher"], "Environment and Climate Change Canada")
        self.assertGreaterEqual(date.fromisoformat(self.manifest["retrieved_on"]), self.end)
        self.assertEqual(set(self.manifest["exports"]), set(CLIMATE))
        expected = {}
        window = {self.start + timedelta(days=i) for i in range(self.days)}
        with ZipFile(self.archive) as z:
            for station, climate in CLIMATE.items():
                meta = self.manifest["exports"][station]
                digest = hashlib.sha256(z.read(f"{station}.csv")).hexdigest()
                self.assertEqual(digest, meta["sha256"])
                self.assertEqual(meta["climate_id"], climate)
                url = urlsplit(meta["url"])
                self.assertEqual(url.scheme, "https")
                if url.hostname == "dd.weather.gc.ca":
                    self.assertEqual(url.path, "/today/climate/observations/daily/csv/AB/"
                                     f"climate_daily_AB_{climate}_{self.end.year}_P1D.csv")
                else:
                    self.assertEqual(url.hostname, "climate.weather.gc.ca")
                    self.assertEqual(url.path, "/climate_data/bulk_data_e.html")
                    params = parse_qs(url.query)
                    for name, field in [("stationID", station), ("Year", str(self.end.year)), ("timeframe", "2")]:
                        self.assertEqual(params[name], [field])
                seen = set()
                observed = []
                for row in self.raw[station]:
                    self.assertEqual((row["Station Name"], row["Climate ID"]), (meta["station"], climate))
                    day = date.fromisoformat(row["Date/Time"])
                    self.assertEqual(day.year, self.end.year)
                    self.assertNotIn(day, seen)
                    seen.add(day)
                    if day in window:
                        readings = tuple(value(row[m]) for m in FIELDS.values())
                        if any(v is not None for v in readings):
                            expected[station, day] = readings
                            observed.append(day.isoformat())
                self.assertTrue(window <= seen)
                self.assertEqual(meta["latest_observation"], max(observed, default=None))
        self.assertEqual(self.current.keys(), expected.keys())
        for key, readings in expected.items():
            self.assertEqual(self.current[key], readings, key)

    def test_station_coverage_and_complete_totals(self):
        actual = list(read_rows(CLEAN / f"{self.end.year}_station_coverage.csv"))
        expected_keys = {(station, metric) for station in CLIMATE for metric in FIELDS}
        self.assertCountEqual([(row["Station ID"], row["Metric"]) for row in actual], expected_keys)
        for row in actual:
            station, metric = row["Station ID"], row["Metric"]
            source = FIELDS[metric]
            flag = source.split(" (")[0] + " Flag"
            entries = [r for r in self.raw[station] if r["Date/Time"] <= self.end.isoformat()]
            observations = sorted((r["Date/Time"], Decimal(r[source])) for r in entries if r[source])
            self.assertEqual((row["From"], row["Through"]), (self.start.isoformat(), self.end.isoformat()))
            self.assertEqual(int(row["Days expected"]), self.days)
            self.assertEqual(int(row["Days observed"]), len(observations))
            self.assertEqual(int(row["Trace days"]), sum(r[flag] == "T" for r in entries))
            self.assertEqual((row["Latest observation"], value(row["Latest value"])),
                             max(observations, default=("", None)))
            total = None
            if metric.startswith("Total ") and len(observations) == self.days:
                total = sum(v for day, v in observations)
            self.assertEqual(value(row["Full-window total"]), total, (station, metric))
            positive = [(d, v) for d, v in observations if metric == "Total Snow (cm)" and v > 0]
            self.assertEqual((row["Latest positive snowfall date"], value(row["Latest positive snowfall (cm)"])),
                             max(positive, default=("", None)))

    def test_matched_station_day_comparisons(self):
        # Raw exports cover the reporting year. Historical evidence is the retained clean CSV.
        groups = defaultdict(list)
        for station in NETWORK:
            for row in self.raw[station]:
                day = date.fromisoformat(row["Date/Time"])
                if day > self.end:
                    continue
                for metric, source in FIELDS.items():
                    past = self.history[station, day.month, day.day, metric]
                    if row[source] and past:
                        pair = (station, day, Decimal(row[source]), mean(past), len(past))
                        groups[day.month, station, metric].append(pair)
                        groups[day.month, "", metric].append(pair)
        for scope, stations in [("summary", {""}), ("by_station", NETWORK)]:
            remaining = {(m, s, k) for m in range(1, self.end.month + 1) for s in stations for k in FIELDS}
            for row in read_rows(EDA / f"{self.end.year}_vs_baseline_{scope}.csv"):
                month = date.fromisoformat(row["Month"] + "-01")
                key = month.month, row.get("Station ID", ""), row["Metric"]
                remaining.remove(key)
                self.assertEqual(month.year, self.end.year)
                last = month.replace(day=calendar.monthrange(month.year, month.month)[1])
                self.assertEqual(row["Through"], min(last, self.end).isoformat())
                pairs = groups[key]
                self.assertEqual(int(row["Matched station-days"]), len(pairs))
                self.assertEqual(int(row["Matched days"]), len({p[1] for p in pairs}))
                self.assertEqual(int(row["Contributing stations"]), len({p[0] for p in pairs}))
                self.assertEqual(int(row["Baseline observations"]), sum(p[4] for p in pairs))
                columns = [f"{self.end.year} mean", "Baseline mean (2000-2024)", "Delta"]
                if not pairs:
                    self.assertTrue(all(not row[c] for c in columns), key)
                    continue
                current = mean(p[2] for p in pairs)
                baseline = mean(p[3] for p in pairs)
                for column, expected in zip(columns, [current, baseline, current - baseline]):
                    self.assertAlmostEqual(Decimal(row[column]), expected, delta=Decimal("0.005000000001"),
                                           msg=(key, column))


if __name__ == "__main__":
    unittest.main()
