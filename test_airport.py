"""Rebuild the rain and snow comparison independently of the gridded analyses."""
import csv
from datetime import date
from decimal import Decimal
from io import StringIO
from pathlib import Path
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def totals():
    folder = ROOT / 'Clean Data'
    with ZipFile(folder / '2026_eccc_sources.zip') as archive:
        exports = [(2025, (folder/'airport_2025.csv').read_bytes()), (2026, archive.read('50149.csv'))]
    for year, raw in exports:
        rows = list(csv.DictReader(StringIO(raw.decode('latin-1'))))
        start, end = date(year,1,1), date(year,12,13)
        days = [r for r in rows if start <= date.fromisoformat(r['Date/Time']) <= end]
        observed = {date.fromisoformat(r['Date/Time']) for r in days}
        if (len(days) != 347 or len(observed) != 347 or
                any(r['Climate ID'] != '3012216' for r in days)):
            raise ValueError('Airport station or period mismatch')
        def read(metric):
            data = [Decimal(r['Total '+metric]) for r in days]
            if any(v < 0 or not v.is_finite() for v in data):
                raise ValueError('Review missing or negative observation')
            return data
        rain = read('Rain (mm)')
        snow = read('Snow (cm)')
        yield [start,end,len(days),sum(rain),sum(x>=1 for x in rain),sum(x>=20 for x in rain),
               max(rain),sum(snow),sum(x>0 for x in snow)]


def table():
    out = StringIO()
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow('start end days rain_mm rain_days_ge1 rain_days_ge20 max_rain_mm snow_cm snow_days_gt0'.split())
    writer.writerows(totals())
    return out.getvalue()


class AirportTest(unittest.TestCase):
    def test_comparison(self):
        self.assertEqual(table(), (ROOT/'report/airport.csv').read_text())
        a, b = totals()
        self.assertEqual(a[3:7], [318,52,2,Decimal('32.9')])
        self.assertEqual(b[3:7], [Decimal('457.3'),50,8,Decimal('45.9')])
        self.assertEqual(round(100*(b[3]-a[3])/a[3],1), Decimal('43.8'))


if __name__ == '__main__':
    print(table(),end='')
