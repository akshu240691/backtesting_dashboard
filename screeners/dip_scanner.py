import yfinance as yf
import pandas as pd
from screeners.base import BaseScanner

class Scanner(BaseScanner):

    name = "Multi-Day Dip Scanner"
    description = "Find stocks that fell more than X% over the last N days"

    def render_parameters(self, st):
        col1, col2 = st.columns(2)

        with col1:
            lookback = st.slider(
                "Lookback Period (days)",
                min_value=1,
                max_value=60,
                value=1,
                step=1
            )

        with col2:
            dip = st.slider(
                "Minimum Fall (%)",
                min_value=-30.0,
                max_value=-0.5,
                value=-2.0,
                step=0.5
            )

        return {
            "lookback": lookback,
            "dip": dip
        }

    def sort_column(self):
        return "Change %"

    def scan(self, tickers: dict, params: dict) -> pd.DataFrame:
        lookback = params["lookback"]
        min_dip = params["dip"]
        results = []

        for stock, ticker in tickers.items():
            # Fetch enough data to cover weekends & holidays
            df = yf.download(
                ticker,
                period=f"{lookback + 10}d",
                progress=False
            )

            if len(df) < lookback + 1:
                continue

            start_price = float(df["Close"].iloc[-(lookback + 1)])
            end_price = float(df["Close"].iloc[-1])

            change_pct = (end_price - start_price) / start_price * 100

            if change_pct <= min_dip:
                results.append({
                    "Stock": stock,
                    "Ticker": ticker,
                    "Close": round(end_price, 2),
                    "Change %": round(change_pct, 2),
                    "Lookback (days)": lookback
                })

        return pd.DataFrame(results)
