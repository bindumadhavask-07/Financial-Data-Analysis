# Unit 43 – Financial Data Analysis

A function-based Python implementation of the Samsung Innovation Campus Unit 43 mini project.

## Instruments used

| Ticker | Description from the faculty material |
|---|---|
| SPY | Tracks the S&P 500 |
| IYW | US technology company market-cap index |
| VT | Invests in companies around the world |
| DBA | Agricultural products supply/demand and prices |
| TLT | US bonds |
| PDBC | Other raw materials/commodities |
| IAU | Gold |

## Project structure

```text
Financial_Data_Analysis/
├── main.py
├── functions.py
├── requirements.txt
├── README.md
├── data/
└── outputs/
```

## Run in VS Code

1. Open this folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create and activate a virtual environment (recommended):

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   **Windows**
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Install the required packages:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Run the project:

   ```bash
   python main.py
   ```

## Date settings

Open `main.py` and edit `START_DATE` if required. `END_DATE = None` downloads data up to the latest available market data. Yahoo Finance's `end` date is exclusive when a date is supplied.

The April 1–15, 2025 comparison is a separate fixed period highlighted in the faculty material. It is skipped automatically if that period is outside the downloaded date range.

## Outputs

- `data/`: downloaded ticker CSV files, combined closing prices, daily percentage changes, cumulative returns, correlation matrix and rolling volatility.
- `outputs/`: seven PNG charts covering closing prices, April 2025 comparison, trading volume, price/volume, correlation heatmap, SPY–TLT scatter and 75-period volatility.

## Notes

- The project uses `auto_adjust=False`, retaining the original `Close` and `Adj Close` fields as described in the slides.
- Daily percentage change is calculated from the previous day's closing price using `Series.shift()`. The first missing result is filled with zero, following the faculty slide.
- Cumulative return is calculated by compounding the daily percentage returns: `(1 + daily_return).cumprod() - 1`. The faculty slide describes this as accumulating/multiplying daily changes and mentions `.compsum()`; this implementation uses the equivalent pandas compounding calculation.
- Rolling volatility uses a 75-period window, as specified in Step 9.
- Monthly returns and a separate moving-average analysis are not included, matching the approved project scope.
- Yahoo Finance requires an internet connection. If requests are temporarily rate-limited, wait and run the project again.
