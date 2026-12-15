"""Check the coverage and meaning of the published temperature data."""
import unittest
import numpy as np

from temperature_inputs import chart_tables


class TemperatureInputs(unittest.TestCase):
    def test_coverage(self):
        tables = chart_tables()
        annual = tables['annual']
        self.assertEqual(annual.year.tolist(), list(range(1948, 2025)))
        self.assertTrue(annual.stations_mean_c.notna().equals(annual.year.between(1949, 2020)))
        self.assertTrue(annual.alberta_change_c.notna().equals(annual.year.gt(1948)))
        for name, count in [('rolling', 58), ('decades', 6), ('seasons', 24)]:
            rows = tables[name]
            self.assertEqual(len(rows), count)
            self.assertFalse(rows.isna().any().any())
            self.assertTrue((rows.prior_end_year+1 == rows.start_year).all())
            self.assertTrue((rows.prior_start_year+19 == rows.end_year).all())

    def test_calendar_pairs_match_rolling(self):
        tables = chart_tables()
        rolling = tables['rolling'].set_index('end_year')
        calendar = tables['decades'].set_index('end_year')
        np.testing.assert_allclose(rolling.loc[calendar.index, 'alberta_change_c'],
                                   calendar.alberta_change_c)
        seasons = tables['seasons'].pivot(index='end_year', columns='season',
                                          values='alberta_change_c')
        self.assertEqual(seasons.shape, (6, 4))
        self.assertFalse(seasons.isna().any().any())
