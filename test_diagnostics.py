import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from diagnostics import flags, hac, load, models, spi12


class DiagnosticsTest(unittest.TestCase):
    def test_quadratic_and_adjusted_association(self):
        years = np.arange(1948, 2026)
        t = (years - years.mean())/10
        temp = dict(zip(years, 2*t + 0.15*t**2 + .01*np.sin(t)))
        rain = {y: 300 + (y - 1948) - 7*temp[y] + .001*np.cos(y)
                for y in range(1949, 2024)}
        accel, assoc, *_ = models(temp, rain)
        self.assertAlmostEqual(accel['estimate'], .3)
        self.assertEqual(accel['n'], 78)
        self.assertEqual(assoc['n'], 75)
        self.assertAlmostEqual(assoc['estimate'], -7, places=3)
        with self.assertRaises(ValueError):
            hac(np.ones((20, 2)), np.arange(20), 4)

    def test_hac_sandwich(self):
        x = np.column_stack([np.ones(10), np.arange(10)])
        y = np.array([3, 4, 6, 9, 8, 6, 5, 7, 11, 13])
        z = np.linalg.pinv(x)
        resid = y - x @ z @ y
        kernel = np.maximum(0, 1 - np.abs(np.subtract.outer(x[:, 1], x[:, 1]))/4)
        variance = z @ (kernel*np.outer(resid, resid)) @ z.T * 10 / 8
        self.assertAlmostEqual(hac(x, y, 3)[1]**2, variance[-1, -1])

    def test_contiguous_months_allow_partial_first_year(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'months.csv'
            data = ('year,month,region,precip_mm\n1948,11,Alberta,\n1948,12,Alberta,15\n'
                    '1949,1,Alberta,20\n1949,2,Alberta,30\n')
            path.write_text(data, encoding='utf8')
            self.assertEqual(load(path, 'precip_mm', monthly=True),
                             {(1948, 12): 15, (1949, 1): 20, (1949, 2): 30})
            path.write_text(data.replace('20\n', '\n'), encoding='utf8')
            with self.assertRaises(ValueError):
                load(path, 'precip_mm', monthly=True)

    def test_rolling_and_thresholds(self):
        years = range(1960, 2021)
        monthly = {(y, m): y - 1959 for y in years for m in range(1, 13)}
        spi = spi12(monthly)
        self.assertEqual(spi[0]['month'], 12)
        self.assertEqual(spi[1]['total_12m_mm'], 13)
        self.assertLess(spi[0]['spi12'], spi[12]['spi12'])
        totals = {y: 12 * (y - 1959) for y in years}
        temps = {y: -y for y in years}
        _, periods = flags(temps, totals, spi)
        self.assertEqual(periods[0]['warm_dry'], 3)
        self.assertEqual(periods[1]['wet'], 30)
        self.assertEqual(periods[1]['warm_dry'], 0)
        totals[1960] = 0
        with self.assertRaises(ValueError):
            flags(temps, totals, spi)
        del monthly[1961, 3]
        with self.assertRaises(ValueError):
            spi12(monthly)
