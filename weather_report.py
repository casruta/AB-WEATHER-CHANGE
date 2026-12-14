"""Build the paired 2025/26 snowfall and matched Edmonton temperature report."""
import argparse
from datetime import date
import json
from pathlib import Path
import sys

import pandas as pd

from refresh_weather import (ROOT, BASELINE_STATIONS, CLEAN, FIELDS, SNOWFALL,
                             read_source_archive, station_observations)

sys.path.insert(0, str(ROOT / "docs/tools"))
from check_claims import claim
from check_release import check
from check_sources import check as source_errors

TEMP = 'Mean Temperature (C)'
AIRPORT = '50149'
ARCHIVE = CLEAN.with_name('2026_eccc_sources.zip')


def snowfall(clean, exports, through):
    """No zero filling. The same complete dates must exist in each year."""
    series = {}
    for year, contents in exports.items():
        end = through.replace(year=year)
        obs, source = station_observations(contents, AIRPORT, end)
        stored = clean[(clean['Station ID'] == AIRPORT) & (clean.Date.dt.year == year)
                       & (clean.Date <= pd.Timestamp(end))].set_index('Date')
        obs['Date'] = pd.to_datetime(obs['Date'], format='%Y/%m/%d')
        original = obs.set_index('Date')[list(FIELDS)].apply(pd.to_numeric).sort_index()
        pd.testing.assert_frame_equal(original, stored[list(FIELDS)], check_dtype=False)
        s = original[SNOWFALL].reindex(pd.date_range(f'{year}-01-01', end))
        if s.isna().any():
            raise ValueError(f'Withhold snowfall comparison, incomplete daily coverage in {year}')
        traces = source['Total Snow Flag'].eq('T').copy()
        traces.index = pd.to_datetime(source['Date/Time'])
        if s[traces.reindex(s.index)].ne(0).any():
            raise ValueError('Review nonzero trace readings')
        frame = pd.DataFrame({'snow': s, 'trace': traces, 'positive': s.gt(0)})
        series[year] = frame
    rows = []
    for m in range(1, through.month+1):
        row = {'month': m}
        for y, frame in series.items():
            part = frame[frame.index.month == m]
            row['end_day'] = part.index[-1].day
            row.update({f'snow_{y}_cm': round(part.snow.sum(), 1), f'days_{y}': len(part),
                        f'trace_{y}': int(part.trace.sum()), f'measurable_{y}': int(part.positive.sum())})
        rows.append(row)
    records = []
    for name, field, unit in [('snowfall', 'snow', 'cm'), ('days with measurable snow', 'positive', 'days')]:
        pair = []
        for y, frame in series.items():
            path = 'Clean Data/airport_2025.csv' if y == 2025 else f'{ARCHIVE}#50149.csv'
            pair.append(dict(metric=name, geography='Edmonton Intl A (50149)', year=y,
                             coverage=f'Jan 1 to {through:%b %d}', period_basis='matching calendar dates',
                             prices='none', denominator='none', unit=unit, source=path, status='observed',
                             value=round(float(frame[field].sum()), 1)))
        record = claim(field, *pair)
        record['headline'] = record['headline'].replace(' | ', f" ({record['coverage']}) | ")
        records.append(record)
    return pd.DataFrame(rows), records


def matched(clean, start=2000):
    obs = clean.loc[clean['Station ID'].isin(BASELINE_STATIONS),
                    ['Date', 'Station ID', TEMP]].dropna().copy()
    obs['day'] = obs.Date.dt.strftime('%m-%d')
    keys = ['Station ID', 'day']
    base = obs[obs.Date.dt.year.between(start, 2024)].groupby(keys)[TEMP].agg(['mean', 'count'])
    return obs[obs.Date.dt.year > 2024].join(base, on=keys, validate='many_to_one')


def summary(frame):
    if frame.empty or frame['mean'].isna().any():
        raise ValueError('No matching historical station and date')
    return dict(days=frame.Date.nunique(), station_days=len(frame), stations=frame['Station ID'].nunique(),
                baseline_observations=int(frame['count'].sum()), observed_c=frame[TEMP].mean(),
                baseline_c=frame['mean'].mean(), difference_c=(frame[TEMP]-frame['mean']).mean())


def temperature(clean, through):
    pairs = matched(clean)
    current = pairs[pairs.Date.dt.year == 2026]
    monthly = []
    for month in range(1, through.month+1):
        end_day = min(pd.Timestamp(2026, month, 1).days_in_month,
                      through.day if month == through.month else 31)
        part = current[current.Date.dt.month == month]
        monthly.append(dict(month=month, end_day=end_day, **summary(part)))
    delta = current[TEMP] - current['mean']
    alternative = matched(clean, 2010)
    tests = {'2000-2024': delta.mean(), 'equal weight per day': delta.groupby(current.Date).mean().mean(),
             '2010-2024': summary(alternative[alternative.Date.dt.year == 2026])['difference_c']}
    for station in BASELINE_STATIONS:
        tests['omit '+station] = delta[current['Station ID'] != station].mean()
    for month in range(1, through.month+1):
        tests[f'omit month {month}'] = delta[current.Date.dt.month != month].mean()
    aligned = pairs.assign(year=pairs.Date.dt.year).pivot(
        index=['Station ID', 'day'], columns='year', values=TEMP).dropna()
    periods = [dict(period=f'2026-01-01 to {through}', **summary(current)),
               dict(period='2025-01-01 to 2025-12-31', **summary(pairs[pairs.Date.dt.year == 2025]))]
    direct = pd.DataFrame([dict(through=through, station_days=len(aligned),
                                mean_2025_c=aligned[2025].mean(), mean_2026_c=aligned[2026].mean(),
                                difference_c=(aligned[2026]-aligned[2025]).mean())])
    return {'temperature': pd.DataFrame(monthly), 'periods': pd.DataFrame(periods),
            'same_dates': direct, 'sensitivity': pd.DataFrame(tests.items(), columns=['comparison','difference_c'])}


def build():
    manifest, exports = read_source_archive(ROOT / ARCHIVE)
    end = date.fromisoformat(manifest['through'])
    clean = pd.read_csv(ROOT / CLEAN, dtype={'Station ID': str}, parse_dates=['Date'])
    if clean.Date.max().date() != end or clean.duplicated(['Station ID','Date']).any():
        raise ValueError("Review station dates and cutoff")
    snow, records = snowfall(clean, {2025:(ROOT / CLEAN.with_name('airport_2025.csv')).read_bytes(),
                                     2026:exports[AIRPORT]}, end)
    frames = {'snow': snow, **temperature(clean, end)}
    outputs = {f'report/{name}.csv': df.to_csv(index=False, float_format='%.6f') for name, df in frames.items()}
    outputs['claims.json'] = json.dumps(records, indent=2, ensure_ascii=False)+'\n'
    outputs['headlines.txt'] = ''.join(r['headline']+'\n' for r in records)
    return outputs, records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Regenerate tables and comparison records only')
    args = parser.parse_args()
    outputs, records = build()
    if args.write:
        (ROOT/'report').mkdir(exist_ok=True)
        for path, content in outputs.items():
            (ROOT/path).write_text(content, encoding='utf8', newline='')
    else:
        errors = source_errors(ROOT/'sources.csv')
        if errors:
            raise ValueError(errors)
        for path, content in outputs.items():
            if (ROOT/path).read_text(encoding='utf8') != content:
                raise ValueError(f'Rebuild and review {path}')
        check(ROOT, records)
        print('Source hashes, weather comparisons, sensitivity tests and reviewed files agree.')
