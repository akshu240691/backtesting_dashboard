import pandas as pd
from scipy.optimize import newton


def calculate_xirr_from_data_v2(transactions_df, current_value):
    current_value = float(current_value)  # ✅ ADD THIS LINE
    """
    Version-independent XIRR calculator.
    """

    if transactions_df.empty or "Investment" not in transactions_df.columns:
        return 0.0

    df = transactions_df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    df["Investment"] = df["Investment"].astype(float)

    # Outflows
    cashflows = [-x for x in df["Investment"].tolist()]
    dates = df["Date"].tolist()

    # Final inflow (portfolio value)
    if pd.notna(current_value) and current_value > 0:
        cashflows.append(float(current_value))
        dates.append(pd.Timestamp.today())
    else:
        return 0.0

    t0 = dates[0]

    def xnpv(rate):
        return sum(
            cf / ((1 + rate) ** ((d - t0).days / 365.0))
            for cf, d in zip(cashflows, dates)
        )

    try:
        return round(newton(xnpv, 0.1) * 100, 2)
    except Exception:
        return 0.0
