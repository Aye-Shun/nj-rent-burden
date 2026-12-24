"""Did renting get harder in New Jersey, and in which counties?

    python analysis.py

The formulas are the Census Bureau's own, from chapters 7 and 8 of "Understanding and Using American
Community Survey Data" (2018). Margins of error are at the 90 percent level, like the published ones.
"""

from statistics import NormalDist

import numpy as np
import pandas as pd

Z90 = 1.645
FIRST, LAST = 2019, 2025
STATEWIDE = ("United States", "New Jersey")

# Table B25070: renting households by the share of income that goes to rent.
TOTAL, NOT_COMPUTED = 1, 11
BURDENED = (7, 8, 9, 10)  # 30-34.9, 35-39.9, 40-49.9, and 50 percent or more


def sum_moe(moes):
    """Margin of error of a sum. An approximation, because it treats the parts as unrelated."""
    return np.sqrt(sum(np.square(moe) for moe in moes))


def share_moe(part, part_moe, whole, whole_moe):
    """Margin of error of part / whole, where the part is included in the whole."""
    share = part / whole
    inside = part_moe**2 - share**2 * whole_moe**2
    # The handbook's rule: when that comes out negative, add instead.
    inside = np.where(inside < 0, part_moe**2 + share**2 * whole_moe**2, inside)
    return np.sqrt(inside) / whole


def z_score(first, first_moe, second, second_moe):
    return (second - first) / (sum_moe([first_moe, second_moe]) / Z90)


def p_value(z):
    """How often chance alone gives a difference at least this big, in either direction."""
    return 2 * (1 - NormalDist().cdf(abs(z)))


def holm(p_values):
    """Holm's correction: p-values that allow for having tested all of these at once."""
    order = np.argsort(p_values)
    stepped = np.asarray(p_values)[order] * np.arange(len(p_values), 0, -1)
    adjusted = np.empty(len(p_values))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(stepped))
    return adjusted


def load(path="data/rent.csv"):
    """One row per place and year: the percent of renters paying 30% or more of their income, and the median rent."""
    raw = pd.read_csv(path)

    def column(kind, cell, table="B25070"):
        return raw[f"{table}_{kind}{cell:03}"].astype(float)

    burdened = sum(column("E", cell) for cell in BURDENED)
    burdened_moe = sum_moe([column("M", cell) for cell in BURDENED])
    # Households without a rent-to-income figure can't be on either side of the line.
    counted = column("E", TOTAL) - column("E", NOT_COMPUTED)
    counted_moe = sum_moe([column("M", TOTAL), column("M", NOT_COMPUTED)])
    return pd.DataFrame(
        {
            "place": raw["place"],
            "year": raw["year"],
            "renters": counted,
            "share": 100 * burdened / counted,
            "moe": 100 * share_moe(burdened, burdened_moe, counted, counted_moe),
            "rent": column("E", 1, "B25064"),
            "rent_moe": column("M", 1, "B25064"),
        }
    )


def compare(data, first=FIRST, last=LAST):
    """The change between two years for each place, with counties corrected for testing 21 of them."""
    before = data[data["year"] == first].set_index("place")
    after = data[data["year"] == last].set_index("place")
    result = pd.DataFrame({"before": before["share"], "after": after["share"], "renters": after["renters"]})
    result["change"] = after["share"] - before["share"]
    result["moe"] = sum_moe([before["moe"], after["moe"]])
    result["p"] = z_score(before["share"], before["moe"], after["share"], after["moe"]).map(p_value)
    counties = ~result.index.isin(STATEWIDE)
    result.loc[counties, "p_holm"] = holm(result.loc[counties, "p"])
    return result


def same_change_everywhere(counties, rounds=100_000, seed=1):
    """Suppose every county changed by the same amount. How often would the survey's noise alone
    make them look at least as different from each other as they do here?"""
    error = (counties["moe"] / Z90).to_numpy()
    weight = 1 / error**2

    def spread(changes):
        common = (changes * weight).sum(axis=-1, keepdims=True) / weight.sum()
        return (((changes - common) / error) ** 2).sum(axis=-1)

    noise = np.random.default_rng(seed).normal(0, error, size=(rounds, len(error)))
    return float((spread(noise) >= spread(counties["change"].to_numpy())).mean())


def county_table(result):
    """The README's table."""
    counties = result.drop(list(STATEWIDE)).sort_values("change", ascending=False)
    lines = ["| County | 2019 | 2025 | Change | p | p, all 21 counted |", "|---|--:|--:|--:|--:|--:|"]
    for name, row in counties.iterrows():
        lines.append(
            f"| {name} | {row.before:.1f}% | {row.after:.1f}% | {row.change:+.1f} ± {row.moe:.1f} "
            f"| {row.p:.3f} | {row.p_holm:.2f} |"
        )
    return "\n".join(lines)


def main():
    data = load()
    result = compare(data)
    for place in STATEWIDE:
        row = result.loc[place]
        print(f"{place}: {row.before:.1f}% to {row.after:.1f}%, {row.change:+.1f} ± {row.moe:.1f} points, p = {row.p:.5f}")
    rent = data[data["place"] == "New Jersey"].set_index("year")["rent"]
    print(f"New Jersey median rent: ${rent[FIRST]:,.0f} to ${rent[LAST]:,.0f}, {rent[LAST] / rent[FIRST] - 1:+.0%} before inflation\n")

    counties = result.drop(list(STATEWIDE))
    print(county_table(result))
    print(f"\nCounties with p < 0.10: {(counties['p'] < 0.1).sum()} of {len(counties)}, and chance alone gives about {0.1 * len(counties):.0f}")
    print(f"After Holm's correction: {(counties['p_holm'] < 0.1).sum()}")
    print(f"Counties that went up: {(counties['change'] > 0).sum()}")
    print(f"Median margin of error on a county's change: {counties['moe'].median():.1f} points")
    print(f"If every county had changed equally, noise would spread them out this much {same_change_everywhere(counties):.0%} of the time")


if __name__ == "__main__":
    main()
