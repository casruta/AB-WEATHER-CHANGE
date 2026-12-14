"""From the repository root check the climate source index, or rebuild it with --write.

sha256 covers the named local snapshot. upstream_sha256 covers a federal or
provincial file. Individual drought raster hashes are in the monthly register.
member_sha256 covers original CSV/text bytes inside repackaged station archives.
Run each source family's replay command to check large upstream downloads.
"""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
import tarfile
from zipfile import ZipFile

ROOT = Path('climate')
INDEX = ROOT / 'sources.csv'
sys.path.insert(0, str(Path('docs/tools').resolve()))
from check_sources import FIELDS, check

ECCC = 'Environment and Climate Change Canada'
GOA = 'Government of Alberta'
AAFC = 'Agriculture and Agri-Food Canada'


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding='utf8'))


def digest(data):
    return sha256(data).hexdigest()


def checked(value):
    if not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('Expected a SHA-256 digest')
    return value


def index():
    out = io.StringIO()
    table = csv.writer(out, lineterminator='\n')
    table.writerow([*FIELDS, 'upstream_sha256', 'member_sha256', 'source_register'])
    local = {}

    def add(key, source, release, period, geography, measure, unit, status, locator,
            snapshot, register, publisher=ECCC, member='', retrieved=None):
        if snapshot not in local:
            local[snapshot] = digest((ROOT / snapshot).read_bytes())
        upstream = checked(source['sha256']) if 'sha256' in source else ''
        table.writerow([key, 'AB' if publisher == GOA else 'CA', publisher, source['url'],
                        release, retrieved or source['retrieved'], period, geography, measure,
                        unit, 1, status, locator, snapshot, local[snapshot], upstream, member, register])

    grid = read_json('grid/sources.json')
    if digest((ROOT/'grid/ab.json').read_bytes()) != grid['ab.json']['sha256']:
        raise ValueError('Alberta boundary differs from the registered release')
    for name, kind, snapshot in [('ab.json', 'Primary boundary, 0.001 degree tolerance', 'grid/ab.json'),
                                 ('full.json', 'Full precision boundary sensitivity', 'grid/sensitivity.csv')]:
        src = grid[name]
        add(name.split('.')[0], src, 'ATS v4.1', src['retrieved'], 'Alberta', kind,
            'degrees', 'Original polygon' if name == 'ab.json' else 'Derived sensitivity, replay polygon',
            'MapServer layer 0, EPSG:4326', snapshot, 'grid/sources.json', GOA)
    for name, version, period, variable, unit in [
            ('tmean.tar.gz', 'CanGridT mly V4 GA', '1948-01 to 2024-12', 'temp_anomaly_c', '°C'),
            ('total.nc', 'CanGridP mly V2', '1948-12 to 2023-12', 'precip_mm', 'mm water equivalent')]:
        add('grid-'+variable, grid[name], version, period, 'Alberta and three latitude bands',
            variable, unit, 'Derived monthly values, replay national download',
            'region, year, month. Annual totals begin in 1949'
            if name == 'total.nc' else 'region, year, month. Reference 1961–1990',
            'grid/monthly.csv', 'grid/sources.json')

    temp = read_json('temp/sources.json')
    files = {f['local']: f for f in temp['files']}
    for name in sorted(files.keys() - {'daily.tar.xz'}):
        if digest((ROOT/'temp'/name).read_bytes()) != files[name]['sha256']:
            raise ValueError(f'Changed metadata {name}')
        add('temp-'+name, files[name], temp['dataset'], '2024 edition', 'Canada',
            'Station inventory' if name.endswith('.csv') else 'Field definitions',
            'metadata', 'Original file', name, 'temp/'+name, 'temp/sources.json',
            retrieved=temp['retrieved'])
    with (ROOT/'temp/stations.csv').open(encoding='utf8') as f:
        sites = {r['Id']: r['Name'] for r in csv.DictReader(f) if r['Prov'] == 'ALTA'}
    with tarfile.open(ROOT/'temp/daily.tar.xz') as archive:
        for station, expected in sorted(temp['station_sha256'].items()):
            name = station+'.csv'
            if digest(archive.extractfile(name).read()) != checked(expected):
                raise ValueError(f'Changed temperature record {station}')
            add('temp-'+station, files['daily.tar.xz'], temp['dataset'], temp['period'],
                sites[station]+', Alberta', 'Daily high, low and mean', '°C',
                'Homogenized, includes flagged estimates. Balanced period 1949–2020',
                name+' by time', 'temp/daily.tar.xz', 'temp/sources.json', member=expected,
                retrieved=temp['retrieved'])

    rain = read_json('rain/manifest.json')
    release = 'Adjusted daily rainfall and snowfall, 3346 stations, 2025-02-15'
    for name in ['AdjDlyRS_ReadMe.docx', 'StationSIS_3346.xlsx']:
        add('rain-'+name, rain[name], release, '2025 edition', 'Canada', 'Source documentation',
            'metadata', 'Manifest only, upstream file not retained', name, 'rain/manifest.json',
            'rain/manifest.json', retrieved=rain['retrieved'])
    with ZipFile(ROOT/'rain/raw.zip') as archive:
        for station, item in sorted(rain['members'].items()):
            if digest(archive.read(item['path'])) != checked(item['sha256']):
                raise ValueError(f'Changed precipitation record {station}')
            add('rain-'+station, rain, release, '1961–2003 common years, screened 1949–2019',
                f"Alberta {station} ({item['latitude']}, {item['longitude']})",
                'Daily adjusted rainfall, snow water equivalent and quality-controlled precipitation',
                'mm', 'Original station member, see rain/coverage.csv for eligible years',
                item['path']+' by date', 'rain/raw.zip', 'rain/manifest.json', member=item['sha256'])

    sys.path.insert(0, str((ROOT/'drought').resolve()))
    import drought
    months = drought.verify()
    if drought.AB != grid['ab.json']['url'] or len(months) != 276:
        raise ValueError('Review drought boundary or months')
    for month in months:
        checked(month['sha256'])
    add('cdm', dict(url=drought.CDM, retrieved='2026-12-14'), 'Canadian Drought Monitor',
        '2003-01 through 2025-12', 'Alberta', 'Mapped area by month-end drought class',
        '% of province', 'Derived, includes unclassified area. Replay individual maps',
        'Append each file column to URL. Each sha256 in monthly.csv identifies its original raster.',
        'drought/monthly.csv', 'drought/monthly.csv', AAFC)
    return out.getvalue().encode('utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Regenerate the index after source review')
    args = parser.parse_args()
    expected = index()
    if args.write:
        INDEX.write_bytes(expected)
    elif INDEX.read_bytes() != expected:
        raise SystemExit('Climate source register changed. Review versions before rebuilding.')
    errors = check(INDEX)
    if errors:
        raise SystemExit('\n'.join(errors))
    print('Climate source register matches the manifests, snapshots and archived station members.')
