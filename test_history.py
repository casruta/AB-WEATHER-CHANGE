"""Independently verify 2000–2025 network observations against the ECCC daily archives."""

from datetime import date
import csv
import hashlib
import io
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

from test_source_audit import CLIMATE, FIELDS, read_rows, value


DATA = Path(__file__).resolve().parent / "Clean Data"
STATIONS = {
    "27214": {"EDMONTON BLATCHFORD"},
    "27793": {"EDMONTON INTERNATIONAL CS"},
    "1870": {"EDMONTON STONY PLAIN UA", "EDMONTON STONY PLAIN"},
    "27492": {"EDMONTON STONY PLAIN CS"},
}
YEARS = range(2000, 2026)


class HistoryAudit(unittest.TestCase):
    def test_history(self):
        clean = {}
        for row in read_rows(DATA / "edmonton_weather_clean.csv"):
            station = row["Station ID"]
            day = date.fromisoformat(row["Date"].replace("/", "-"))
            if station not in STATIONS or day.year not in YEARS:
                continue
            self.assertIn(row["Station Name"], STATIONS[station])
            self.assertNotIn((station, day), clean)
            clean[station, day] = tuple(value(row[m]) for m in FIELDS)

        files = {f"{s}_{y}.csv": (s, y) for s in STATIONS for y in YEARS}
        with ZipFile(DATA / "history.zip") as archive:
            self.assertCountEqual(archive.namelist(), ["manifest.json", *files])
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["publisher"], "Environment and Climate Change Canada")
            self.assertEqual((manifest["from"], manifest["through"]), ("2000-01-01", "2025-12-31"))
            self.assertGreaterEqual(date.fromisoformat(manifest["retrieved_on"]), date(2025, 12, 31))
            self.assertFalse(manifest.get("missing"))
            self.assertEqual(manifest["exports"].keys(), files.keys())
            for name, (station, year) in files.items():
                with self.subTest(station=station, year=year):
                    entry = manifest["exports"][name]
                    self.assertEqual((entry["station_id"], entry["year"]), (station, year))
                    self.assertEqual(entry["climate_id"], CLIMATE[station])
                    self.assertIn(entry["station"], STATIONS[station])
                    self.assertEqual(entry["url"], "https://dd.weather.gc.ca/today/climate/observations/"
                                     f"daily/csv/AB/climate_daily_AB_{CLIMATE[station]}_{year}_P1D.csv")
                    payload = archive.read(name)
                    self.assertEqual(hashlib.sha256(payload).hexdigest(), entry["sha256"])
                    try:
                        text = payload.decode("utf-8-sig")
                    except UnicodeDecodeError:
                        text = payload.decode("latin-1")
                    days = set()
                    for row in csv.DictReader(io.StringIO(text)):
                        day = date.fromisoformat(row["Date/Time"])
                        self.assertEqual(day.year, year)
                        self.assertNotIn(day, days)
                        days.add(day)
                        self.assertEqual(row["Station Name"], entry["station"])
                        self.assertEqual(row["Climate ID"], CLIMATE[station])
                        observed = tuple(value(row[m]) for m in FIELDS.values())
                        key = station, day
                        if any(v is not None for v in observed):
                            self.assertEqual(clean.pop(key, None), observed, key)
                        else:
                            self.assertNotIn(key, clean)
                    self.assertEqual(len(days), (date(year + 1, 1, 1) - date(year, 1, 1)).days)
        self.assertFalse(clean, f"Extra historical station-days: {len(clean)}")


if __name__ == "__main__":
    unittest.main()
