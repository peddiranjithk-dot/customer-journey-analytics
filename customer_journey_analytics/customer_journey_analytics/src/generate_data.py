"""Generate a synthetic customer-journey event log.

Each row is one event: (customer_id, timestamp, stage, channel, device).
Customers move through a typical e-commerce funnel and may drop off at
any stage.
"""
import argparse
import numpy as np
import pandas as pd

STAGES = ["Visit", "Product View", "Add to Cart", "Checkout", "Purchase"]

# Probability of progressing from one stage to the next
PROGRESS_PROB = {
    "Visit": 0.70,
    "Product View": 0.55,
    "Add to Cart": 0.60,
    "Checkout": 0.75,
}

CHANNELS = ["Organic Search", "Paid Ads", "Email", "Social", "Direct"]
CHANNEL_WEIGHTS = [0.30, 0.25, 0.15, 0.15, 0.15]
# Channels differ in how well they convert (multiplier on progress prob)
CHANNEL_BOOST = {
    "Organic Search": 1.00,
    "Paid Ads": 0.90,
    "Email": 1.15,
    "Social": 0.85,
    "Direct": 1.10,
}
DEVICES = ["Mobile", "Desktop", "Tablet"]
DEVICE_WEIGHTS = [0.55, 0.38, 0.07]


def generate(n_customers: int = 2000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2026-01-01")
    rows = []

    for cid in range(1, n_customers + 1):
        channel = rng.choice(CHANNELS, p=CHANNEL_WEIGHTS)
        device = rng.choice(DEVICES, p=DEVICE_WEIGHTS)
        t = start + pd.Timedelta(
            days=int(rng.integers(0, 90)),
            minutes=int(rng.integers(0, 24 * 60)),
        )
        for i, stage in enumerate(STAGES):
            rows.append((f"C{cid:05d}", t, stage, channel, device))
            if stage == STAGES[-1]:
                break
            p = min(PROGRESS_PROB[stage] * CHANNEL_BOOST[channel], 0.97)
            if rng.random() > p:
                break  # customer dropped off
            t = t + pd.Timedelta(minutes=int(rng.exponential(20)) + 1)

    return pd.DataFrame(
        rows, columns=["customer_id", "timestamp", "stage", "channel", "device"]
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--customers", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="data/journey_events.csv")
    args = ap.parse_args()
    df = generate(args.customers, args.seed)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df)} events for {args.customers} customers to {args.out}")
