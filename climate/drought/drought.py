"""Recalculate Alberta month-end mapped drought area from the AAFC 5 km CDM rasters."""
import calendar
import csv
from datetime import date
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
CDM = 'https://agriculture.canada.ca/atlas/data_donnees/canadianDroughtMonitor/data_donnees/tif/'
AB = 'https://geospatial.alberta.ca/titan/rest/services/boundary/goa_administrative_area/MapServer/0/query?where=1%3D1&outSR=4326&maxAllowableOffset=0.001&f=geojson'
FIELDS = ['d0','d1','d2','d3','d4','other','unclassified']


@lru_cache(None)
def boundary(x0, y0, path):
    """Select pixel centres within the province. Equal-area weights vary only by latitude."""
    import numpy as np
    import shapely
    from shapely.geometry import shape
    from pyproj import Transformer
    area = shape(json.loads(path.read_bytes())['features'][0]['geometry'])
    west, south, east, north = Transformer.from_crs(4326, 3857, always_xy=True).transform_bounds(*area.bounds)
    cols = np.arange(int((west-x0)//5000), 1+int((east-x0)//5000))
    rows = np.arange(int((y0-north)//5000), 1+int((y0-south)//5000))
    x = x0 + 5000*(cols+.5)
    y = y0 - 5000*(rows+.5)
    lon, lat = Transformer.from_crs(3857,4326,always_xy=True).transform(*np.meshgrid(x,y))
    sel = shapely.contains_xy(area,lon,lat)
    _,edges = Transformer.from_crs(3857,6933,always_xy=True).transform(
        np.full(len(rows)+1,x[0]), np.r_[y+2500,y[-1]-2500])
    weights = np.broadcast_to(-np.diff(edges)[:,None],sel.shape)[sel]
    return rows[np.where(sel)[0]], cols[np.where(sel)[1]], weights / weights.sum()


def summarize(path, province):
    import numpy as np
    from PIL import Image
    with Image.open(path) as im:
        tags = im.tag_v2
        if tags[33550][:2] != (5000.,5000.) or 'Mercator' not in tags[34737] or tags[33922][:3] != (0,0,0):
            raise ValueError(f'Check raster grid {path}')
        rows,cols,w = boundary(*tags[33922][3:5],province)
        inside = (rows>=0) & (cols>=0) & (rows<im.height) & (cols<im.width)
        pixels = np.full(len(rows),255,dtype='uint8')
        pixels[inside] = np.asarray(im)[rows[inside],cols[inside]].astype('uint8')
        if not np.isin(pixels,[0,1,2,3,4,5,255,128]).all():
            raise ValueError(f'Check raster classes {path}')
        counts = np.bincount(np.minimum(pixels,6),weights=w,minlength=7)*100
    return [f'{v:.6f}' for v in counts]


def annual(months):
    totals = {}
    for row in months:
        when = date.fromisoformat(row['date'])
        values = [float(row[field]) for field in FIELDS]
        if abs(sum(values)-100) > .00001 or any(not 0 <= x <= 100 for x in values):
            raise ValueError(f'Invalid provincial percentages for {when}')
        group = totals.setdefault(when.year,{})
        if when.month in group or when.day != calendar.monthrange(when.year,when.month)[1]:
            raise ValueError(f'Invalid month-end record {when}')
        group[when.month] = [sum(values[k:5]) for k in range(1,5)]
    table = [['year','mean_d1plus_pct','mean_d2plus_pct','mean_d3plus_pct','mean_d4_pct',
              'peak_d1plus_pct','peak_month','months_d1plus_at_least_half']]
    for year in range(2003,2026):
        group = totals.get(year,{})
        if len(group) != 12:
            raise ValueError(f'Incomplete year {year}')
        peak = max(sorted(group),key=lambda m:group[m][0])
        table.append([year,*[f'{sum(a)/12:.4f}' for a in zip(*group.values())],
                      f'{group[peak][0]:.4f}',peak,sum(a[0]>=50 for a in group.values())])
    if len(totals)!=23:
        raise ValueError('Unexpected year')
    return table


def verify():
    with (ROOT/'monthly.csv').open() as source:
        months = list(csv.DictReader(source))
    calc = [[str(v) for v in row] for row in annual(months)]
    with (ROOT/'annual.csv').open() as source:
        if list(csv.reader(source)) != calc:
            raise ValueError('Check annual.csv')
    for row in months:
        name = row['file'].lower()
        if name != 'cdm_'+row['date'].replace('-','_')+'.tif' or len(row['sha256'])!=64:
            raise ValueError('Check source register')
    return months


def replay(cache):
    cache.mkdir(parents=True,exist_ok=True)
    def obtain(name,url,digest):
        output = cache / name
        if not output.exists():
            output.write_bytes(urlopen(url,timeout=90).read())
        if sha256(output.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Source changed, review {name}')
        return output
    province = obtain('ab.json',AB,'dd77e322f77093c20bc17f162b2a216ca47f1c8ef53ce1acac6753b8f1315b9b')
    for row in verify():
        path = obtain(row['file'],CDM+row['file'],row['sha256'])
        if summarize(path,province) != [row[f] for f in FIELDS]:
            raise ValueError(f'Check source values {path}')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--replay',type=Path,help='cache directory for the optional full online audit')
    args = parser.parse_args()
    if args.replay:
        replay(args.replay)
    else:
        verify()
