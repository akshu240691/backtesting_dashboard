import yfinance as yf
import pandas as pd
from screeners.base import BaseScanner


def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()

    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    return rsi


class Scanner(BaseScanner):

    name = "RSI Oversold Scanner"
    description = "Find stocks trading below a selected RSI level"

    def sort_column(self):
        return "RSI"

    def render_parameters(self, st):
        col1, col2 = st.columns(2)

        with col1:
            rsi_level = st.slider(
                "RSI Threshold",
                min_value=10,
                max_value=50,
                value=30,
                step=1
            )

        with col2:
            rsi_period = st.slider(
                "RSI Period",
                min_value=7,
                max_value=30,
                value=14,
                step=1
            )

        return {
            "rsi_level": rsi_level,
            "rsi_period": rsi_period
        }

    def scan(self, tickers: dict, params: dict) -> pd.DataFrame:
        results = []
        rsi_level = params["rsi_level"]
        rsi_period = params["rsi_period"]

        for stock, ticker in tickers.items():
            df = yf.download(
                ticker,
                period=f"{rsi_period + 30}d",
                progress=False
            )

            if df.empty or len(df) < rsi_period:
                continue

            df["RSI"] = compute_rsi(df["Close"], rsi_period)

            latest_rsi = float(df["RSI"].iloc[-1])
            latest_close = float(df["Close"].iloc[-1])

            if latest_rsi <= rsi_level:
                results.append({
                    "Stock": stock,
                    "Ticker": ticker,
                    "Close": round(latest_close, 2),
                    "RSI": round(latest_rsi, 2)
                })

        return pd.DataFrame(results)
