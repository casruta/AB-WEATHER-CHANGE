"""Independently check the published daily indicators with the standard library."""
import csv
from datetime import date
from io import TextIOWrapper
from itertools import groupby
from pathlib import Path
from statistics import mean
import tarfile
import unittest

ROOT = Path(__file__).resolve().parent


class StationAudit(unittest.TestCase):
    def test_series(self):
        with (ROOT / 'annual.csv').open() as source:
            saved = list(csv.DictReader(source))
        lookup = {(r['station'], int(r['year'])): r for r in saved}
        self.assertEqual(len(lookup), len(saved))
        self.assertEqual(len(saved), 8 * 76)
        with tarfile.open(ROOT/'daily.tar.xz') as archive:
            for item in archive:
                station = item.name.split('.')[0]
                prior_dec = []
                with TextIOWrapper(archive.extractfile(item)) as source:
                    batches = groupby(csv.DictReader(source), key=lambda row: int(row['time'][:4]))
                    for year, batch in batches:
                        row = lookup.pop((station, year))
                        days = list(batch)
                        valid = [d for d in days if all(d[k] != 'NA' for k in ('tmean','tmax','tmin'))]
                        expected = (date(year+1,1,1)-date(year,1,1)).days
                        self.assertEqual(len(days), expected)
                        self.assertEqual(int(row['valid_days']), len(valid))
                        self.assertEqual(int(row['infilled_days']), sum('I' in d.values() for d in days))
                        if year <= 2020:
                            self.assertEqual(len(valid), expected)
                        if len(valid) < expected:
                            self.assertEqual(row['mean_c'], '')
                            self.assertEqual(row['hot30'], '')
                        else:
                            daily = [float(d['tmean']) for d in days]
                            self.assertAlmostEqual(float(row['mean_c']), mean(daily), delta=0.00000051)
                            hot = [float(d['tmax']) >= 30 for d in days]
                            longest = max((len(list(part)) for flag, part in groupby(hot) if flag), default=0)
                            self.assertEqual(float(row['hot30']), sum(hot))
                            self.assertEqual(float(row['heat_run']), longest)
                            self.assertEqual(float(row['cold30']),sum(float(d['tmin']) < -30 for d in days))
                        if year == 1949:
                            self.assertEqual(row['winter_c'], '')
                        elif year <= 2020:
                            winter = prior_dec + [d for d in days if d['time'][5:7] in ('01','02')]
                            self.assertAlmostEqual(float(row['winter_c']),
                                                   mean(float(d['tmean']) for d in winter), delta=0.00000051)
                        prior_dec = days[-31:]
        self.assertFalse(lookup)


if __name__ == '__main__':
    unittest.main()
