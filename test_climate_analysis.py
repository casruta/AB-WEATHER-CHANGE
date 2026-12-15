"""Independent checks of the published Alberta climate estimates and sample."""
from itertools import combinations
from pathlib import Path
from random import Random
import unittest

import numpy as np
import pandas as pd
from scipy.stats import theilslopes

from climate_analysis import balanced, build, describe, temperature_tables

DATA = Path(__file__).resolve().parent / 'climate'
T, P = 'temp_anomaly_c', 'precip_mm'
RAIN = ('rain_mm', 'intensity_mm', 'rain20', 'dry_days')


def fit(y):
    return 10 * np.polyfit(y.index, y.to_numpy(), 1)[0]


def resample(y, block):
    """Reconstruct circular blocks by modular indexing and refit residual slopes."""
    x = y.index.to_numpy() - np.mean(y.index.to_numpy())
    n = len(x)
    errors = (y.to_numpy() - y.mean() - x * fit(y) / 10) * np.sqrt(n / (n - 2))
    rng = Random(2026)
    starts = np.array([[rng.randrange(n) for _ in range(0, n, block)] for _ in range(1999)])
    ids = (starts[:, :, None] + np.arange(block)).reshape(1999, -1)[:, :n] % n
    slopes = 10 * (errors[ids] * x).sum(axis=1) / (x @ x)
    p = (1 + np.count_nonzero(abs(slopes) >= abs(fit(y)))) / 2000
    return fit(y) - np.quantile(slopes, [.975, .025]), p


class ClimateAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = pd.read_csv(DATA/'grid/annual.csv')
        cls.rain = pd.read_csv(DATA/'rain/annual.csv')
        cls.temp = pd.read_csv(DATA/'temp/annual.csv').query('year <= 2020')
        cls.primary = pd.read_csv(DATA/'results/primary.csv').set_index('metric')
        cls.annual = pd.read_csv(DATA/'results/annual.csv').set_index('year')
        cls.checks = pd.read_csv(DATA/'results/sensitivity.csv')

    def test_temperature_windows(self):
        years = pd.read_csv(DATA/'results/temperature_years.csv').set_index('year')
        grid = self.grid.query("region == 'Alberta'").set_index('year')[T]
        stations = self.temp.groupby('year').mean_c.mean().reindex(grid.index)
        for name, series in [('stations', stations), ('alberta', grid)]:
            np.testing.assert_allclose(years[name+'_change_c'], series.diff(), atol=1e-7)
        seasons = pd.read_csv(DATA/'grid/seasonal.csv').query("region == 'Alberta'")
        series = {'alberta': grid, 'stations': stations}
        for season, rows in seasons.groupby('season'):
            series[season.lower()] = rows.set_index('year')[T].sort_index()
        for kind, ends in [('decades', range(1959, 2020, 10)), ('rolling', range(1967, 2025))]:
            data = pd.read_csv(DATA/'results'/f'temperature_{kind}.csv')
            self.assertEqual(data.end_year.tolist(), list(ends))
            for row in data.itertuples():
                end = row.end_year
                self.assertEqual(row.start_year, end-9)
                for key, values in series.items():
                    pair = values.reindex(range(end-19, end+1)).to_numpy()
                    change = getattr(row, key+'_change_c')
                    if np.isnan(pair).any():
                        self.assertTrue(np.isnan(change))
                    else:
                        self.assertAlmostEqual(change, np.mean(pair[10:]-pair[:10]), places=6)

    def test_missing_calendar_year(self):
        table = self.annual[['mean_c', T]].drop(1982)
        seasons = pd.read_csv(DATA/'grid/seasonal.csv').query("region == 'Alberta'")
        result = temperature_tables(table, seasons)
        self.assertNotIn(1989, result['temperature_decades'].end_year.values)
        rolling = result['temperature_rolling'].end_year
        self.assertFalse(rolling.between(1982, 2001).any())
        self.assertIn(2002, rolling.values)

    def test_release_rebuild(self):
        for name, frame in build().items():
            disk = pd.read_csv(DATA/'results'/f'{name}.csv')
            pd.testing.assert_frame_equal(frame, disk, check_dtype=False, rtol=1e-7, atol=1e-9)

    def test_release_scope_and_sources(self):
        register = pd.read_csv(DATA/'sources.csv').set_index('id', verify_integrity=True)
        self.assertEqual(register.loc['grid-'+T, 'unit'], '°C')
        self.assertEqual(register.loc['grid-'+P, 'unit'], 'mm water equivalent')
        self.assertEqual(set(self.grid.region), {'Alberta', 'Central', 'North', 'South'})
        for sample, data, n, start, end in [('rain', self.rain, 5, 1961, 2003),
                                              ('temp', self.temp, 8, 1949, 2020)]:
            sites = set(data.station)
            self.assertEqual(len(sites), n)
            self.assertEqual(len(data), n * (end - start + 1))
            self.assertEqual(set(data.year), set(range(start, end + 1)))
            self.assertTrue(all(set(group.station) == sites for _, group in data.groupby('year')))
            for site in sites:
                record = register.loc[f'{sample}-{site}']
                self.assertIn(str(site), record.locator)
                self.assertEqual(len(record.member_sha256), 64)

    def test_primary_series_and_inference(self):
        self.assertCountEqual(self.primary.index, [T, P, *RAIN])
        provincial = self.grid.query("region == 'Alberta'").set_index('year')
        means = self.rain.groupby('year').mean()
        for key, row in self.primary.iterrows():
            with self.subTest(metric=key):
                y = provincial[key].dropna() if key in (T, P) else means[key]
                bounds = {T: (1948, 2024), P: (1949, 2023)}.get(key, (1961, 2003))
                self.assertEqual((row.start, row.end), bounds)
                self.assertEqual(list(y.index), list(range(row.start, row.end+1)))
                self.assertEqual(row.n, len(y))
                np.testing.assert_allclose(self.annual[key].dropna(), y)
                delta = np.diff(y)
                self.assertEqual((row.up, row.down, row.ties),
                                 ((delta > 0).sum(), (delta < 0).sum(), (delta == 0).sum()))
                cuts = [fit(y.drop(year)) for year in y.index]
                np.testing.assert_allclose([row.per_decade, row.sen_per_decade,
                                            row.omit_min, row.omit_max, row.first10, row.last10],
                                           [fit(y), 10 * theilslopes(y, y.index).slope,
                                            min(cuts), max(cuts), y.iloc[:10].mean(), y.iloc[-10:].mean()])
                self.assertEqual(row.block, round(len(y)**(1/3)))
                interval, p = resample(y, row.block)
                np.testing.assert_allclose(interval, [row.low, row.high])
                self.assertAlmostEqual(row.p, p)
                self.assertEqual(row.decision == 'inconclusive',
                                 row.holm_p >= .05 or row.low <= 0 <= row.high)
        # Holm is equivalent to closed testing with Bonferroni on each subset.
        raw = self.primary.p.to_dict()
        subsets = [s for n in range(1, 7) for s in combinations(raw, n)]
        for metric, adjusted in self.primary.holm_p.items():
            self.assertAlmostEqual(adjusted, min(1, max(len(s)*min(raw[k] for k in s)
                                                       for s in subsets if metric in s)))

    def test_area_and_station_totals_stay_separate(self):
        weights = pd.read_csv(DATA/'grid/weights.csv').set_index('region').area_km2
        bands = weights.drop('Alberta')
        self.assertAlmostEqual(bands.sum(), weights.Alberta)
        for key in (P, T):
            matrix = self.grid.pivot(index='year', columns='region', values=key).dropna()
            regional = np.average(matrix[bands.index], axis=1, weights=bands)
            np.testing.assert_allclose(self.annual.loc[matrix.index, key], regional, atol=2e-6)
        site = self.rain.groupby('year')[P].mean()
        np.testing.assert_allclose(self.annual.station_precip_mm.dropna(), site)
        self.assertFalse(np.allclose(site, self.annual.loc[site.index, P]))

    def test_infill_sensitivity_uses_actual_years(self):
        self.assertTrue(self.temp.days.eq(self.temp.valid_days).all())
        self.assertTrue(self.temp.infilled_days.between(0, self.temp.days).all())
        excluded = set(self.temp.loc[self.temp.infilled_days > 36, 'year'])
        eligible = self.temp[~self.temp.year.isin(excluded)]
        self.assertEqual(eligible.year.nunique(), 60)
        for field in ('mean_c', 'hot30', 'cold20'):
            y = eligible.groupby('year')[field].mean()
            row, = self.checks.loc[self.checks['sample'].str.contains('36 infilled') &
                                   self.checks.metric.eq(field)].itertuples()
            self.assertEqual(row.years, len(y))
            self.assertAlmostEqual(row.per_decade, fit(y), places=6)

    def test_fail_closed_on_panel_damage(self):
        data = self.rain
        for damaged in [data[data.year != 1978], data.iloc[1:], data[data.station != data.station.iloc[0]],
                        pd.concat([data, data.iloc[:1]]), data.assign(rain_mm=np.nan)]:
            with self.assertRaises(ValueError):
                balanced(damaged, 'rain_mm', 5)
        for years in [[2001, 2001], [2001, 1999]]:
            with self.assertRaises(ValueError):
                describe(pd.Series([0, 1], index=years), 'sample', 'metric')
