import pandas as pd
from strategies.base import BaseStrategy

class Strategy(BaseStrategy):

    def __init__(self):
        self.monthly_cap = 50000
        self.monthly_invested = {}  # "YYYY-MM" → invested amount
        # Fixed dip rules
        self.rules = [
            (1.0, 10000),
            (0.9, 9000),
            (0.8, 8000),
            (0.7, 7000),
            (0.6, 6000),
            (0.5, 5000),
            (0.4, 4000),
            (0.3, 3000),
            (0.2, 2000),
        ]


    @staticmethod
    def render_parameters(st):
        st.subheader("📏 Dip-based Investment Rules")

        rules_df = pd.DataFrame(
            [(f">= {pct}%", amt) for pct, amt in [
                (0.2, 2000), (0.3, 3000), (0.4, 4000),
                (0.5, 5000), (0.6, 6000), (0.7, 7000),
                (0.8, 8000), (0.9, 9000), (1.0, 10000),
            ]],
            columns=["Dip %", "Investment (₹)"]
        )

        st.dataframe(rules_df, use_container_width=True)
        st.info("📌 Monthly investment capped at ₹50,000")

        return Strategy()

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        df["Change %"] = df["Close"].pct_change() * 100
        df["Buy"] = df["Change %"] <= -0.2
        return df

    @staticmethod
    def supports_nifty50_dropdown():
        return True


    def get_investment_amount(self, row, default_amount):
        val = row["Change %"]
        if hasattr(val, "__iter__"):
            val = val.iloc[0]

        fall = abs(float(val))

        rules = [
            (1.0, 10000),
            (0.9, 9000),
            (0.8, 8000),
            (0.7, 7000),
            (0.6, 6000),
            (0.5, 5000),
            (0.4, 4000),
            (0.3, 3000),
            (0.2, 2000),
        ]

        base_amt = 0
        rule_label = "No Trade"

        for pct, amt in rules:
            if fall >= pct:
                base_amt = amt
                rule_label = f">= {pct}%"
                break

        # --- MONTHLY CAP ENFORCEMENT ---
        date_val = row.name
        date_val = pd.to_datetime(date_val)
        month = date_val.strftime("%Y-%m")

        already = self.monthly_invested.get(month, 0)
        remaining = self.monthly_cap - already

        final_amt = min(base_amt, remaining)

        if remaining <= 0:
            final_amt = 0
            rule_label = "Cap Hit"

        self.monthly_invested[month] = already + final_amt

        return final_amt, fall, rule_label

    def get_charts(self):
        return [
            "price_with_buys",
            "equity_curve",
            "monthly_returns"
        ]
