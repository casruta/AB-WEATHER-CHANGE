"""Estimate fixed-sample annual trends and test sensitivity to period and geography."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parent
C = ROOT/'climate'
sys.path.insert(0, str(ROOT/'docs/tools'))
from series import trend, holm
from revisions import coverage

PRIMARY = ('temp_anomaly_c','precip_mm','rain_mm','intensity_mm','rain20','dry_days')


def slope(y):
    return 10 * linregress(y.index, y.values).slope


def balanced(data, field, count):
    panel = data.pivot(index='year', columns='station', values=field).sort_index()
    if (panel.shape[1] != count or panel.isna().any().any()
            or not panel.index.to_series().diff().dropna().eq(1).all()):
        raise ValueError(f'Incomplete {field} panel')
    return panel


def describe(y, sample, field):
    if y.isna().any() or y.index.has_duplicates or not y.index.is_monotonic_increasing:
        raise ValueError('Check annual observations')
    return dict(sample=sample, metric=field, start=y.index.min(), end=y.index.max(),
                years=len(y), first10=y.iloc[:10].mean(), last10=y.iloc[-10:].mean(),
                per_decade=slope(y))


def temperature_tables(annual, seasons):
    """Compare complete adjacent windows, preserving calendar gaps."""
    annual = annual.rename(columns={'mean_c': 'stations_mean_c',
                                    'temp_anomaly_c': 'alberta_anomaly_c'})
    annual = annual.reindex(range(annual.index.min(), annual.index.max()+1))
    yearly = annual.copy()
    for area, field in [('stations', 'stations_mean_c'), ('alberta', 'alberta_anomaly_c')]:
        yearly[area+'_change_c'] = annual[field].diff()

    seasonal = seasons.pivot(index='year', columns='season', values='temp_anomaly_c')
    seasonal = seasonal[['Winter', 'Spring', 'Summer', 'Autumn']]
    seasonal.columns = [s.lower()+'_anomaly_c' for s in seasonal]
    means = annual.join(seasonal).rolling(10, min_periods=10).mean()
    changes = means.diff(10)
    changes.columns = [s.split('_')[0]+'_change_c' for s in means]
    windows = means.join(changes).rename_axis('end_year')
    windows.insert(0, 'start_year', windows.index-9)
    complete = windows.alberta_anomaly_c.notna()
    return {
        'temperature_years': yearly.rename_axis('year').reset_index(),
        'temperature_decades': windows[complete & (windows.start_year % 10 == 0)].reset_index(),
        'temperature_rolling': windows[windows.alberta_change_c.notna()].reset_index(),
    }


def build():
    grid = pd.read_csv(C/'grid/annual.csv')
    rain = pd.read_csv(C/'rain/annual.csv')
    stations = pd.read_csv(C/'temp/annual.csv').query('year <= 2020')
    drought = pd.read_csv(C/'drought/annual.csv').set_index('year')
    snow = pd.read_csv(C/'rain/snow_season.csv').rename(columns={'end_year':'year'})
    frames = {}
    details, checks, estimates = [], [], []
    weights = pd.read_csv(C/'grid/weights.csv').set_index('region').area_km2.drop('Alberta').to_dict()
    for field in PRIMARY[:2]:
        df = grid.pivot(index='year', columns='region', values=field)
        if field == 'precip_mm':
            df = df.loc[1949:2023]
        regions = df.drop(columns='Alberta')
        calculated = [coverage(row, weights)['mean'] for row in regions.to_dict('records')]
        np.testing.assert_allclose(calculated, df.Alberta, atol=2e-6, rtol=0)
        frames[field] = df.Alberta
        for region in regions:
            details.append(describe(df[region],region,field))
            subset = regions.drop(columns=region)
            checks.append(describe(subset.dot(pd.Series(weights)[subset.columns]) /
                                   sum(weights[k] for k in subset), 'omit '+region,field))
    for source, data, size, fields in [
        ('rain', rain, 5, rain.columns.difference(['station','year','qc_delta_mm','wet_p99_mm'])),
        ('temperature', stations, 8, stations.columns.difference(
            ['station','year','days','valid_days','infilled_days','anomaly_c'])),
        ('snow season',snow,5,['snow_days','span_days'])]:
        for field in fields:
            sample = data.query('year >= 1950') if field == 'winter_c' else data
            panel = balanced(sample,field,size)
            if field == 'precip_mm':
                field = 'station_precip_mm'
            if field in frames:
                raise ValueError('Station and area series must have distinct keys')
            y = panel.mean(axis=1)
            frames[field] = y
            details.append(describe(y,source,field))
            for site in panel:
                details.append(describe(panel[site],str(site),field))
                checks.append(describe(panel.drop(columns=site).mean(axis=1),'omit '+str(site),field))
            if source == 'temperature':
                valid = sample.groupby('year').infilled_days.max().le(36)
                checks.append(describe(y[valid],'all eight sites with at most 36 infilled days each',field))
    for field in ['mean_d1plus_pct','mean_d2plus_pct','mean_d3plus_pct','mean_d4_pct']:
        details.append(describe(drought[field],'mapped area',field))
        checks.append(describe(drought[field].loc[:2020],'end 2020',field))
    long_site = pd.read_csv(C/'rain/extended.csv').query('station == 3081680').set_index('year')
    for field in PRIMARY[2:]:
        checks.append(describe(long_site[field],'3081680 extended',field))
    seasons = pd.read_csv(C/'grid/seasonal.csv').query('region=="Alberta"')
    for season, df in seasons.groupby('season'):
        for field in PRIMARY[:2]:
            details.append(describe(df.set_index('year')[field].dropna(),season,field))
    for field in PRIMARY:
        y = frames[field]
        fit = trend(y.to_dict())
        if abs(fit['per_decade']-slope(y)) > 1e-8:
            raise ValueError('Independent slopes disagree')
        residual = y - y.mean() - fit['per_decade']*(y.index-y.index.to_numpy().mean())/10
        first, last = np.array_split(residual.to_numpy(),2)
        row = dict(metric=field, **fit, lag1=residual.autocorr(),
                   sd_ratio=last.std()/first.std(), first10=y.iloc[:10].mean(),last10=y.iloc[-10:].mean())
        for b in [2,8]:
            alt = trend(y.to_dict(),block=b)
            row.update({f'low{b}':alt['low'],f'high{b}':alt['high']})
        estimates.append(row)
        for start in sorted({y.index[0]+1,1970,1990,2000,2010}):
            if start>y.index[0] and len(y.loc[start:])>=10:
                checks.append(describe(y.loc[start:],f'start {start}',field))
        for part in (y.iloc[:len(y)//2],y.iloc[-(len(y)//2):]):
            checks.append(describe(part,'equal windows',field))
    for record, corrected in zip(estimates,holm([r['p'] for r in estimates])):
        record['holm_p'] = corrected
        record['decision'] = ('inconclusive' if corrected>=0.05 or record['low']<=0<=record['high']
                              else 'review sensitivity')
    temperature = frames['temp_anomaly_c']
    table = pd.DataFrame(frames)
    table['change_from_prior_c'] = temperature.diff()
    for a,b in [(1991,2020),(2000,2024)]:
        table[f'relative_to_{a}_{b}_c'] = temperature-temperature.loc[a:b].mean()
    return {**temperature_tables(table[['mean_c','temp_anomaly_c']], seasons),
            'primary':pd.DataFrame(estimates), 'indicators':pd.DataFrame(details),
            'sensitivity':pd.DataFrame(checks), 'annual':table.rename_axis('year').reset_index()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=C/'results')
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    for key, rows in build().items():
        rows.to_csv(out/(key+'.csv'),index=False,float_format='%.8g')
