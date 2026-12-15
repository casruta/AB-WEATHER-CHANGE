"""Draw station and drought charts from the repository root."""
import argparse
import os
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd

NAVY, RUST, GREY = '#1A3A6E', '#B23F15', '#5E5F66'


def panel(folder, fields, count, start, stop):
    df = pd.read_csv(Path('climate') / folder / 'annual.csv')
    df = df[df.year.between(start,stop)]
    years = list(range(start,stop+1))
    if count > 1:
        if df.station.nunique()!=count or df.duplicated(['station','year']).any():
            raise ValueError(f'Check the {folder} sample')
    groups = df.groupby('year')[fields]
    if groups.size().index.tolist()!=years or not groups.count().eq(count).all().all() or not groups.size().eq(count).all():
        raise ValueError(f'Incomplete {folder} record')
    return groups.mean()


def canvas(title, subtitle, footer, height=640):
    fig = plt.figure(figsize=(6.4,height/100),layout='none')
    fig.text(.03,1-14/height,title,va='top',weight='bold',fontsize=18.72)
    fig.text(.03,1-54/height,subtitle,va='top',color=GREY,linespacing=1.4)
    fig.text(.03,14/height,footer,fontfamily='monospace',fontsize=9.36,color=GREY)
    return fig


def axis(fig, pos, title, years, ticks):
    ax = fig.add_axes(pos)
    ax.set_title(title,fontsize=11.52,pad=10)
    ax.set_xticks(years)
    ax.set_yticks(ticks)
    ax.set_ylim(ticks[0],ticks[-1])
    ax.spines['left'].set_visible(False)
    ax.tick_params(length=0,pad=6)
    return ax


def pair(frame, title, note, footer, settings, years, destination):
    fig = canvas(title,note,footer)
    for lower, (label, field, colour, ticks) in zip([.54,.13],settings):
        series = frame[field]
        if series.min()<ticks[0] or series.max()>ticks[-1]:
            raise ValueError('Resize the chart to fit the data')
        ax = axis(fig,[.10,lower,.84,.247],label,years,ticks)
        ax.set_xlim(series.index.min(),series.index.max())
        ax.plot(series.index,series,color=colour,linewidth=1.6)
        ax.plot(series.index,series.rolling(10).mean(),color='#0B0C0F',ls='--',lw=1.65)
    fig.savefig(destination)
    plt.close(fig)


def main(output):
    output.mkdir(parents=True,exist_ok=True)
    if directory := os.environ.get('WEATHER_FONT_DIR'):
        for font in Path(directory).glob('*.ttf'):
            font_manager.fontManager.addfont(font)
    plt.style.use('docs/styles/velocity.mplstyle')
    key = 'Solid lines show annual values on separate scales.\nDashed lines average the year shown and the nine preceding years.'
    pair(panel('rain',['rain_mm','intensity_mm'],5,1961,2003),
         'Rainfall at five Alberta stations',key,
         'Source · ECCC AdjDlyRS   /   Each station has equal weight.',
         [('Average annual rainfall (mm)','rain_mm',NAVY,[200,300,400,500]),
          ('Average rainfall on days with at least 1 mm of rain (mm)','intensity_mm',RUST,[5,6,7,8,9])],
         [1961,1970,1980,1990,2003],output/'rain.png')
    pair(panel('temp',['hot30','cold20'],8,1949,2020),
         'Hot and cold days at eight Alberta stations',key,
         'Source · ECCC CanHomT V4   /   Each station has equal weight.',
         [('Average days per year with highs of 30 °C or more','hot30',RUST,[0,4,8,12,16]),
          ('Average days per year with lows below −20 °C','cold20',NAVY,[0,20,40,60,80])],
         [1949,1960,1975,1990,2005,2020],output/'extremes.png')
    area = panel('drought',['mean_d1plus_pct'],1,2003,2025).mean_d1plus_pct
    if area.min()<0 or area.max()>60:
        raise ValueError('Review drought extent scale')
    fig = canvas('How much of Alberta was in drought?',
                 'Each bar averages 12 month-end maps. The maps show the\nshare of the province in moderate or worse drought (D1 to D4).',
                 'Source · AAFC Canadian Drought Monitor   /   Area estimates',420)
    ax = axis(fig,[.10,.19,.85,.49],'Average share of Alberta in drought (%)',
              [2003,2007,2011,2015,2019,2022,2025],[0,15,30,45,60])
    ax.bar(area.index,area,width=.75,color=NAVY)
    ax.set_xlim(2002.4,2025.6)
    fig.savefig(output/'drought.png')
    plt.close(fig)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('climate/figures'))
    main(parser.parse_args().output)
