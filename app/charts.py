import streamlit as st
import altair as alt
import pandas as pd

def _ensure_date_column(df):
    """
    Ensures dataframe has a Date column.
    Works whether Date is index or column.
    """
    df = df.copy()

    if "Date" not in df.columns:
        if isinstance(df.index, pd.DatetimeIndex):
            df = df.reset_index()
        else:
            raise ValueError("No Date column or DatetimeIndex found")

    df["Date"] = pd.to_datetime(df["Date"])
    return df

def render_price_with_buys(data, buy_days):
    st.subheader("📊 Price Chart with Buy Signals")

    line = alt.Chart(data.reset_index()).mark_line().encode(
        x="Date:T", y="Close:Q"
    )

    points = alt.Chart(buy_days.reset_index()).mark_point(
        color="red", size=80
    ).encode(
        x="Date:T", y="Close:Q"
    )

    st.altair_chart(line + points, use_container_width=True)


def render_equity_curve(data, buy_days):
    st.subheader("📈 Equity Curve (Portfolio Value Over Time)")

    if buy_days.empty:
        st.info("No investments made.")
        return

    # --- Normalize price data ---
    price_df = data.copy()
    if "Date" not in price_df.columns:
        price_df = price_df.reset_index()

    price_df["Date"] = pd.to_datetime(price_df["Date"])

    close = price_df["Close"]
    if hasattr(close, "ndim") and close.ndim > 1:
        close = close.iloc[:, 0]
    price_df["Close"] = close.astype(float)

    # --- Normalize buy data ---
    buys_df = buy_days.copy()
    if "Date" not in buys_df.columns:
        buys_df = buys_df.reset_index()

    buys_df["Date"] = pd.to_datetime(buys_df["Date"])

    # Build lookup: date -> units bought
    units_lookup = {}
    for _, row in buys_df.iterrows():
        date_val = row["Date"]

        # 🔐 Force scalar Timestamp (critical fix)
        if hasattr(date_val, "__iter__"):
            date_val = date_val.iloc[0]

        date_val = pd.to_datetime(date_val)

        units = float(row["Units Bought"])
        units_lookup[date_val] = units_lookup.get(date_val, 0.0) + units

    # Build equity curve
    equity_dates = []
    equity_values = []

    total_units = 0.0

    for _, row in price_df.iterrows():
        date_val = row["Date"]

        # 🔐 Force scalar Timestamp (FINAL FIX)
        if hasattr(date_val, "__iter__"):
            date_val = date_val.iloc[0]

        date_val = pd.to_datetime(date_val)

        price = float(row["Close"])

        if date_val in units_lookup:
            total_units += units_lookup[date_val]

        equity_dates.append(date_val)
        equity_values.append(total_units * price)

    equity_df = pd.DataFrame({
        "Date": equity_dates,
        "Portfolio Value": equity_values
    })

    if equity_df["Portfolio Value"].max() == 0:
        st.warning("No capital deployed → equity curve is flat.")

    chart = alt.Chart(equity_df).mark_line(color="green").encode(
        x="Date:T",
        y="Portfolio Value:Q"
    )

    st.altair_chart(chart, use_container_width=True)

def render_monthly_returns(buy_days, monthly_cap=50000):
    st.subheader("📅 Monthly Investment Summary")

    if buy_days.empty:
        st.info("No investments made.")
        return

    df = buy_days.copy()

    # Ensure Date column
    if "Date" not in df.columns:
        df = df.reset_index()

    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.strftime("%Y-%m")

    # Actual invested per month (already capped by strategy)
    monthly = (
        df.groupby("Month")["Investment"]
        .sum()
        .reset_index()
    )

    monthly["Cap"] = monthly_cap
    monthly["Unused Capacity"] = monthly_cap - monthly["Investment"]

    # --- Bar chart ---
    chart = alt.Chart(monthly).mark_bar().encode(
        x=alt.X("Month:N", title="Month"),
        y=alt.Y("Investment:Q", title="Invested (₹)"),
        color=alt.condition(
            alt.datum["Investment"] >= monthly_cap,
            alt.value("#e74c3c"),  # red = cap hit
            alt.value("#3498db")   # blue = normal
        ),
        tooltip=[
            alt.Tooltip("Month:N"),
            alt.Tooltip("Investment:Q", title="Invested (₹)", format=",.0f"),
            alt.Tooltip("Cap:Q", title="Monthly Cap (₹)", format=",.0f"),
            alt.Tooltip("Unused Capacity:Q", title="Unused (₹)", format=",.0f")
        ]
    ).properties(height=300)

    st.altair_chart(chart, use_container_width=True)

    # --- Table ---
    # st.dataframe(monthly, use_container_width=True)


