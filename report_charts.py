"""Render the two README comparisons from their public CSV tables."""
import argparse
import calendar
import csv
import math
import os
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager, ticker
from matplotlib.patches import Patch

STYLE = Path(__file__).resolve().parent / "docs/styles/velocity.mplstyle"
NAVY, RUST, GREY = "#1A3A6E", "#B23F15", "#5E5F66"


def read_table(path):
    with path.open(encoding="utf8", newline="") as source:
        rows = list(csv.DictReader(source))
    if not rows:
        raise ValueError(f"No observations in {path}")
    labels = []
    for i, row in enumerate(rows, 1):
        month, end = int(row["month"]), int(row["end_day"])
        if month != i or not 1 <= month <= 12 or not 1 <= end <= calendar.monthrange(2026, month)[1]:
            raise ValueError(f"Check month and cutoff in {path}")
        label = calendar.month_abbr[month]
        if end != calendar.monthrange(2026, month)[1]:
            label += f" 1–{end}" if end > 1 else " 1"
        labels.append(label)
    return rows, labels


def plot(rows, labels, destination, *, snow):
    height = 224 + len(rows) * (46 if snow else 36)
    fig = plt.figure(figsize=(6.4, height / 100), layout="none")
    ax = fig.add_axes([.17, 94 / height, .79, 1 - 224 / height])
    if snow:
        title = "Snowfall at Edmonton International Airport"
        subtitle = "The bars compare new snow over the same dates in both years."
        xlabel = "New snowfall (cm)"
        ax.legend(handles=[Patch(color=NAVY, label="2025 (upper row)"), Patch(color=RUST, label="2026 (lower row)")],
                  loc="lower left", bbox_to_anchor=(-.17, 1), ncols=2, borderaxespad=.25)
        fields = ["snow_2025_cm", "snow_2026_cm"]
    else:
        title = "Edmonton-area temperatures in 2026"
        subtitle = ("Each month compares daily mean temperatures with the 2000–2024\n"
                    "average for the same stations and calendar days. Zero means a match.")
        xlabel = "Difference from the historical average (°C)"
        fields = ["difference_c"]
    fig.text(.035, 1 - 16 / height, title, fontsize=18.72, weight="bold", va="top")
    fig.text(.035, 1 - 56 / height, subtitle, color=GREY, va="top", linespacing=1.35)
    fig.text(.035, 15 / height, "Source  ·  Environment and Climate Change Canada" +
             ("  ·  Station 50149" if snow else ""), family="monospace", size=9.36, color=GREY)

    extent = 1
    for i, row in enumerate(rows):
        for j, key in enumerate(fields):
            y = i + ((j - .5) * .4 if snow else 0)
            if not row[key].strip():
                ax.annotate("Incomplete" if snow else "No matches", (0, y),
                            xytext=(4, 0), textcoords="offset points", va="center", size=10.8)
                continue
            value = float(row[key])
            if not math.isfinite(value) or (snow and value < 0):
                raise ValueError(f"Check {key} for {labels[i]}")
            extent = max(extent, abs(value))
            colour = (NAVY, RUST)[j] if snow else (NAVY if value < 0 else RUST)
            ax.barh(y, value, height=.32 if snow else .56, color=colour)
            text = f"{value:.1f}" if snow else (f"{value:+.2f}" if abs(value) >= .005 else "0.00")
            ax.annotate(text.replace("-", "−"), (value, y),
                        xytext=(-4 if value < 0 else 4, 0), textcoords="offset points",
                        va="center", ha="right" if value < 0 else "left", size=10.8)

    ax.set_yticks(range(len(rows)), labels)
    ax.set_ylim(len(rows)-.5, -.5)
    ax.set_xlim((0, 1.14 * extent) if snow else (-1.3 * extent, 1.3 * extent))
    ax.xaxis.set_major_locator(ticker.MaxNLocator(nbins=7, steps=[1, 2, 5, 10]))
    ax.set_xlabel(xlabel, labelpad=7)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.grid(False)
    ax.grid(True, axis="x")
    ax.spines["left"].set_visible(False)
    ax.axvline(0, color=GREY, linewidth=1, clip_on=False)
    fig.savefig(destination)
    plt.close(fig)


def render(tables, output):
    if directory := os.environ.get("WEATHER_FONT_DIR"):
        for font in sorted(Path(directory).glob("*.ttf")):
            font_manager.fontManager.addfont(font)
    output.mkdir(parents=True, exist_ok=True)
    with mpl.style.context(STYLE):
        plot(*read_table(tables / "snow.csv"), output / "snowfall.png", snow=True)
        plot(*read_table(tables / "temperature.csv"), output / "temperature.png", snow=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", type=Path, default=Path("report"))
    parser.add_argument("--output", type=Path, default=Path("report"))
    args = parser.parse_args()
    render(args.tables, args.output)
