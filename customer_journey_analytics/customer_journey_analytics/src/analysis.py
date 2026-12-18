"""Core analytics functions for customer journey data."""
import pandas as pd

from .generate_data import STAGES


def load_events(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["timestamp"])
    required = {"customer_id", "timestamp", "stage", "channel", "device"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    return df.sort_values(["customer_id", "timestamp"]).reset_index(drop=True)


def funnel(df: pd.DataFrame) -> pd.DataFrame:
    """Unique customers reaching each stage, with step and overall conversion."""
    counts = (
        df.groupby("stage")["customer_id"].nunique().reindex(STAGES).fillna(0).astype(int)
    )
    out = counts.to_frame("customers")
    out["step_conversion_%"] = (out["customers"] / out["customers"].shift(1) * 100).round(1)
    out["overall_conversion_%"] = (out["customers"] / out["customers"].iloc[0] * 100).round(1)
    out["drop_off_%"] = (100 - out["step_conversion_%"]).round(1)
    return out


def conversion_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Visit -> Purchase conversion rate for each value of `column`."""
    visitors = df[df["stage"] == STAGES[0]].groupby(column)["customer_id"].nunique()
    buyers = df[df["stage"] == STAGES[-1]].groupby(column)["customer_id"].nunique()
    out = pd.DataFrame({"visitors": visitors, "purchasers": buyers}).fillna(0).astype(int)
    out["conversion_%"] = (out["purchasers"] / out["visitors"] * 100).round(2)
    return out.sort_values("conversion_%", ascending=False)


def journey_paths(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Most common full journeys (sequence of stages per customer)."""
    paths = (
        df.sort_values(["customer_id", "timestamp"])
        .groupby("customer_id")["stage"]
        .apply(lambda s: " > ".join(s))
    )
    return paths.value_counts().head(top).rename_axis("path").reset_index(name="customers")


def time_to_purchase(df: pd.DataFrame) -> pd.Series:
    """Minutes between first Visit and Purchase for converting customers."""
    pivot = df.pivot_table(
        index="customer_id", columns="stage", values="timestamp", aggfunc="min"
    )
    done = pivot.dropna(subset=[STAGES[0], STAGES[-1]])
    return ((done[STAGES[-1]] - done[STAGES[0]]).dt.total_seconds() / 60).round(1)


def daily_activity(df: pd.DataFrame) -> pd.DataFrame:
    """Daily visitors and purchasers."""
    d = df.assign(date=df["timestamp"].dt.date)
    visitors = d[d["stage"] == STAGES[0]].groupby("date")["customer_id"].nunique()
    buyers = d[d["stage"] == STAGES[-1]].groupby("date")["customer_id"].nunique()
    out = pd.DataFrame({"visitors": visitors, "purchasers": buyers}).fillna(0).astype(int)
    out.index = pd.to_datetime(out.index)
    return out
