"""Run the full Customer Journey Analytics pipeline.

Usage:
    python main.py                       # generate sample data, analyze, make charts
    python main.py --input my_events.csv # analyze your own event log
"""
import argparse
import os

import pandas as pd

from src.generate_data import generate
from src.analysis import (
    load_events, funnel, conversion_by, journey_paths, time_to_purchase,
)
from src.visualize import make_all

pd.set_option("display.width", 120)


def main():
    ap = argparse.ArgumentParser(description="Customer Journey Analytics")
    ap.add_argument("--input", help="CSV with customer_id,timestamp,stage,channel,device")
    ap.add_argument("--customers", type=int, default=2000, help="Customers to simulate")
    ap.add_argument("--outdir", default="output")
    args = ap.parse_args()

    os.makedirs("data", exist_ok=True)
    os.makedirs(args.outdir, exist_ok=True)

    if args.input:
        path = args.input
    else:
        path = "data/journey_events.csv"
        generate(args.customers).to_csv(path, index=False)
        print(f"Generated sample data -> {path}")

    df = load_events(path)
    print(f"\nLoaded {len(df)} events, {df['customer_id'].nunique()} customers\n")

    f = funnel(df)
    print("=== Funnel ===")
    print(f, "\n")
    f.to_csv(os.path.join(args.outdir, "funnel.csv"))

    for col in ("channel", "device"):
        c = conversion_by(df, col)
        print(f"=== Conversion by {col} ===")
        print(c, "\n")
        c.to_csv(os.path.join(args.outdir, f"conversion_by_{col}.csv"))

    p = journey_paths(df)
    print("=== Top journey paths ===")
    print(p.to_string(index=False), "\n")
    p.to_csv(os.path.join(args.outdir, "top_paths.csv"), index=False)

    t = time_to_purchase(df)
    print(f"=== Time to purchase (min): median={t.median():.1f}, mean={t.mean():.1f} ===\n")

    worst = f["drop_off_%"].iloc[1:].idxmax()
    print(f"Biggest drop-off: before '{worst}' ({f.loc[worst, 'drop_off_%']}% lost)")

    charts = make_all(df, args.outdir)
    print("\nCharts saved:")
    for c in charts:
        print("  ", c)


if __name__ == "__main__":
    main()
