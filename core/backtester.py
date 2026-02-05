import pandas as pd
from core.metrics import calculate_xirr_from_data_v2

class Backtester:

    def __init__(self, data, strategy, default_investment):
        self.data = data
        self.strategy = strategy
        self.default_investment = default_investment

    def run(self):
        df = self.strategy.generate_signals(self.data)

        buy_days = df[df["Buy"]].copy()
        # Ensure Date is column

        investments = []
        units = []
        falls = []
        rules_triggered = []  # add near falls list
        for _, row in buy_days.iterrows():
            result = self.strategy.get_investment_amount(
                row=row,
                default_amount=self.default_investment
            )

            if isinstance(result, tuple) and len(result) == 3:
                amt, fall, rule = result
            elif isinstance(result, tuple):
                amt, fall = result
                rule = "N/A"
            else:
                amt = result
                fall = abs(float(row["Change %"]))
                rule = "Fixed"

            investments.append(amt)
            units.append(amt / row["Close"] if amt > 0 else 0)
            falls.append(fall)
            rules_triggered.append(rule)
        buy_days["Investment"] = investments
        buy_days["Units Bought"] = units
        buy_days["Fall %"] = falls
        buy_days["Rule"] = rules_triggered

        total_units = buy_days["Units Bought"].sum()
        total_investment = buy_days["Investment"].sum()
        current_price = float(df["Close"].iloc[-1])
        current_value = total_units * current_price
        # --- XIRR ---
        buy_days = buy_days.reset_index()
        transactions_df = buy_days[["Date", "Investment"]].copy()

        xirr = calculate_xirr_from_data_v2(
            transactions_df=transactions_df,
            current_value=current_value
        )
        if total_investment > 0:
            total_return_pct = (current_value - total_investment) / total_investment * 100
        else:
            total_return_pct = 0.0
        return {
            "buy_days": buy_days,
            "total_investment": float(total_investment),
            "current_value": float(current_value),
            "profit": float(current_value - total_investment),
            "total_return_pct": float(total_return_pct),
            "xirr": float(xirr)
        }
