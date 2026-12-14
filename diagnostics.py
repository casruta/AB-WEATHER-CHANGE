"""Secondary diagnostics for Alberta's annual and monthly gridded series."""
import csv
from pathlib import Path

import numpy as np
from scipy.stats import gamma, norm, t


def hac(x, y, lag):
    """Final coefficient and Newey-West standard error, with n/(n-k) correction."""
    n, k = x.shape
    if n <= k or not 0 <= lag < n or np.linalg.matrix_rank(x) < k:
        raise ValueError('Review sample size, lag or model rank')
    inverse = np.linalg.inv(x.T @ x)
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    scores = (x @ inverse[:, -1]) * (y - x @ beta)
    variance = scores @ scores
    for h in range(1, lag + 1):
        variance += 2 * (1 - h / (lag + 1)) * (scores[h:] @ scores[:-h])
    return beta[-1], np.sqrt(variance * n / (n - k))


def models(temp, rain):
    result = []
    years = np.array(sorted(temp))
    time = (years - years.mean()) / 10
    x = np.column_stack((np.ones(len(time)), time, time ** 2 / 2))
    ty = np.array([temp[y] for y in years])
    both = sorted(rain)
    z = np.column_stack((np.ones(len(both)), (both - np.mean(both)) / 10,
                         [temp[y] for y in both]))
    py = np.array([rain[y] for y in both])
    for lag in (4, 1, 8):
        pair = []
        for term, unit, periods, design, outcome in [
                ('acceleration', 'C/decade^2', years, x, ty),
                ('association', 'mm/C', both, z, py)]:
            beta, se = hac(design, outcome, lag)
            if not np.isfinite(se) or se <= 0:
                raise ValueError('Degenerate uncertainty estimate')
            df = len(periods) - design.shape[1]
            margin = t.ppf(.975, df) * se
            p = 2 * t.sf(abs(beta / se), df)
            pair.append(dict(term=term, start=periods[0], end=periods[-1], n=len(periods),
                             lag=lag, estimate=beta, se=se, low=beta-margin, high=beta+margin,
                             p=p, p_holm=p, unit=unit))
        first = min(r['p'] for r in pair)
        for row in pair:
            row['p_holm'] = min(1, max(row['p'], 2 * first))
        result.extend(pair)
    return result


def spi12(monthly):
    """Fit positive rolling totals to separate distributions by ending month."""
    dates = sorted(monthly)
    if not dates or any(m < 1 or m > 12 for y, m in dates) or any(
            np.diff([12*y + m for y, m in dates]) != 1):
        raise ValueError('Require consecutive monthly observations')
    rain = np.array([monthly[k] for k in dates])
    if len(rain) < 12 or not np.isfinite(rain).all() or min(rain) < 0:
        raise ValueError('Invalid monthly precipitation')
    totals = dict(zip(dates[11:], np.convolve(rain, np.ones(12), mode='valid'), strict=True))
    if min(totals.values()) <= 0:
        raise ValueError('Cannot fit positive-only model to zero totals')
    fits = {}
    for month in range(1, 13):
        ref = [v for (y, m), v in totals.items() if 1961 <= y <= 1990 and m == month]
        if len(ref) != 30 or min(ref) == max(ref):
            raise ValueError('Require full, varying reference period')
        fits[month] = gamma(*gamma.fit(ref, floc=0))
    rows = []
    for (year, month), total in totals.items():
        p = fits[month].cdf(total)
        if not 0 < p < 1:
            raise ValueError('Check fit before interpreting tails')
        rows.append(dict(year=year, month=month, total_12m_mm=total, spi12=norm.ppf(p)))
    return rows


def flags(temp, rain, spi):
    ref = range(1961, 1991)
    cold, warm = np.quantile([temp[y] for y in ref], [.1, .9])
    dry, wet = np.quantile([rain[y] for y in ref], [.1, .9])
    dec = {r['year']: r for r in spi if r['month'] == 12}
    rows = []
    for y in sorted(rain):
        v, p = temp[y], rain[y]
        if not np.isclose(dec[y]['total_12m_mm'], p, rtol=0, atol=.01):
            raise ValueError(f'Annual and monthly precipitation disagree in {y}')
        rows.append(dict(year=y, temp_anomaly_c=v, precip_mm=p, warm=int(v > warm),
                         cold=int(v < cold), wet=int(p > wet), dry=int(p < dry),
                         warm_dry=int(v > warm and p < dry),
                         spi12_dry_dec=int(dec[y]['spi12'] <= -1)))
    groups = []
    for start in (1961, 1991):
        period = [r for r in rows if start <= r['year'] < start + 30]
        if len(period) != 30:
            raise ValueError('Incomplete comparison period')
        counts = {f: sum(r[f] for r in period) for f in
                  ('warm', 'cold', 'wet', 'dry', 'warm_dry', 'spi12_dry_dec')}
        groups.append(dict(start=start, end=start+29, years=30, **counts))
    return rows, groups


def load(path, column, monthly=False):
    values = {}
    with path.open(encoding='utf8') as src:
        for r in csv.DictReader(src):
            year = int(r['year'])
            if r['region'] != 'Alberta' or r[column] == '':
                continue
            key = (year, int(r['month'])) if monthly else year
            if key in values or not np.isfinite(float(r[column])):
                raise ValueError(f'Invalid or duplicate observation {key}')
            values[key] = float(r[column])
    if not values:
        raise ValueError('Missing Alberta series')
    # A contiguous monthly series can begin before the first complete year.
    if monthly and any(not 1 <= m <= 12 for _, m in values):
        raise ValueError('Invalid month')
    periods = [12*y + m for y, m in values] if monthly else list(values)
    if len(values) != max(periods) - min(periods) + 1:
        raise ValueError('Missing Alberta data')
    return values


def run(grid='climate/grid', output='climate/results'):
    grid, output = Path(grid), Path(output)
    temp = load(grid/'annual.csv', 'temp_anomaly_c')
    rain = load(grid/'annual.csv', 'precip_mm')
    spi = spi12(load(grid/'monthly.csv', 'precip_mm', monthly=True))
    if not rain.keys() <= temp.keys() or {r['year'] for r in spi if r['month'] == 12} != rain.keys():
        raise ValueError('Review changing observation periods')
    annual, periods = flags(temp, rain, spi)
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in [('models', models(temp, rain)), ('spi12', spi),
                       ('annual_flags', annual), ('unusual', periods)]:
        with (output / f'{name}.csv').open('w', encoding='utf8', newline='') as dest:
            writer = csv.writer(dest, lineterminator='\n')
            writer.writerow(rows[0])
            for row in rows:
                writer.writerow([f'{v:.8g}' if isinstance(v, (float, np.floating)) else v
                                 for v in row.values()])


if __name__ == '__main__':
    run()
