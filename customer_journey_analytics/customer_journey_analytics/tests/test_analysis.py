import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.generate_data import generate, STAGES
from src.analysis import funnel, conversion_by, journey_paths, time_to_purchase


def test_funnel_is_monotonic():
    f = funnel(generate(500, seed=1))
    assert list(f.index) == STAGES
    assert f["customers"].is_monotonic_decreasing
    assert f["overall_conversion_%"].iloc[0] == 100.0


def test_conversion_by_channel():
    c = conversion_by(generate(800, seed=2), "channel")
    assert (c["purchasers"] <= c["visitors"]).all()
    assert c["conversion_%"].between(0, 100).all()


def test_paths_and_time():
    df = generate(500, seed=3)
    assert journey_paths(df)["customers"].sum() <= 500
    assert (time_to_purchase(df) > 0).all()


def test_reproducible():
    assert generate(100, seed=7).equals(generate(100, seed=7))
