import pandas as pd
from strategies.base import BaseStrategy

class Strategy(BaseStrategy):

    def __init__(self, dip_pct):
        self.dip_pct = dip_pct

    @staticmethod
    def render_parameters(st):
        dip = st.slider(
            "Dip Percentage (%)",
            min_value=-5.0,
            max_value=-0.1,
            value=-0.5,
            step=0.1
        )
        return Strategy(dip)

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        df["Change %"] = df["Close"].pct_change() * 100
        df["Buy"] = df["Change %"] <= self.dip_pct
        return df

    @staticmethod
    def supports_nifty50_dropdown():
        return True

    def get_charts(self):
        return [
            "price_with_buys",
            "equity_curve"
        ]
