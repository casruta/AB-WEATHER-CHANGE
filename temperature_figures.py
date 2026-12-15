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
        self.text(22, 32, title, 26, bold=True)
        self.section_number = 0
        self.text(22, 63, subtitle, 15, GREY)
        for i, (label, number, detail, accent) in enumerate(stats):
            x = 22 + 202*i
            self.box(x, 88, 192, 106, RULE)
            self.box(x+1, 89, 190, 104, PAPER)
            self.box(x, 88, 192, 4, accent)
            self.text(x+12, 111, label, 15, bold=True)
            self.text(x+12, 143, number, 30, accent, bold=True)
            self.text(x+12, 177, detail, 14, GREY)

    def text(self, x, y, label, size=15, color=INK, bold=False, **kw):
        self.fig.text(x/640, 1-y/self.h, label, va='center', fontsize=size*.72,
                      color=color, weight='bold' if bold else 'normal', **kw)

    def box(self, x, y, w, h, color):
        self.fig.add_artist(Rectangle((x/640, 1-(y+h)/self.h), w/640, h/self.h,
                                      transform=self.fig.transFigure, fc=color, ec='none'))

    def section(self, y, title, note):
        self.section_number += 1
        self.text(22, y, f'{self.section_number:02}', 16, NAVY, family='monospace')
        self.text(54, y, title, 19, bold=True)
        self.text(22, y+26, note, 15, GREY)

    def axes(self, y, height, ticks):
        ax = self.fig.add_axes([.117, 1-(y+height)/self.h, .821, height/self.h])
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(False)
        ax.grid(axis='y', color=RULE, lw=.65)
        ax.tick_params(length=0, pad=6, labelsize=10.8, colors=GREY)
        ax.set_yticks(ticks)
        ax.axhline(0, lw=.9, color=GREY)
        return ax

    def finish(self, path, source):
        self.box(22, self.h-46, 596, 1, RULE)
        self.text(22, self.h-23, 'Source  ·  ECCC  ·  '+source,
                  15, GREY, family='monospace')
        self.fig.savefig(path, facecolor=PAPER)
        plt.close(self.fig)


def annual(data, out):
    sites = data.dropna(subset=['stations_mean_c'])
    diff = data.dropna(subset=['alberta_change_c'])
    changes = diff.alberta_change_c
    p = Panel(770, 'Alberta temperatures by year',
              f'{len(diff)} year-to-year comparisons across Alberta, {diff.year.min()-1}–{diff.year.max()}',
              [('Warmer years', str((changes>0).sum()), 'Above prior year', RUST),
               ('Cooler years', str((changes<0).sum()), 'Below prior year', NAVY),
               ('Latest change', signed(changes.iloc[-1])+' °C',
                f'{diff.year.iloc[-1]} vs. {diff.year.iloc[-2]}', RUST if changes.iloc[-1]>0 else NAVY)])
    p.section(230, 'Annual change across Alberta (°C)',
              'Each bar compares one year with the year before. Below zero means cooler.')
    ax = p.axes(286, 149, [-4,-2,0,2,4])
    ax.bar(diff.year, changes, width=.8, color=np.where(changes>0, RUST, NAVY))
    ax.set_xticks([diff.year.min(),1960,1970,1980,1990,2000,2010,diff.year.max()])
    ax.set_ylim(min(-4.5,changes.min()-.3), max(4.5,changes.max()+.3))
    ax.set_xlim(diff.year.min()-1, diff.year.max()+1)
    p.box(22, 481, 596, 1, RULE)
    p.section(511, 'Average temperature at eight stations (°C)',
              'Each site has equal weight. The dashed line is a ten-year moving average.')
    ax = p.axes(567, 112, [-2,0,2,4,6])
    ax.plot(sites.year, sites.stations_mean_c, color=NAVY, lw=1.4)
    ax.plot(sites.year, sites.stations_mean_c.rolling(10).mean(), color=INK, ls='--', lw=2)
    ax.set_xticks([sites.year.min(),1960,1970,1980,1990,2000,2010,sites.year.max()])
    ax.set_ylim(min(-2,sites.stations_mean_c.min()-.3), max(6,sites.stations_mean_c.max()+.3))
    ax.set_xlim(sites.year.min(), sites.year.max())
    p.finish(out/'years.png', 'CanGridT and CanHomT')


def decades(data, rolling, seasons, out):
    delta = rolling.alberta_change_c
    last = rolling.iloc[-1]
    p = Panel(1040, 'Alberta temperature by decade',
              f'{len(delta)} rolling comparisons of ten-year averages, {rolling.prior_start_year.min()}–{last.end_year:.0f}',
              [('Warmer periods', str((delta>0).sum()), 'Above prior decade', RUST),
               ('Cooler periods', str((delta<0).sum()), 'Below prior decade', NAVY),
               (f'{last.start_year:.0f}–{last.end_year:.0f}', signed(delta.iloc[-1])+' °C',
                f'vs. {last.prior_start_year:.0f}–{last.prior_end_year:.0f}', RUST if delta.iloc[-1]>0 else NAVY)])
    p.section(230, 'Rolling ten-year change (°C)',
              'Each year ends a ten-year period. Compare it with the previous ten years.')
    ax = p.axes(285, 120, [-.5,0,.5,1])
    x = rolling.end_year.to_numpy()
    for positive, color in [(True,RUST),(False,NAVY)]:
        ax.fill_between(x, delta, 0, where=(delta>=0)==positive, interpolate=True, color=color)
    ax.plot(x, delta, color=INK, lw=.7)
    ax.set_xticks([x[0],1980,1990,2000,2010,x[-1]])
    ax.set_xlim(x[0],x[-1])
    p.box(22, 450, 596, 1, RULE)
    p.section(480, 'Calendar decades (°C)',
              'Each bar compares the decade shown with the previous calendar decade.')
    ax = p.axes(540, 125, [0,.5,1])
    labels = [f'{y}s' for y in data.start_year]
    bars = ax.bar(labels, data.alberta_change_c, width=.61,
                  color=np.where(data.alberta_change_c>0, RUST, NAVY))
    ax.bar_label(bars, labels=[signed(v) for v in data.alberta_change_c],
                 padding=3, fontsize=10.8, weight='bold')
    ax.set_ylim(min(0, data.alberta_change_c.min()-.22), max(1.08, data.alberta_change_c.max()+.22))
    p.box(22, 712, 596, 1, RULE)
    p.section(742, 'Seasonal change from the previous decade (°C)',
              'Darker cells show larger changes. Winter starts the previous December.')
    scale = LinearSegmentedColormap.from_list('change', [NAVY, PAPER, RUST])
    matrix = seasons.pivot(index='season', columns='start_year', values='alberta_change_c')
    extent = matrix.abs().max().max() or 1
    for i, label in enumerate(labels):
        p.text(151+84*i, 812, label, 14, bold=True, ha='center')
    for j, season in enumerate(['winter','spring','summer','autumn']):
        y = 844+40*j
        p.text(22, y, season.title(), 15, bold=True)
        for i, v in enumerate(matrix.loc[season]):
            color = scale(.5+.5*v/extent)
            rgb = np.array(color[:3])
            luminance = (((rgb+.055)/1.055)**2.4) @ [.2126,.7152,.0722]
            p.box(110+84*i,y-19,82,38,color)
            p.text(151+84*i,y,signed(v),16,'white' if luminance<.18 else 'black',True,ha='center')
    p.finish(out/'decades.png', 'CanGridT')


def render(out):
    tables = chart_tables()
    annual(tables['annual'], out)
    decades(tables['decades'], tables['rolling'], tables['seasons'], out)
