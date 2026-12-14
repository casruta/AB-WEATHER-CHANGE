"""Recompute station summaries locally. Use --fetch DIR to verify and extract source bytes first."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
import tarfile
from tempfile import TemporaryFile
from urllib.request import urlopen

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
STATIONS = ('3012220', '3031094', '3050519', '3062696', '3072921', '3025484', '3017282', '3016124')
DATES = pd.date_range('1949-01-01', '2024-12-31')
ARCHIVE = 'daily.tar.xz'
FIELDS = ['tmax', 'tmin', 'tmean']


def verify(stream, expected):
    stream.seek(0)
    if hashlib.file_digest(stream, 'sha256').hexdigest() != expected:
        raise ValueError('Different source version. Compare revisions before changing hashes.')
    stream.seek(0)


def package(members, output):
    with tarfile.open(output / ARCHIVE, 'w:xz') as archive:
        for station in STATIONS:
            file = tarfile.TarInfo(f'{station}.csv')
            file.size = len(members[station])
            archive.addfile(file, BytesIO(members[station]))


def fetch(sources, output):
    output.mkdir(parents=True, exist_ok=True)
    for artifact in sources['files']:
        with TemporaryFile() as stream:
            with urlopen(artifact['url'], timeout=240) as response:
                shutil.copyfileobj(response, stream)
            verify(stream, artifact['sha256'])
            if artifact['local'] == ARCHIVE:
                with tarfile.open(fileobj=stream, mode='r|gz') as data:
                    members = {}
                    for file in data:
                        if file.name in {s+'.csv' for s in STATIONS} and file.isfile():
                            members[file.name[:-4]] = data.extractfile(file).read()
                package(members, output)
            else:
                (output / artifact['local']).write_bytes(stream.read())


def load_daily(payload):
    table = pd.read_csv(BytesIO(payload), index_col='time', parse_dates=['time'])
    if not table.index.equals(DATES):
        raise ValueError('Missing, duplicate or misordered calendar date')
    flags = table[[f'{name}_flag' for name in FIELDS]]
    if not flags.isin([' ', 'I']).all().all():
        raise ValueError('Review unrecognized infill flag')
    if (table.tmin > table.tmax).any():
        raise ValueError('Minimum exceeds maximum. Review before use.')
    if (((table.tmin + table.tmax) / 2 - table.tmean).abs() > 0.00101).any():
        raise ValueError('Daily mean inconsistent with extremes')
    table['valid'] = np.isfinite(table[FIELDS]).all(axis=1)
    table['infilled'] = flags.eq('I').any(axis=1)
    return table


def longest(mask):
    # Differences between false positions count the intervening true values.
    return int(np.diff(np.flatnonzero(~np.r_[False, mask, False])).max() - 1)


def metrics(y):
    low, high, mean = y.tmin, y.tmax, y.tmean
    days = np.arange(len(y))
    frosts = days[low <= 0]
    spring = frosts[y.index.month[frosts] <= 6]
    fall = frosts[y.index.month[frosts] >= 7]
    frost_free = fall[0] - spring[-1] - 1 if len(spring) and len(fall) else np.nan
    shifts = mean.diff().abs()
    return dict(mean_c=mean.mean(), max_mean_c=high.mean(), min_mean_c=low.mean(),
                hot30=(high >= 30).sum(), hot35=(high >= 35).sum(),
                cold20=(low < -20).sum(), cold30=(low < -30).sum(),
                freeze_days=(high < 0).sum(), warm_nights=(low >= 20).sum(),
                freeze_thaw=((low < 0) & (high > 0)).sum(), frost_free_days=frost_free,
                heat_run=longest(high >= 30), cold_run=longest(low < -20),
                change10=(shifts > 10).sum(), change15=(shifts > 15).sum(),
                max48_c=mean.diff(2).abs().max(), range_c=(high-low).mean(),
                variability_c=mean.groupby(y.index.month).std().mean())


def summarize(station, table):
    years = []
    for year, group in table.groupby(table.index.year):
        record = dict(station=station, year=year, days=len(group), valid_days=group.valid.sum(),
                      infilled_days=group.infilled.sum())
        if group.valid.all():
            record.update(metrics(group))
        years.append(record)
    annual = pd.DataFrame(years).set_index('year')
    reference = annual.loc[1961:1990, 'mean_c']
    if reference.count() != 30:
        raise ValueError('Incomplete 1961–1990 baseline')
    annual['anomaly_c'] = annual.mean_c - reference.mean()
    for start, name in [(12,'winter'), (3,'spring'), (6,'summer'), (9,'autumn')]:
        for year in annual.index:
            if start == 12 and year == 1949:
                continue
            begin = pd.Timestamp(year - (start == 12), start, 1)
            end = begin + pd.DateOffset(months=3) - pd.Timedelta(days=1)
            part = table.loc[begin:end]
            if part.valid.all():
                annual.loc[year, name+'_c'] = part.tmean.mean()
    return annual.reset_index()[['station','year',*annual.columns.drop('station')]]


def generate(folder=ROOT):
    sources = json.loads((ROOT/'sources.json').read_text())
    for artifact in sources['files']:
        if artifact['local'] != ARCHIVE:
            with (folder/artifact['local']).open('rb') as stream:
                verify(stream, artifact['sha256'])
    stations = pd.read_csv(folder/'stations.csv').set_index('Id')
    if not stations.loc[list(STATIONS), 'Prov'].eq('ALTA').all():
        raise ValueError('Unexpected geography')
    summaries = []
    with tarfile.open(folder / ARCHIVE, 'r:xz') as items:
        if items.getnames() != [s+'.csv' for s in STATIONS]:
            raise ValueError('Station selection differs')
        for station in STATIONS:
            member = items.extractfile(station+'.csv').read()
            verify(BytesIO(member), sources['station_sha256'][station])
            summaries.append(summarize(station, load_daily(member)))
    return pd.concat(summaries).to_csv(index=False, float_format='%.6f', lineterminator='\n').encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', type=Path, metavar='DIR', help='Reacquire inputs in a separate directory')
    parser.add_argument('--write', action='store_true', help='Write candidate annual.csv instead of checking')
    args = parser.parse_args()
    if args.fetch:
        if args.fetch.resolve() == ROOT:
            parser.error('Use a separate directory to review downloaded inputs.')
        fetch(json.loads((ROOT/'sources.json').read_text()), args.fetch)
    contents = generate(args.fetch or ROOT)
    if args.write:
        ((args.fetch or ROOT)/'annual.csv').write_bytes(contents)
    elif contents != (ROOT/'annual.csv').read_bytes():
        raise SystemExit('Station series differ. Check source and method changes.')
    else:
        print('Verified daily station hashes, coverage and annual indicators.')
