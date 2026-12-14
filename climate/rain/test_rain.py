"""Offline regression checks for ECCC daily records and event boundaries."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('rain_builder',ROOT/'build.py')
rain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rain)


class RainTest(unittest.TestCase):
    def test_daily_rebuild(self):
        with TemporaryDirectory() as tmp:
            rain.build(ROOT/'raw.zip',Path(tmp))
            for name in ('annual','monthly','extended','snow_season'):
                self.assertEqual((ROOT/(name+'.csv')).read_bytes(), (Path(tmp)/(name+'.csv')).read_bytes())

    def test_intensity_excludes_drizzle_and_snow_breaks_dry_spell(self):
        rows = [(0.2,0,0.2)]*14 + [(0,4,4)] + [(0,0,0)]*21 + [(1,0,1),(20,0,20)]
        m = rain.metrics(rows,20)
        self.assertEqual([m[k] for k in ('dry_days','dry14','dry21','dry30')],[21,2,1,0])
        self.assertEqual([m[k] for k in ('rain_days','intensity_mm','rain20','above_p99')],[2,10.5,1,0])
        self.assertEqual(m['rain_mm'],23.8)
        self.assertEqual(m['rx5_mm'],21)

    def test_zero_denominators(self):
        m = rain.metrics([(0,0,0)]*30,10)
        for k in ('intensity_mm','rain_pct','top5_pct'):
            self.assertEqual(m[k],'')
