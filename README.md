# Metal Intelligence Dashboard

Real-time LME and futures metal prices using **Stooq API**.

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Features

- **Auto-refresh every 60 seconds**
- Live prices from Stooq
- Historical trends
- Margin calculator
- Add/remove tickers from UI

## Ticker Management

### CLI
```bash
python ticker_manager.py list
python ticker_manager.py add
python ticker_manager.py batch
python ticker_manager.py remove
```

### Dashboard Sidebar
- Add/Remove tickers from UI

### Edit config.yaml
```yaml
metals:
  tickers:
    Gold: "GC.F"
    Copper: "HG.F"
    Lead PIG - LME: "R0.F"
```

## Scripts

| Script | Purpose |
|--------|---------|
| `fetcher.py` | Fetch live prices from Stooq |
| `backfill_history.py` | Load historical data |
| `ticker_manager.py` | Manage tickers |
| `app.py` | Dashboard (auto-refreshes) |

## Current Tickers (LME)

- **Lead**: R0.F, R0J30.F, R0Z26.F, R9.C
- **Aluminium**: Q8.F, P3.C, P4.C, P1.C
- **Copper**: O9N34.F
- **Steel**: G-H27.F, V5J26.F, H-K27.F, V5X26.F, G-K27.F
