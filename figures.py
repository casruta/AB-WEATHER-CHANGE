"""Render public trend figures from the saved ECCC grid summaries at repo root."""
import json
import os
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager, ticker
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Polygon
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from temperature_inputs import chart_tables
from docs.tools.chart_labels import aligned_values, check_labels

GRID = Path('climate/grid')
OUT = Path(os.environ.get('CLIMATE_OUTPUT', 'climate/figures'))
T, P = 'temp_anomaly_c', 'precip_mm'
NAVY, RUST, GREY = '#1A3A6E', '#B23F15', '#5E5F66'
SOURCES = 'CanGridT and CanGridP'


def save(fig, name):
    fig.savefig(OUT / f'{name}.png')
    plt.close(fig)


def canvas(height, title, subtitle, data):
    fig = plt.figure(figsize=(6.4, height / 100), layout='none')
    fig.text(.035, 1 - 20 / height, title, fontsize=18.72, weight='bold', va='top')
    fig.text(.035, 1 - 59 / height, subtitle, va='top', color=GREY, linespacing=1.3)
    fig.text(.035, 15 / height, f'Source  ·  Environment and Climate Change Canada  ·  {data}',
             color=GREY, family='monospace', fontsize=9.36, va='bottom')
    return fig


def observations(rows, field):
    series = rows.set_index('year')[field].dropna().sort_index()
    years = series.index.to_numpy(dtype=int)
    values = series.to_numpy(dtype=float)
    if len(series) < 2 or not np.isfinite(values).all() or not np.all(np.diff(years) == 1):
        raise ValueError(f'Expected one finite observation per consecutive year for {field}')
    return years, values


def period(years):
    return f'{years[0]}–{years[-1]}'


def signed(value, places=2):
    return f'{value:+.{places}f}'.replace('-', '−') if round(value, places) else '0'


def timeline(ax, years):
    ax.set_xlim(years[0] - 1, years[-1] + 1)
    ticks = [y for y in years if y % 10 == 0 and years[0]+7 <= y <= years[-1]-7]
    ax.set_xticks([years[0], *ticks, years[-1]])
    ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
    ax.tick_params(length=0, pad=6)


def fitted(ax, years, values, unit):
    a, b = np.polyfit(years, values, 1)
    ax.plot(years, values, color=NAVY, label='Annual values')
    ax.plot(years, a * years + b, color=RUST, ls='--', linewidth=2,
            label=f'Linear trend ({signed(a * 10)} {unit} per decade)')
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.01), ncol=2, borderaxespad=0,
              borderpad=0, columnspacing=1.2)
    timeline(ax, years)


def temperature(rows):
    years, t = observations(rows, T)
    fig = canvas(655, 'Alberta’s annual temperature',
                 f'From {years[0]} to {years[-1]}, how did each year compare with the 1961–1990\n'
                 'average and with the previous year?', 'CanGridT')
    top = fig.add_axes([.12, .52, .83, .25])
    top.set_ylabel('Difference from average (°C)')
    fitted(top, years, t, '°C')
    top.axhline(0, color=GREY, lw=.9, zorder=1)
    delta = np.diff(t)
    fig.text(.035, .409, 'Change from the previous year', weight='bold', fontsize=13)
    fig.text(.035, .364, 'Bars above zero mean the year was warmer than the one before.',
             color=GREY)
    bottom = fig.add_axes([.12, .112, .83, .21])
    bottom.bar(years[1:], delta, color=np.where(delta > 0, RUST, NAVY), width=.86)
    bottom.set_ylabel('Annual change (°C)')
    bottom.axhline(0, color=GREY, lw=.9)
    timeline(bottom, years[1:])
    save(fig, 'annual')


def station_temperature(rows):
    years, values = observations(rows, 'stations_mean_c')
    fig = canvas(420, 'Temperature at eight Alberta stations',
                 f'Annual mean temperatures from {years[0]} to {years[-1]}. Each station has the same\n'
                 'weight. The ten-year average ends in the year shown.', 'CanHomT')
    ax = fig.add_axes([.12, .18, .83, .46])
    ax.plot(years, values, color=NAVY, label='Annual mean')
    smooth = pd.Series(values).rolling(10).mean()
    ax.plot(years, smooth, color=RUST, ls='--', lw=2, label='Ten-year average')
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.01), ncol=2, borderaxespad=0,
              borderpad=0, columnspacing=1.2)
    timeline(ax, years)
    ax.axhline(0, color=GREY, lw=.9, zorder=1)
    ax.set_ylabel('Mean temperature (°C)')
    save(fig, 'years')


def decade_temperature(calendar, rolling):
    fig = canvas(655, 'Alberta’s temperature by decade',
                 'Each bar compares a ten-year average with the previous ten years.\n'
                 'Positive values mean warmer conditions. Negative values mean cooler.', 'CanGridT')
    top = fig.add_axes([.12, .55, .83, .22])
    bottom = fig.add_axes([.12, .115, .83, .22])
    fig.text(.035, .813, 'Calendar decades', weight='bold', fontsize=13)
    fig.text(.035, .418, 'Moving the dates forward one year at a time', weight='bold', fontsize=13)
    fig.text(.035, .374, 'Each year marks the end of the later ten-year period.', color=GREY)
    changes = calendar.alberta_change_c
    bars = top.bar([f'{y}s' for y in calendar.start_year], changes, width=.61,
                   color=np.where(changes > 0, RUST, NAVY))
    centres = [bar.get_x() + bar.get_width()/2 for bar in bars]
    labels = aligned_values(top, centres, changes, offset=24)
    years, delta = observations(rolling.rename(columns={'end_year': 'year'}), 'alberta_change_c')
    bottom.bar(years, delta, color=np.where(delta > 0, RUST, NAVY), width=.86)
    timeline(bottom, years)
    lo, hi = min(0, delta.min()), max(0, delta.max())
    margin = .21 * (hi - lo or 1)
    for ax in (top, bottom):
        ax.set_ylim(lo-margin, hi+margin)
        ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
        ax.axhline(0, color=GREY, lw=.9)
        ax.tick_params(length=0, pad=6)
        ax.set_ylabel('Change (°C)')
    check_labels(fig, labels)
    save(fig, 'decades')


def precipitation(rows):
    years, p = observations(rows, P)
    fig = canvas(420, 'Alberta’s annual precipitation',
                 f'Each annual total from {years[0]} to {years[-1]} includes rain and the water\n'
                 'equivalent of snow and other frozen precipitation.', 'CanGridP')
    ax = fig.add_axes([.142, .17, .81, .47])
    fitted(ax, years, p, 'mm')
    ax.set_ylabel('Total precipitation (mm)')
    save(fig, 'precipitation')


def seasonal(rows):
    categories = ['Winter', 'Spring', 'Summer', 'Autumn']
    fig = canvas(474, 'Seasonal trends across Alberta',
                 'Each bar shows the estimated change per decade. The panels use\n'
                 'different scales for temperature and total precipitation.', SOURCES)
    for i, (field, name, unit) in enumerate([(T, 'Temperature', '°C'), (P, 'Precipitation', 'mm')]):
        samples = [observations(rows.loc[rows.season == season], field) for season in categories]
        changes = [np.polyfit(x, y, 1)[0] * 10 for x, y in samples]
        ax = fig.add_axes([.16 + i * .42, .235, .365, .4])
        span = max(abs(v) for v in changes) or 1
        low = min(changes) < 0
        high = max(changes) > 0
        ax.set_xlim(-span * 1.75 if low else 0, span * 1.75 if high or not low else 0)
        ax.set_ylim(3.5, -.5)
        years = {period(x) for x, _ in samples}
        ax.set_title(name + ' (' + unit + ')', loc='center', fontsize=12.5, pad=33)
        dates = period(samples[1][0])
        if len(years) > 1:
            starts = [x[0] for x, _ in samples]
            stops = [x[-1] for x, _ in samples]
            if len(set(starts[1:])) != 1 or len(set(stops)) != 1:
                raise ValueError('Review seasonal windows')
            dates += f'  ·  winter from {starts[0]}'
        ax.text(.5, 1.08, dates, ha='center', transform=ax.transAxes,
                color=GREY, fontsize=9.5 if len(years) > 1 else 10.8)
        ax.set_yticks(range(4), categories if not i else [''] * 4)
        ax.tick_params(length=0, pad=6)
        ax.grid(False)
        ax.spines['left'].set_visible(False)
        ax.axvline(0, color=GREY, lw=.9, clip_on=False)
        ax.xaxis.set_major_locator(ticker.MaxNLocator(nbins=4))
        ax.grid(True, axis='x')
        ax.set_xlabel(f'{unit} per decade')
        for j, v in enumerate(changes):
            ax.barh(j, v, height=.51, color=RUST if v > 0 else NAVY)
            ax.annotate(signed(v), (v, j), xytext=(4 if v >= 0 else -4, 0),
                        textcoords='offset points', va='center',
                        ha='left' if v >= 0 else 'right', fontsize=10.8)
    save(fig, 'seasons')


def local_trends(ax, points, key, edge, cmap, norm):
    """Give each display pixel its nearest grid value, preserving large gaps."""
    def xyz(lon, lat):
        x, y = np.deg2rad(lon), np.deg2rad(lat)
        return 6371 * np.column_stack([np.cos(x)*np.cos(y), np.sin(x)*np.cos(y), np.sin(y)])

    grid = cKDTree(xyz(points.lon, points.lat))
    lon, lat = np.meshgrid(np.linspace(-120.15, -109.85, 360), np.linspace(48.9, 60.1, 630))
    distance, nearest = grid.query(xyz(lon.ravel(), lat.ravel()))
    values = points[key].to_numpy(dtype=float)[nearest]
    values[distance > 14] = np.nan
    return ax.imshow(values.reshape(lat.shape), origin='lower', extent=[-120.15, -109.85, 48.9, 60.1],
                     aspect=ax.get_aspect(), interpolation='nearest', cmap=cmap, norm=norm,
                     clip_path=edge)


def maps(annual):
    geo = json.loads((GRID / 'ab.json').read_text())
    outline = np.asarray(geo['features'][0]['geometry']['coordinates'][0])
    cells = pd.read_csv(GRID / 'map.csv')
    fig = canvas(610, 'Where did Alberta’s climate change?',
                 'Each colour shows the estimated local trend per decade.\n'
                 'The maps use different units and observation periods.', SOURCES)
    for i, (source, key, label, unit) in enumerate([
            (T, 'temp_c_decade', 'Temperature', '°C'), (P, 'precip_mm_decade', 'Precipitation', 'mm')]):
        years, _ = observations(annual, source)
        points = cells.dropna(subset=[key])
        left = .06 + .49 * i
        ax = fig.add_axes([left, .224, .39, .50])
        ax.set_axis_off()
        ax.set_aspect(1 / np.cos(np.deg2rad(54.5)))
        ax.set_title(f'{label}  ·  {period(years)}', fontsize=11.7, loc='center', pad=8)
        ax.set_xlim(-120.15, -109.85)
        ax.set_ylim(48.9, 60.1)
        edge = Polygon(outline, facecolor='none', edgecolor=GREY, lw=.8, zorder=3)
        ax.add_patch(edge)
        lo, hi = points[key].min(), points[key].max()
        extent = max(abs(lo), abs(hi)) or 1
        colors = [NAVY, '#F7F4ED', RUST]
        if lo >= 0:
            colors = ['#F7F4ED', RUST]
        cmap = LinearSegmentedColormap.from_list('trend', colors)
        norm = Normalize(0 if lo >= 0 else -extent, extent)
        marks = local_trends(ax, points, key, edge, cmap, norm)
        bar = fig.colorbar(marks, cax=fig.add_axes([left, .168, .39, .023]),
                           orientation='horizontal', ticks=np.linspace(norm.vmin, norm.vmax, 5),
                           format=ticker.FuncFormatter(lambda x, _, precision=2-i: signed(x, precision)))
        bar.ax.tick_params(length=0, pad=5, labelsize=10)
        bar.set_label(f'{unit} per decade', labelpad=6)
    save(fig, 'maps')


def main():
    if directory := os.environ.get('WEATHER_FONT_DIR'):
        for font in sorted(Path(directory).glob('*.ttf')):
            font_manager.fontManager.addfont(font)
    OUT.mkdir(parents=True, exist_ok=True)
    annual = pd.read_csv(GRID / 'annual.csv').query("region == 'Alberta'")
    seasons = pd.read_csv(GRID / 'seasonal.csv').query("region == 'Alberta'")
    with mpl.style.context('docs/styles/velocity.mplstyle'):
        temperature(annual)
        tables = chart_tables()
        station_temperature(tables['annual'])
        decade_temperature(tables['decades'], tables['rolling'])
        precipitation(annual)
        seasonal(seasons)
        maps(annual)


if __name__ == '__main__':
    main()
