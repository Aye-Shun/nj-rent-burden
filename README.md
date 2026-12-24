# New Jersey rent burden

Did renting get harder in New Jersey after 2019, and in which counties? The survey answers the first question. It mostly can't answer the second.

The share of renters paying 30% or more of their income in rent went from 49.0% to 52.9% between 2019 and 2025, a rise of 4.0 points with a margin of error of 1.7. The country as a whole went from 48.4% to 51.8%.

By county, Sussex jumped 24 points and Salem fell 13. Those look like the story, and they aren't.

<picture><source media="(prefers-color-scheme: dark)" srcset="charts/changes-dark.png"><img src="charts/changes-light.png" alt="The change in rent burden for New Jersey and each of its 21 counties, with margins of error. The state's margin stays above zero. Only Sussex, Passaic and Bergen are clear of zero, and the rest cross it. The numbers are in the table below." width="720"></picture>

## Why not to name a county

**The margins are wide.** The American Community Survey reaches few renters in a small county. The typical margin on a county's change is 7.9 points, about twice the change the whole state saw.

**Testing 21 counties finds something by luck.** Three counties pass the usual 90% test: Sussex, Passaic and Bergen. If nothing had changed anywhere, about two would pass anyway. After Holm's correction for running 21 tests, none do.

**The list doesn't last.** Stop at 2024 and the counties that pass are Atlantic, Gloucester, Passaic and Somerset. Only Passaic is on both lists.

**The counties don't look different from each other.** Suppose every county had changed by the same amount. The survey's noise alone would then spread them out at least this much 64% of the time.

None of this shows that a county didn't change. 16 of the 21 went up, which fits a rise across the state. It means these numbers can't rank them.

<picture><source media="(prefers-color-scheme: dark)" srcset="charts/sussex-dark.png"><img src="charts/sussex-light.png" alt="Rent burden by year. New Jersey rises slowly from 49% to 53%. Sussex County goes 42, 52, 50, 56, 53 and 66%, with margins of 8 to 12 points each year." width="720"></picture>

Sussex has about 7,700 renting households with a rent-to-income figure. More than half of its jump came in 2025 alone, after four surveys within five points of the state.

## Every county

| County | 2019 | 2025 | Change | p | p, all 21 counted |
|---|--:|--:|--:|--:|--:|
| Sussex | 42.4% | 66.4% | +24.0 ± 15.1 | 0.009 | 0.19 |
| Cumberland | 56.9% | 71.6% | +14.7 ± 15.7 | 0.123 | 1.00 |
| Warren | 46.4% | 57.1% | +10.7 ± 13.2 | 0.184 | 1.00 |
| Passaic | 49.6% | 57.5% | +8.0 ± 6.3 | 0.037 | 0.74 |
| Bergen | 46.7% | 53.2% | +6.5 ± 5.6 | 0.057 | 1.00 |
| Union | 51.4% | 57.6% | +6.2 ± 6.5 | 0.114 | 1.00 |
| Somerset | 44.0% | 50.0% | +6.0 ± 8.8 | 0.267 | 1.00 |
| Burlington | 48.2% | 53.7% | +5.5 ± 7.7 | 0.241 | 1.00 |
| Middlesex | 45.8% | 50.9% | +5.1 ± 5.8 | 0.149 | 1.00 |
| Atlantic | 54.0% | 58.6% | +4.6 ± 9.5 | 0.423 | 1.00 |
| Essex | 50.9% | 55.2% | +4.4 ± 4.8 | 0.138 | 1.00 |
| Gloucester | 47.5% | 51.2% | +3.8 ± 9.4 | 0.508 | 1.00 |
| Monmouth | 52.2% | 55.2% | +3.1 ± 7.1 | 0.478 | 1.00 |
| Hudson | 44.0% | 46.5% | +2.5 ± 3.9 | 0.293 | 1.00 |
| Morris | 44.3% | 46.1% | +1.7 ± 7.9 | 0.717 | 1.00 |
| Camden | 53.4% | 54.2% | +0.8 ± 6.6 | 0.836 | 1.00 |
| Mercer | 49.5% | 49.2% | -0.3 ± 7.9 | 0.955 | 1.00 |
| Ocean | 61.1% | 60.6% | -0.6 ± 8.3 | 0.913 | 1.00 |
| Hunterdon | 45.0% | 39.8% | -5.1 ± 15.3 | 0.580 | 1.00 |
| Cape May | 58.3% | 46.3% | -12.0 ± 21.4 | 0.355 | 1.00 |
| Salem | 66.7% | 53.5% | -13.2 ± 16.7 | 0.194 | 1.00 |

Changes are in points, with 90% margins of error. The first p is for that county alone. The last column allows for having tested all 21.

## Data and method

The data is table B25070 from the Census Bureau's 1-year American Community Survey, for 2019 and 2021 to 2025. The Bureau didn't publish standard 1-year estimates for 2020. Renters whose rent can't be compared with an income are left out, about 5% of New Jersey's in 2025.

Margins of error use the formulas in the Bureau's [handbook for data users](https://www.census.gov/programs-surveys/acs/library/handbooks/general.html), and the tests check them against its worked examples. They are approximations: adding four groups together ignores how the groups move with each other. Better margins need the survey's microdata.

The repo also has median rents (table B25064). New Jersey's went from $1,376 to $1,885, up 37% before inflation.

A better way to compare counties is the 5-year survey, which has narrower margins. The catch is that each estimate blends five years, so a recent change shows up late.

## Run it

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python analysis.py       # the numbers above
python charts.py         # the charts
python -m pytest
```

It needs Python 3.12 or newer. New Jersey's rows are in [`data/rent.csv`](data/rent.csv). `python fetch.py` downloads the 12 Census files again (about 7 MB) and rebuilds it.

A test fails if this page's table stops matching the data.

[MIT](LICENSE). Census data is in the public domain.
