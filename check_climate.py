"""Rebuild the offline climate release without altering the reviewed files."""
from pathlib import Path
import os
from subprocess import run
import sys
from tempfile import TemporaryDirectory

import pandas as pd

import diagnostics

ROOT = Path(__file__).resolve().parent


def command(*args):
    run([sys.executable, '-B', *args], cwd=ROOT, check=True,
        env={**os.environ, 'MPLBACKEND':'Agg'})


def check(work):
    command('climate_sources.py')
    command('climate/grid/verify.py')
    command('climate/drought/drought.py')
    command('climate/temp/build.py')
    for folder in ('rain', 'temp', 'drought'):
        command('-m', 'unittest', 'discover', '-s', 'climate/'+folder)
    command('climate/rain/build.py','--out',work/'rain')
    for name in ('annual','monthly','extended','snow_season'):
        if (work/f'rain/{name}.csv').read_bytes() != (ROOT/f'climate/rain/{name}.csv').read_bytes():
            raise ValueError(f'Changed {name} rain series')
    command('climate_analysis.py','--out',work/'results')
    diagnostics.run(ROOT/'climate/grid',work/'results')
    actual = {p.name for p in (work/'results').glob('*.csv')}
    if actual != {p.name for p in (ROOT/'climate/results').glob('*.csv')}:
        raise ValueError('Check climate result inventory')
    for name in sorted(actual):
        pd.testing.assert_frame_equal(pd.read_csv(work/'results'/name),
                                      pd.read_csv(ROOT/'climate/results'/name),
                                      rtol=1e-7,atol=1e-9)
    figures = work/'figures'
    run([sys.executable,'-B','figures.py'],cwd=ROOT,check=True,
        env={**os.environ,'CLIMATE_OUTPUT':str(figures),'MPLBACKEND':'Agg'})
    command('local_charts.py','--output',figures)
    if {p.name for p in figures.glob('*.png')} != {p.name for p in (ROOT/'climate/figures').glob('*.png')}:
        raise ValueError('Check rendered figure inventory')
    print('Climate sources, historical samples, analysis tables and chart rendering passed.')


if __name__ == '__main__':
    with TemporaryDirectory() as folder:
        check(Path(folder))
