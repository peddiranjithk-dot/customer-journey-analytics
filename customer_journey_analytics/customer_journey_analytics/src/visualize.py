"""Matplotlib charts for the journey analysis."""
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .analysis import funnel, conversion_by, time_to_purchase, daily_activity

COLOR = "#2563eb"
ACCENT = "#f59e0b"


def _save(fig, outdir, name):
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, name)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def plot_funnel(df, outdir):
    f = funnel(df)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(f.index[::-1], f["customers"][::-1], color=COLOR)
    for bar, pct in zip(bars, f["overall_conversion_%"][::-1]):
        ax.text(bar.get_width() + 10, bar.get_y() + bar.get_height() / 2,
                f"{int(bar.get_width())} ({pct}%)", va="center")
    ax.set_title("Customer Journey Funnel")
    ax.set_xlabel("Unique customers")
    ax.set_xlim(0, f["customers"].max() * 1.2)
    return _save(fig, outdir, "funnel.png")


def plot_conversion_by(df, column, outdir):
    c = conversion_by(df, column)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(c.index, c["conversion_%"], color=COLOR)
    for i, v in enumerate(c["conversion_%"]):
        ax.text(i, v + 0.1, f"{v}%", ha="center")
    ax.set_title(f"Visit-to-Purchase Conversion by {column.title()}")
    ax.set_ylabel("Conversion %")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    return _save(fig, outdir, f"conversion_by_{column}.png")


def plot_time_to_purchase(df, outdir):
    t = time_to_purchase(df)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(t, bins=30, color=ACCENT, edgecolor="white")
    ax.axvline(t.median(), color="black", linestyle="--", label=f"Median {t.median():.0f} min")
    ax.set_title("Time from Visit to Purchase")
    ax.set_xlabel("Minutes")
    ax.set_ylabel("Customers")
    ax.legend()
    return _save(fig, outdir, "time_to_purchase.png")


def plot_daily(df, outdir):
    d = daily_activity(df).resample("W").sum()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(d.index, d["visitors"], label="Visitors", color=COLOR, marker="o")
    ax.plot(d.index, d["purchasers"], label="Purchasers", color=ACCENT, marker="o")
    ax.set_title("Weekly Visitors vs Purchasers")
    ax.legend()
    return _save(fig, outdir, "weekly_activity.png")


def make_all(df, outdir):
    return [
        plot_funnel(df, outdir),
        plot_conversion_by(df, "channel", outdir),
        plot_conversion_by(df, "device", outdir),
        plot_time_to_purchase(df, outdir),
        plot_daily(df, outdir),
    ]
