

from pathlib import Path
import pandas as pd

from functions import (
    TICKERS,
    get_stock_data,
    prepare_stock_data,
    plot_stock_prices,
    plot_market_comparison,
    plot_trading_volume,
    plot_price_volume,
    calculate_daily_returns,
    calculate_cumulative_returns,
    plot_correlation,
    calculate_volatility,
    plot_volatility,
)

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"


START_DATE = "2020-01-01"
END_DATE = None  

def main():
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    print("UNIT 43 - FINANCIAL DATA ANALYSIS")
    print("Downloading data from Yahoo Finance...")

    downloaded = {}
    for ticker in TICKERS:
        print(f"Downloading {ticker}...")
        downloaded[ticker] = get_stock_data(ticker, START_DATE, END_DATE)
        if downloaded[ticker].empty:
            raise RuntimeError(
                f"No data was downloaded for {ticker}. "
                "Check your internet connection, ticker symbol, or Yahoo Finance rate limit."
            )


    ticker_frames, closing_prices = prepare_stock_data(downloaded)


    for ticker, frame in ticker_frames.items():
        frame.to_csv(DATA_DIR / f"{ticker}.csv", index=False)
    closing_prices.to_csv(DATA_DIR / "combined_closing_prices.csv")


    plot_stock_prices(closing_prices, OUTPUT_DIR)


    plot_market_comparison(
        closing_prices,
        OUTPUT_DIR,
        start="2025-04-01",
        end="2025-04-15",
    )


    pdbc_data = ticker_frames["PDBC"]
    plot_trading_volume(pdbc_data, "PDBC", OUTPUT_DIR)
    plot_price_volume(pdbc_data, "PDBC", OUTPUT_DIR)


    daily_returns = calculate_daily_returns(closing_prices)
    cumulative_returns = calculate_cumulative_returns(daily_returns)
    daily_returns.to_csv(DATA_DIR / "daily_percentage_changes.csv")
    cumulative_returns.to_csv(DATA_DIR / "cumulative_returns.csv")

    #  correlation analysis.
    correlation = daily_returns.corr()
    correlation.to_csv(DATA_DIR / "correlation_matrix.csv")
    plot_correlation(daily_returns, OUTPUT_DIR)


    volatility = calculate_volatility(daily_returns, periods=75)
    volatility.to_csv(DATA_DIR / "rolling_volatility_75.csv")
    plot_volatility(volatility, OUTPUT_DIR)

    print("\nAnalysis completed.")
    print(f"CSV data saved in: {DATA_DIR}")
    print(f"Charts saved in: {OUTPUT_DIR}")
    print("\nCorrelation matrix:")
    print(correlation.round(3))


if __name__ == "__main__":
    main()
