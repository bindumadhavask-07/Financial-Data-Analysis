
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

TICKERS = ["SPY", "IYW", "VT", "DBA", "TLT", "PDBC", "IAU"]


def get_stock_data(ticker, start_date, end_date=None):

    data = yf.download(
        ticker,
        start=start_date,
        end=end_date,
        auto_adjust=False,
        progress=False,
        group_by="column",
    )

    if data.empty:
        return pd.DataFrame()

    # Recent yfinance versions can return MultiIndex columns even for one ticker
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.loc[:, ~data.columns.duplicated()].copy()
    data = data.reset_index()
    data["Ticker"] = ticker
    return data


def prepare_stock_data(downloaded_data):

    ticker_frames = {}
    closing_series = []

    for ticker, raw_data in downloaded_data.items():
        frame = raw_data.copy()

        if "Date" not in frame.columns:

            frame = frame.rename(columns={frame.columns[0]: "Date"})

        frame["Date"] = pd.to_datetime(frame["Date"])
        frame = frame.drop_duplicates(subset=["Date"]).sort_values("Date")
        ticker_frames[ticker] = frame

        if "Close" not in frame.columns:
            raise KeyError(f"'Close' column is missing for {ticker}.")

        series = frame.set_index("Date")["Close"].rename(ticker)
        closing_series.append(series)


    closing_prices = pd.concat(closing_series, axis=1).sort_index()
    closing_prices.index.name = "Date"
    return ticker_frames, closing_prices


def plot_stock_prices(closing_prices, output_dir):

    output_dir = Path(output_dir)
    fig, ax = plt.subplots(figsize=(14, 7))
    closing_prices.plot(ax=ax, linewidth=1.2)
    ax.set_title("Closing Prices of Seven Financial Instruments")
    ax.set_xlabel("Date")
    ax.set_ylabel("Closing Price (USD)")
    ax.grid(True, alpha=0.3)
    ax.legend(title="Ticker")
    fig.tight_layout()
    fig.savefig(output_dir / "01_closing_prices_all_tickers.png", dpi=150)
    plt.close(fig)


def plot_market_comparison(closing_prices, output_dir,
                           start="2025-04-01", end="2025-04-15"):

    output_dir = Path(output_dir)
    selected = closing_prices.loc[start:end, ["SPY", "IAU", "TLT"]].dropna(how="all")

    if selected.empty:
        print(
            "Skipping early-April-2025 comparison: the selected dates are not "
            "present in the downloaded data range."
        )
        return

    fig, ax = plt.subplots(figsize=(12, 6))
    selected.plot(ax=ax, linewidth=1.6)
    ax.set_title(f"SPY, IAU and TLT Closing Prices ({start} to {end})")
    ax.set_xlabel("Date")
    ax.set_ylabel("Closing Price (USD)")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / "02_april_2025_asset_comparison.png", dpi=150)
    plt.close(fig)


def plot_trading_volume(data, ticker, output_dir):
    output_dir = Path(output_dir)
    if "Volume" not in data.columns:
        raise KeyError(f"'Volume' column is missing for {ticker}.")

    volume = data.set_index("Date")["Volume"]
    fig, ax = plt.subplots(figsize=(14, 6))
    volume.plot(kind="bar", ax=ax, width=0.85)
    ax.set_title(f"{ticker} Trading Volume")
    ax.set_xlabel("Date")
    ax.set_ylabel("Trading Volume")
    # Reduce crowded date labels while retaining the time-series view.
    tick_positions = range(0, len(volume), max(1, len(volume) // 12))
    ax.set_xticks(list(tick_positions))
    ax.set_xticklabels(
        [volume.index[i].strftime("%Y-%m") for i in tick_positions],
        rotation=45,
        ha="right",
    )
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / f"03_{ticker.lower()}_trading_volume.png", dpi=150)
    plt.close(fig)


def plot_price_volume(data, ticker, output_dir):

    output_dir = Path(output_dir)
    frame = data.set_index("Date")

    fig = plt.figure(figsize=(14, 8))
    ax_price = plt.subplot2grid((2, 1), (0, 0))
    ax_volume = plt.subplot2grid((2, 1), (1, 0), sharex=ax_price)

    ax_price.plot(frame.index, frame["Close"], linewidth=1.2)
    ax_price.set_title(f"{ticker}: Closing Price and Trading Volume")
    ax_price.set_ylabel("Closing Price (USD)")
    ax_price.grid(True, alpha=0.3)

    ax_volume.bar(frame.index, frame["Volume"], width=1.0)
    ax_volume.set_xlabel("Date")
    ax_volume.set_ylabel("Volume")
    ax_volume.grid(axis="y", alpha=0.3)

    fig.tight_layout()
    fig.savefig(output_dir / f"04_{ticker.lower()}_price_and_volume.png", dpi=150)
    plt.close(fig)


def calculate_daily_returns(closing_prices):
    previous_close = closing_prices.shift(1)
    daily_percentage_change = (
        (closing_prices - previous_close) / previous_close
    ) * 100
    return daily_percentage_change.fillna(0)


def calculate_cumulative_returns(daily_percentage_changes):
    daily_decimal_returns = daily_percentage_changes / 100
    cumulative = (1 + daily_decimal_returns).cumprod() - 1
    return cumulative * 100


def plot_correlation(daily_returns, output_dir):

    output_dir = Path(output_dir)
    correlation = daily_returns.corr()

    fig, ax = plt.subplots(figsize=(9, 7))
    image = ax.imshow(correlation, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(correlation.columns)))
    ax.set_yticks(range(len(correlation.columns)))
    ax.set_xticklabels(correlation.columns, rotation=45, ha="right")
    ax.set_yticklabels(correlation.columns)
    ax.set_title("Correlation Heatmap of Daily Percentage Changes")
    fig.colorbar(image, ax=ax, label="Correlation Coefficient")

    for row in range(len(correlation)):
        for col in range(len(correlation.columns)):
            ax.text(col, row, f"{correlation.iloc[row, col]:.2f}",
                    ha="center", va="center", fontsize=8)

    fig.tight_layout()
    fig.savefig(output_dir / "05_correlation_heatmap.png", dpi=150)
    plt.close(fig)

    # Faculty material also asks for a scatter plot to visualize a relationship.
    if {"SPY", "TLT"}.issubset(daily_returns.columns):
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(daily_returns["SPY"], daily_returns["TLT"], alpha=0.35)
        ax.set_title("SPY vs TLT Daily Percentage Changes")
        ax.set_xlabel("SPY Daily Percentage Change (%)")
        ax.set_ylabel("TLT Daily Percentage Change (%)")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(output_dir / "06_spy_tlt_scatter.png", dpi=150)
        plt.close(fig)

    return correlation


def calculate_volatility(daily_returns, periods=75):

    return daily_returns.rolling(window=periods).std()


def plot_volatility(volatility, output_dir):

    output_dir = Path(output_dir)
    selected_tickers = [ticker for ticker in ["SPY", "TLT", "DBA"]
                        if ticker in volatility.columns]

    fig, ax = plt.subplots(figsize=(13, 6))
    volatility[selected_tickers].plot(ax=ax, linewidth=1.3)
    ax.set_title("75-Period Rolling Volatility: SPY, TLT and DBA")
    ax.set_xlabel("Date")
    ax.set_ylabel("Rolling Standard Deviation of Daily Change (%)")
    ax.legend(title="Ticker")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / "07_rolling_volatility_75.png", dpi=150)
    plt.close(fig)
