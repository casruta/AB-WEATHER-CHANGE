"""Regression checks for the December 13 release and its paired comparisons."""

from datetime import date
from io import StringIO
import unittest

import pandas as pd

from weather_report import AIRPORT, CLEAN, ROOT, SNOWFALL, TEMP, build, matched, snowfall, summary


class WeatherReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        outputs, records = build()
        cls.tables = {
            path: pd.read_csv(StringIO(text))
            for path, text in outputs.items() if path.endswith('.csv')
        }
        cls.records = {item['id']: item for item in records}

    def test_airport_uses_two_identical_complete_windows(self):
        rows = self.tables['report/snow.csv']
        self.assertEqual(rows.month.tolist(), list(range(1, 13)))
        self.assertEqual(rows.end_day.iloc[-1], 13)
        for year, total, measurable, traces in [(2025, 89.6, 39, 42), (2026, 81.4, 41, 39)]:
            self.assertEqual(rows[f'days_{year}'].tolist(), rows.end_day.tolist())
            self.assertEqual(rows[f'days_{year}'].sum(), 347)
            self.assertAlmostEqual(rows[f'snow_{year}_cm'].sum(), total)
            self.assertEqual(rows[f'measurable_{year}'].sum(), measurable)
            self.assertEqual(rows[f'trace_{year}'].sum(), traces)
        self.assertAlmostEqual(self.records['snow']['difference'], -8.2)
        self.assertEqual(round(self.records['snow']['percent'], 1), -9.2)
        self.assertEqual(self.records['positive']['difference'], 2)

    def test_missing_snowfall_blocks_total_even_when_other_metrics_exist(self):
        clean = pd.read_csv(ROOT / CLEAN, dtype={'Station ID': str}, parse_dates=['Date'])
        airport = clean[(clean['Station ID'] == AIRPORT) & (clean.Date.dt.year == 2025)].copy()
        source = pd.read_csv(ROOT / CLEAN.with_name('airport_2025.csv'), encoding='latin1',
                             dtype=str, keep_default_na=False)
        source.loc[source['Date/Time'] == '2025-01-02', [SNOWFALL, 'Total Snow Flag']] = ['', 'M']
        airport.loc[airport.Date.eq('2025-01-02'), SNOWFALL] = float('nan')
        with self.assertRaisesRegex(ValueError, 'incomplete daily coverage'):
            snowfall(airport, {2025: source.to_csv(index=False).encode()}, date(2026, 1, 3))

    def test_missing_baseline_cannot_borrow_another_station_or_date(self):
        rows = pd.DataFrame([
            ['1870', '2000-01-01', 1.0], ['27214', '2000-01-02', 2.0],
            ['1870', '2026-01-02', 3.0],
        ], columns=['Station ID', 'Date', TEMP])
        rows.Date = pd.to_datetime(rows.Date)
        with self.assertRaisesRegex(ValueError, 'No matching historical'):
            summary(matched(rows))

    def test_temperature_windows_and_direct_comparison(self):
        months = self.tables['report/temperature.csv']
        current, prior = self.tables['report/periods.csv'].itertuples(index=False)
        self.assertEqual((current.days, current.station_days, current.baseline_observations),
                         (347, 1130, 27870))
        self.assertEqual((prior.days, prior.station_days), (365, 1263))
        self.assertEqual(months.station_days.sum(), current.station_days)
        self.assertEqual(months.days.iloc[-1], 13)
        weighted = (months.difference_c * months.station_days).sum() / current.station_days
        self.assertAlmostEqual(weighted, current.difference_c, places=5)
        self.assertEqual(round(current.difference_c, 2), 1.08)
        same = self.tables['report/same_dates.csv'].iloc[0]
        self.assertEqual(same.station_days, 1063)
        self.assertEqual(round(same.difference_c, 2), -0.04)
        self.assertAlmostEqual(same.mean_2026_c - same.mean_2025_c, same.difference_c, places=5)

    def test_sensitivity_keeps_direction_under_all_omissions(self):
        values = self.tables['report/sensitivity.csv'].set_index('comparison').difference_c
        omitted = [f'omit {s}' for s in ('1870', '27214', '27492', '27793')]
        omitted += [f'omit month {m}' for m in range(1, 13)]
        self.assertTrue(values.loc[omitted].gt(0).all())
        self.assertAlmostEqual(values['2000-2024'], 1.083271, places=5)
        self.assertAlmostEqual(values['2010-2024'], 0.944366, places=5)
        self.assertAlmostEqual(values['equal weight per day'], 1.125177, places=5)

    def test_readme_includes_observed_values_and_scope(self):
        text = (ROOT / 'README.md').read_text(encoding='utf8').replace('**', '')
        for phrase in ['81.4 cm', '89.6 cm', '1.08 °C', '1,130', 'December 13']:
            with self.subTest(phrase=phrase):
                self.assertTrue(phrase in text, f'Review published value or date: {phrase}')
