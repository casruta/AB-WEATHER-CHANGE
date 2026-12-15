"""Prepare chart inputs from the reviewed Alberta temperature tables."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'Clean Data'/'Temperature'


def inputs():
    for kind in ('years', 'decades', 'rolling'):
        data = pd.read_csv(ROOT/'climate/results'/f'temperature_{kind}.csv')
        key = 'year' if kind == 'years' else 'end_year'
        step = 10 if kind == 'decades' else 1
        if data.empty or data[key].isna().any() or not data[key].diff().iloc[1:].eq(step).all():
            raise ValueError(f'Check missing, repeated or unordered years in {kind}')
        if kind == 'years':
            yield 'annual', data[['year','stations_mean_c','alberta_change_c']]
            continue
        if not (data.end_year-data.start_year).eq(9).all():
            raise ValueError(f'Incomplete window in {kind}')
        periods = data[['start_year','end_year','alberta_change_c']].copy()
        periods.insert(0, 'prior_start_year', periods.start_year-10)
        periods.insert(1, 'prior_end_year', periods.end_year-10)
        if kind == 'decades':
            periods = periods.iloc[1:].copy()
            periods['stations_change_c'] = data.stations_change_c
            seasons = ['winter','spring','summer','autumn']
            values = data.loc[periods.index, [s+'_change_c' for s in seasons]]
            values.columns = seasons
            yield 'seasons', pd.concat([periods.iloc[:,:4], values], axis=1).melt(
                id_vars=list(periods.columns[:4]), var_name='season', value_name='alberta_change_c')
        yield kind, periods


def chart_tables():
    """Require the clean copies to match the current analysis before plotting."""
    tables = {}
    for name, expected in inputs():
        table = pd.read_csv(OUT/f'{name}.csv')
        pd.testing.assert_frame_equal(table, expected.reset_index(drop=True),
                                      check_dtype=False, rtol=1e-7, atol=1e-9)
        tables[name] = table
    return tables


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for name, frame in inputs():
        frame.to_csv(OUT/f'{name}.csv', index=False, float_format='%.8g')
