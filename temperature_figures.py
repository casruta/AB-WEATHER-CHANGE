"""Render the README temperature panels from the four clean chart inputs."""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
import numpy as np

from temperature_inputs import chart_tables

NAVY, RUST, INK, GREY = '#1A3A6E', '#B23F15', '#0B0C0F', '#5E5F66'
PAPER, RULE = '#F7F4ED', '#D8D1C2'


def signed(v):
    return f'{v:+.2f}'.replace('-', '−')


class Panel:
    def __init__(self, height, title, subtitle, stats):
        self.h = height
        self.fig = plt.figure(figsize=(6.4, height/100), layout='none', facecolor=PAPER)
        self.text(22, 32, title, 25, bold=True)
        self.text(22, 63, subtitle, 15, GREY)
        self.box(22, 90, 596, 87, NAVY)
        for i, (label, number) in enumerate(stats):
            x = 38 + 199*i
            if i:
                self.box(x-16, 105, 1, 57, '#7891B2')
            self.text(x, 114, label, 14, PAPER)
            self.text(x, 149, number, 26, PAPER, bold=True)

    def text(self, x, y, label, size=15, color=INK, bold=False, **kw):
        self.fig.text(x/640, 1-y/self.h, label, va='center', fontsize=size*.72,
                      color=color, weight='bold' if bold else 'normal', **kw)

    def box(self, x, y, w, h, color):
        self.fig.add_artist(Rectangle((x/640, 1-(y+h)/self.h), w/640, h/self.h,
                                      transform=self.fig.transFigure, fc=color, ec='none'))

    def section(self, y, title, note):
        self.text(22, y, title, 19, bold=True)
        self.text(22, y+26, note, 15, GREY)

    def axes(self, y, height, ticks):
        ax = self.fig.add_axes([.117, 1-(y+height)/self.h, .821, height/self.h])
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(False)
        ax.grid(axis='y', color=RULE, lw=.65)
        ax.tick_params(length=0, pad=6, labelsize=10.2, colors=GREY)
        ax.set_yticks(ticks)
        ax.axhline(0, lw=.9, color=GREY)
        return ax

    def finish(self, path, source):
        self.box(22, self.h-46, 596, 1, RULE)
        self.text(22, self.h-23, 'Source  ·  ECCC  ·  '+source,
                  15, GREY, family='monospace')
        self.fig.savefig(path, dpi=240, facecolor=PAPER)
        plt.close(self.fig)


def annual(data, out):
    sites = data.dropna(subset=['stations_mean_c'])
    diff = data.dropna(subset=['alberta_change_c'])
    changes = diff.alberta_change_c
    p = Panel(745, 'Alberta temperatures by year',
              'Provincial changes compared with the year before',
              [('Warmer years', str((changes>0).sum())), ('Cooler years', str((changes<0).sum())),
               (f'Change in {diff.year.iloc[-1]}', signed(changes.iloc[-1])+' °C')])
    p.section(210, 'Annual change across Alberta (°C)',
              'Rust bars show warmer years. Navy bars show cooler years.')
    ax = p.axes(262, 149, [-4,-2,0,2,4])
    ax.bar(diff.year, changes, width=.8, color=np.where(changes>0, RUST, NAVY))
    ax.set_xticks([diff.year.min(),1960,1970,1980,1990,2000,2010,diff.year.max()])
    ax.set_ylim(min(-4.5,changes.min()-.3), max(4.5,changes.max()+.3))
    ax.set_xlim(diff.year.min()-1, diff.year.max()+1)
    p.box(22, 457, 596, 1, RULE)
    p.section(487, 'Average temperature at eight stations (°C)',
              'Sites have equal weight. The dashed line is a trailing ten-year mean.')
    ax = p.axes(543, 112, [0,2,4,6])
    ax.plot(sites.year, sites.stations_mean_c, color=NAVY, lw=1.4)
    ax.plot(sites.year, sites.stations_mean_c.rolling(10).mean(), color=RUST, ls='--', lw=2)
    ax.set_xticks([sites.year.min(),1960,1970,1980,1990,2000,2010,sites.year.max()])
    ax.set_ylim(min(-.6,sites.stations_mean_c.min()-.3), max(6,sites.stations_mean_c.max()+.3))
    ax.set_xlim(sites.year.min(), sites.year.max())
    p.finish(out/'years.png', 'CanGridT and CanHomT')


def decades(data, rolling, seasons, out):
    delta = rolling.alberta_change_c
    p = Panel(1010, 'How Alberta changed by decade',
              f'{len(delta)} comparisons of consecutive ten-year averages across Alberta',
              [('Warmer periods', str((delta>0).sum())), ('Cooler periods', str((delta<0).sum())),
               (f'{rolling.start_year.iloc[-1]}–{rolling.end_year.iloc[-1]} change', signed(delta.iloc[-1])+' °C')])
    p.section(210, 'Calendar decades (°C)',
              'Each bar compares the decade shown with the previous decade.')
    ax = p.axes(265, 125, [0,.5,1])
    labels = [f'{y}s' for y in data.start_year]
    bars = ax.bar(labels, data.alberta_change_c, width=.61,
                  color=np.where(data.alberta_change_c>0, RUST, NAVY))
    ax.bar_label(bars, labels=[signed(v) for v in data.alberta_change_c],
                 padding=3, fontsize=10.8, weight='bold')
    ax.set_ylim(min(0, data.alberta_change_c.min()-.22), max(1.08, data.alberta_change_c.max()+.22))
    p.box(22, 437, 596, 1, RULE)
    p.section(465, 'Moving the dates one year at a time (°C)',
              'Each year marks the end of the later decade. Below zero means cooler.')
    ax = p.axes(518, 120, [-.5,0,.5,1])
    x = rolling.end_year.to_numpy()
    for positive, color in [(True,RUST),(False,NAVY)]:
        ax.fill_between(x, delta, 0, where=(delta>=0)==positive, interpolate=True, color=color)
    ax.plot(x, delta, color=INK, lw=.7)
    ax.set_xticks([x[0],1980,1990,2000,2010,x[-1]])
    ax.set_xlim(x[0],x[-1])
    p.box(22, 685, 596, 1, RULE)
    p.section(715, 'Seasonal change from the previous decade (°C)',
              'Darker cells show larger changes. Winter starts the previous December.')
    scale = LinearSegmentedColormap.from_list('change', [NAVY, '#E8E2D7', RUST])
    matrix = seasons.pivot(index='season', columns='start_year', values='alberta_change_c')
    for i, label in enumerate(labels):
        p.text(151+84*i, 782, label, 14, bold=True, ha='center')
    for j, season in enumerate(['winter','spring','summer','autumn']):
        y = 814+40*j
        p.text(22, y, season.title(), 15, bold=True)
        for i, v in enumerate(matrix.loc[season]):
            color = scale(.5+.5*v/matrix.abs().max().max())
            rgb = np.array(color[:3])
            luminance = (((rgb+.055)/1.055)**2.4) @ [.2126,.7152,.0722]
            p.box(110+84*i,y-19,82,38,color)
            p.text(151+84*i,y,signed(v),16,'white' if luminance<.18 else 'black',True,ha='center')
    p.finish(out/'decades.png', 'CanGridT')


def render(out):
    tables = chart_tables()
    annual(tables['annual'], out)
    decades(tables['decades'], tables['rolling'], tables['seasons'], out)
