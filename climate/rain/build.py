"""Rebuild complete daily precipitation panels from pinned ECCC AdjDlyRS files."""
import argparse
import calendar
import csv
import hashlib
import itertools
import json
from statistics import quantiles
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
META = json.loads((ROOT/'manifest.json').read_text())
START, END = 1961, 2003


def digest(data):
    return hashlib.sha256(data).hexdigest()


def values(row):
    return tuple(float(row[a:b]) for a,b in [(46,54),(76,84),(102,111)])


def write(path, rows):
    with path.open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def select(coverage):
    """Longest ≥5-station window, preferring recent years if length ties."""
    best = (0,0)
    for start in range(1949,2020):
        eligible = set(coverage)
        for end in range(start,2020):
            eligible = {s for s in eligible if end in coverage[s]}
            if len(eligible) < 5:
                break
            best = max(best, (end-start+1,end))
    length, end = best
    start = end-length+1
    if (start,end) != (START,END):
        raise ValueError('Review changed coverage before accepting a new sample')
    return sorted(s for s,years in coverage.items() if set(range(start,end+1)) <= years)


def extract(source, out):
    if not source.exists():
        urlretrieve(META['url'],source)
    if digest(source.read_bytes()) != META['sha256']:
        raise ValueError('Unreviewed federal release')
    coverage = {}
    with ZipFile(source) as z:
        names = {Path(n).name[:7]:n for n in z.namelist()
                 if n.endswith('_QCdRSP.txt') and Path(n).name.startswith('3')}
        for st,n in names.items():
            valid = {}
            for row in z.read(n).splitlines()[1:]:
                y = int(row[8:12])
                if 1949 <= y <= 2019 and min(values(row)) >= 0:
                    valid.setdefault(y,set()).add(date(y,int(row[12:14]),int(row[14:16])))
            coverage[st] = {y for y,days in valid.items() if len(days)==365+calendar.isleap(y)}
        selected = select(coverage)
        if selected != sorted(META['members']):
            raise ValueError('Review station selection')
        with ZipFile(out/'raw.zip','w') as subset:
            for st in selected:
                n = names[st]
                subset.writestr(ZipInfo(n),z.read(n),ZIP_DEFLATED)
    write(out/'coverage.csv',[dict(station=s,complete_years=' '.join(map(str,sorted(coverage[s]))))
                              for s in sorted(coverage)])


def metrics(rows, threshold):
    rain,snow,p = zip(*rows)
    wet = [r for r in rain if r>=1]
    dry = [len(list(group)) for flag,group in itertools.groupby(p,key=lambda x:x<1) if flag]
    return dict(rain_mm=round(sum(rain),3),rain_days=len(wet),
                intensity_mm=round(sum(wet)/len(wet),6) if wet else '',
                **{f'rain{k}':sum(r>=k for r in rain) for k in (10,20,30,50)},
                rx1_mm=max(rain),rx5_mm=round(max(sum(rain[i:i+5]) for i in range(len(rows)-4)),3),
                top5_pct=round(100*sum(sorted(rain)[-5:])/sum(rain),6) if sum(rain) else '',
                snow_water_mm=round(sum(snow),3),precip_mm=round(sum(p),3),
                rain_pct=round(100*sum(rain)/(sum(rain)+sum(snow)),6) if sum(rain)+sum(snow) else '',
                dry_days=max(dry,default=0),
                **{f'dry{k}':sum(length>=k for length in dry) for k in (14,21,30)},
                qc_delta_mm=round(sum(p)-sum(rain)-sum(snow),3),
                wet_p99_mm=round(threshold,6),above_p99=sum(r>threshold for r in rain))


def build(raw, out):
    annual,monthly,seasons,extended = [],[],[],[]
    with (out/'coverage.csv' if (out/'coverage.csv').exists() else ROOT/'coverage.csv').open() as f:
        coverage = {row['station']:set(map(int,row['complete_years'].split())) for row in csv.DictReader(f)}
    if select(coverage) != sorted(META['members']):
        raise ValueError('Unexpected station selection')
    with ZipFile(raw) as z:
        for st,item in sorted(META['members'].items()):
            data = z.read(item['path'])
            if digest(data) != item['sha256']:
                raise ValueError('Changed source member')
            observations = {}
            for row in data.splitlines()[1:]:
                y = int(row[8:12])
                if y in coverage[st]:
                    d = date(y,int(row[12:14]),int(row[14:16]))
                    if d in observations or row[:7].decode()!=st or min(values(row))<0:
                        raise ValueError(f'Check {st} {d}')
                    observations[d] = values(row)
            def dates(a,b):
                return [a+timedelta(i) for i in range((b-a).days)]
            threshold = quantiles([r for d,(r,_,_) in observations.items() if 1961<=d.year<=1990 and r>=1],
                                  n=100,method='inclusive')[-1]
            for y in sorted(coverage[st]):
                days = dates(date(y,1,1),date(y+1,1,1))
                record = dict(station=st,year=y,**metrics([observations[d] for d in days],threshold))
                extended.append(record)
                if not START<=y<=END:
                    continue
                annual.append(record)
                for m in range(1,13):
                    monthly.append(dict(station=st,year=y,month=m,
                                        **metrics([observations[d] for d in days if d.month==m],threshold)))
                if y>START:
                    snowy = [d for d in dates(date(y-1,7,1), date(y,7,1)) if observations[d][1]>=1]
                    seasons.append(dict(station=st,end_year=y,first=snowy[0] if snowy else '',
                                        last=snowy[-1] if snowy else '',snow_days=len(snowy),
                                        span_days=(snowy[-1]-snowy[0]).days+1 if snowy else ''))
    for name,rows in [('annual',annual),('extended',extended),('monthly',monthly),('snow_season',seasons)]:
        write(out/(name+'.csv'),rows)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,help='Download if absent and audit the entire pinned federal ZIP')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    if args.source:
        extract(args.source,args.out)
    build((args.out if args.source else ROOT)/'raw.zip',args.out)
