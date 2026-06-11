# MLB Research Dashboard

Mobile-first Streamlit dashboard for MLB hit-prop model research.

## What it includes
- Live Edge Board
- Backtest simulator
- CLV tracking
- Bankroll/risk analytics
- Model diagnostics
- Sample CSV data

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run on iPhone
The easiest way is to deploy to Streamlit Community Cloud, then open the link in Safari.

## Data files
Replace the sample files in `/data` with your real exports:
- `live_edges.csv`
- `backtest_results.csv`
- `clv_history.csv`
- `model_weights.csv`
