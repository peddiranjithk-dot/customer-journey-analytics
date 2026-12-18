# Customer Journey Analytics

A simple Python project that analyzes how customers move through an e-commerce
funnel (Visit → Product View → Add to Cart → Checkout → Purchase).

## What it does
- Generates a realistic synthetic event log (or reads your own CSV)
- Funnel analysis with step conversion and drop-off rates
- Conversion by marketing channel and device
- Most common customer journey paths
- Time-to-purchase analysis
- Saves charts (PNG) and result tables (CSV) to `output/`

## Project structure
```
customer_journey_analytics/
├── main.py              # run the whole pipeline
├── requirements.txt
├── src/
│   ├── generate_data.py # synthetic data generator
│   ├── analysis.py      # funnel, paths, conversion, timing
│   └── visualize.py     # matplotlib charts
├── tests/test_analysis.py
├── data/                # generated CSV goes here
└── output/              # charts and result tables
```

## Setup & run
```bash
pip install -r requirements.txt
python main.py                      # simulate 2000 customers
python main.py --customers 5000     # more data
python main.py --input my.csv       # your own data
pytest -q                           # run tests
```

## Input CSV format
| column      | example              |
|-------------|----------------------|
| customer_id | C00001               |
| timestamp   | 2026-01-05 10:32:00  |
| stage       | Add to Cart          |
| channel     | Email                |
| device      | Mobile               |

Stage names must match: Visit, Product View, Add to Cart, Checkout, Purchase
(edit `STAGES` in `src/generate_data.py` to change them).

## Ideas to extend
- Add a Streamlit dashboard
- Cohort / retention analysis
- Markov-chain attribution across channels
