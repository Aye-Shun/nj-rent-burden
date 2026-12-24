"""Draws the README's two charts, each for GitHub's light and dark theme.

    python charts.py
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analysis import STATEWIDE, compare, load

THEMES = {
    "light": {"back": "#ffffff", "ink": "#1f2328", "quiet": "#59636e", "grid": "#e3e7eb", "county": "#257de0", "state": "#f47230"},
    "dark": {"back": "#0d1117", "ink": "#f0f6fc", "quiet": "#9198a1", "grid": "#262c36", "county": "#338ced", "state": "#e76624"},
}
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
plt.rcParams["font.size"] = 11


def blank(colors, width, height, title, subtitle):
    figure, axes = plt.subplots(figsize=(width, height), facecolor=colors["back"])
    axes.set_facecolor(colors["back"])
    axes.spines[:].set_visible(False)
    axes.tick_params(length=0, colors=colors["quiet"])
    figure.text(0.02, 1 - 0.3 / height, title, color=colors["ink"], fontsize=15, fontweight="bold", va="center")
    figure.text(0.02, 1 - 0.6 / height, subtitle, color=colors["quiet"], fontsize=11, va="center")
    return figure, axes


def changes(colors, data):
    result = compare(data)
    rows = result.drop(list(STATEWIDE)).sort_values("change")
    state = result.loc["New Jersey"]
    height = 7.4
    figure, axes = blank(
        colors, 8.4, height, "Most counties' change can't be told apart from zero",
        "Points added to the share of renters paying 30% or more of income, 2019 to 2025, with 90% margins of error",
    )
    figure.subplots_adjust(left=0.15, right=0.97, top=1 - 0.95 / height, bottom=0.07)
    axes.axvline(0, color=colors["quiet"], linewidth=1.2, zorder=1)
    for y, (_, row) in enumerate(rows.iterrows()):
        clear = row["p"] < 0.1
        axes.hlines(y, row["change"] - row["moe"], row["change"] + row["moe"], color=colors["county"], linewidth=2, alpha=1 if clear else 0.45)
        axes.plot(row["change"], y, "o", markersize=8, color=colors["county"] if clear else colors["back"], markeredgecolor=colors["county"], markeredgewidth=2)
    top = len(rows) + 0.7
    axes.hlines(top, state["change"] - state["moe"], state["change"] + state["moe"], color=colors["state"], linewidth=3)
    axes.plot(state["change"], top, "o", markersize=10, color=colors["state"])
    axes.text(state["change"] + state["moe"] + 1, top, f"+{state['change']:.1f}, and the margin stays clear of zero", color=colors["ink"], va="center",
              bbox={"facecolor": colors["back"], "edgecolor": "none", "pad": 1})
    axes.text(39.5, 0.1, "Filled: clear of zero on its own.\nNone still is after allowing for 21 tests.", color=colors["quiet"], ha="right", va="bottom", fontsize=10,
              bbox={"facecolor": colors["back"], "edgecolor": "none", "pad": 3})
    axes.set_yticks([*range(len(rows)), top], [*rows.index, "New Jersey"], color=colors["ink"])
    axes.get_yticklabels()[-1].set_fontweight("bold")
    axes.set_ylim(-0.8, top + 0.8)
    axes.set_xlim(-35, 40)
    ticks = range(-30, 41, 10)
    axes.set_xticks(ticks, [f"{t:+}" if t else "0" for t in ticks])
    axes.grid(axis="x", color=colors["grid"], linewidth=0.8)
    axes.set_axisbelow(True)
    return figure


def sussex(colors, data):
    height = 3.9
    figure, axes = blank(
        colors, 8.4, height, "Sussex County's 24-point jump, year by year",
        "Share of renters paying 30% or more of income, with 90% margins of error. The state's are smaller than its dots.",
    )
    figure.subplots_adjust(left=0.07, right=0.86, top=1 - 0.95 / height, bottom=0.1)
    for place, color, shift in (("New Jersey", colors["state"], 0.05), ("Sussex", colors["county"], -0.05)):
        rows = data[data["place"] == place]
        axes.errorbar(
            rows["year"] + shift, rows["share"], yerr=rows["moe"], color=color, linewidth=2, elinewidth=1.6, marker="o", markersize=8,
            markeredgecolor=colors["back"], markeredgewidth=1.5,
        )
        last = rows.iloc[-1]
        axes.text(2025.2, last["share"], f"{place}\n{last['share']:.0f}%", color=colors["ink"], va="center")
    axes.set_xlim(2018.7, 2025.15)
    axes.set_ylim(25, 85)
    axes.set_xticks(sorted(data["year"].unique()))
    axes.set_yticks(range(30, 81, 10), [f"{t}%" for t in range(30, 81, 10)])
    axes.grid(axis="y", color=colors["grid"], linewidth=0.8)
    axes.set_axisbelow(True)
    return figure


if __name__ == "__main__":
    data = load()
    for theme, colors in THEMES.items():
        for draw in (changes, sussex):
            figure = draw(colors, data)
            figure.savefig(f"charts/{draw.__name__}-{theme}.png", dpi=200, facecolor=colors["back"])
            plt.close(figure)
