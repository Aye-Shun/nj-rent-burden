import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import analysis
from analysis import Z90, compare, county_table, holm, load, p_value, same_change_everywhere, share_moe, sum_moe, z_score


# The next three are the worked examples in the Census Bureau's handbook, with its published answers.
def test_handbook_sum():
    """Never-married women in three Virginia counties, table 8.1."""
    assert round(sum_moe([3860, 2642, 1957])) == 5070
    # The $35,000 to $49,999 group in table 8.2.
    assert round(sum_moe([1007, 647, 996])) == 1557


def test_handbook_share():
    """The share of women in those counties who never married: 32.2% ± 0.8."""
    whole, whole_moe = 466_037 + 97_360 + 67_101, sum_moe([391, 572, 459])
    assert round(whole_moe) == 831
    assert round(100 * float(share_moe(203_119, 5070, whole, whole_moe)), 1) == 0.8


def test_handbook_significance():
    """People 65 and over living alone: Florida and Arizona differ, Indiana and Arizona don't."""
    florida, arizona, indiana = (12.6, 0.2), (10.5, 0.3), (10.8, 0.2)
    assert z_score(*arizona, *florida) == pytest.approx(9.581, abs=0.001)
    assert z_score(*arizona, *indiana) == pytest.approx(1.369, abs=0.001)


def test_negative_square_root_adds_instead():
    # Nearly everyone is in the part, and its margin is smaller than the whole's.
    assert float(share_moe(95, 1, 100, 10)) == pytest.approx(math.sqrt(1 + 0.95**2 * 100) / 100)


def test_p_value():
    assert p_value(Z90) == pytest.approx(0.10, abs=0.0005)
    assert p_value(-1.96) == pytest.approx(0.05, abs=0.0005)
    assert p_value(0) == 1


def test_holm():
    # By hand: 0.01*4, then 0.02*3, then 0.03*2, which may not be below the one before it, then 0.9.
    assert holm([0.03, 0.01, 0.9, 0.02]).tolist() == pytest.approx([0.06, 0.04, 0.9, 0.06])
    assert holm([0.5, 0.6]).tolist() == [1, 1]


def test_one_county_by_hand():
    """Atlantic County in 2019, from the numbers in the Census file."""
    row = load().query("place == 'Atlantic' and year == 2019").iloc[0]
    assert row["renters"] == 34316 - 2614
    assert row["share"] == pytest.approx(100 * (2181 + 2862 + 3290 + 8793) / (34316 - 2614))
    assert row["rent"] == 1116


def test_data_adds_up():
    raw = pd.read_csv("data/rent.csv")
    assert raw.groupby("year").size().tolist() == [23] * 6
    groups = sum(raw[f"B25070_E{cell:03}"] for cell in range(2, 12))
    assert (groups == raw["B25070_E001"]).all()
    # The 21 counties make up the state.
    counties = raw[raw["GEO_ID"].str.startswith("0500000US34")].groupby("year")["B25070_E001"].sum()
    state = raw[raw["place"] == "New Jersey"].set_index("year")["B25070_E001"]
    assert counties.tolist() == state.tolist()


def test_simulation():
    """Equal changes should look ordinary, and one huge difference should not."""
    equal = pd.DataFrame({"change": [4.0, 4.1, 3.9, 4.0], "moe": [5.0, 5.0, 5.0, 5.0]})
    assert same_change_everywhere(equal, rounds=5000) > 0.95
    one_apart = equal.assign(change=[4, 4, 4, 40])
    assert same_change_everywhere(one_apart, rounds=5000) < 0.01


def test_correction_keeps_false_alarms_rare():
    """With nothing changing anywhere, some county looks changed in most surveys, but rarely after the correction."""
    noise = np.random.default_rng(2).normal(size=(2000, 21))
    p = np.vectorize(p_value)(noise)
    assert (p.min(axis=1) < 0.1).mean() == pytest.approx(1 - 0.9**21, abs=0.03)
    assert np.mean([holm(row).min() < 0.1 for row in p]) == pytest.approx(0.10, abs=0.03)


def test_readme_matches_the_data():
    readme = Path("README.md").read_text()
    result = compare(load())
    assert county_table(result) in readme
    counties = result.drop(list(analysis.STATEWIDE))
    state = result.loc["New Jersey"]
    assert f"from {state.before:.1f}% to {state.after:.1f}%" in readme
    assert f"{same_change_everywhere(counties):.0%} of the time" in readme
    flagged = {
        last: sorted(name for name, p in compare(load(), 2019, last)["p"].items() if p < 0.1 and name not in analysis.STATEWIDE)
        for last in (2024, 2025)
    }
    assert flagged == {2024: ["Atlantic", "Gloucester", "Passaic", "Somerset"], 2025: ["Bergen", "Passaic", "Sussex"]}
