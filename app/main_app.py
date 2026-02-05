import streamlit as st
import importlib
import pkgutil
import pandas as pd
import yfinance as yf
import sys
import os
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
from core.backtester import Backtester

import altair as alt
import streamlit as st


from app.charts import (
    render_price_with_buys,
    render_equity_curve,
    render_monthly_returns
)


# ---------------- Page Config ----------------
st.set_page_config(
    page_title="Trading Strategy Dashboard",
    layout="wide"
)

st.title("📊 Trading Strategy Backtesting Dashboard")
st.caption("Clean, extensible backtesting framework")

# ---------------- Sidebar ----------------
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Go to:",
    ["🏠 Home", "📈 Strategies"]
)


NIFTY50_TICKERS = {
    "NIFTYBEES (Default)": "NIFTYBEES.NS",
    "Reliance Industries": "RELIANCE.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "Infosys": "INFY.NS",
    "TCS": "TCS.NS",
    "Hindustan Unilever": "HINDUNILVR.NS",
    "ITC": "ITC.NS",
    "Kotak Mahindra Bank": "KOTAKBANK.NS",
    "Axis Bank": "AXISBANK.NS",
    "Larsen & Toubro": "LT.NS",
    "SBI": "SBIN.NS",
    "Bharti Airtel": "BHARTIARTL.NS",
    "Bajaj Finance": "BAJFINANCE.NS",
    "Asian Paints": "ASIANPAINT.NS",
    "Maruti Suzuki": "MARUTI.NS",
    "HCL Technologies": "HCLTECH.NS",
    "Nestle India": "NESTLEIND.NS",
    "UltraTech Cement": "ULTRACEMCO.NS",
    "Sun Pharma": "SUNPHARMA.NS",
    "Titan": "TITAN.NS",
    "Power Grid": "POWERGRID.NS",
    "NTPC": "NTPC.NS",
    "JSW Steel": "JSWSTEEL.NS",
    "Coal India": "COALINDIA.NS",
    "Tata Motors": "TATAMOTORS.NS",
    "Tata Steel": "TATASTEEL.NS",
    "Adani Ports": "ADANIPORTS.NS",
    "BPCL": "BPCL.NS",
    "Tech Mahindra": "TECHM.NS",
    "Eicher Motors": "EICHERMOT.NS",
    "Wipro": "WIPRO.NS",
    "Grasim": "GRASIM.NS",
    "Britannia": "BRITANNIA.NS",
    "HDFC Life": "HDFCLIFE.NS",
    "Cipla": "CIPLA.NS",
    "Apollo Hospitals": "APOLLOHOSP.NS",
    "ONGC": "ONGC.NS",
    "IndusInd Bank": "INDUSINDBK.NS",
    "SBI Life": "SBILIFE.NS",
    "UPL": "UPL.NS",
    "Divi's Labs": "DIVISLAB.NS",
    "Tata Consumer": "TATACONSUM.NS",
    "Bajaj Auto": "BAJAJ-AUTO.NS",
    "Hindalco": "HINDALCO.NS",
    "Mahindra & Mahindra": "M&M.NS",
    "Dr. Reddy's": "DRREDDY.NS",
    "Adani Enterprises": "ADANIENT.NS",
    "Hero MotoCorp": "HEROMOTOCO.NS",
}



# ---------------- Home ----------------
if page == "🏠 Home":
    st.header("Welcome 👋")

    st.markdown("""
    ### What this dashboard does
    - Run multiple trading strategies
    - Backtest using real historical data
    - Analyze returns, XIRR & trades

    ### Architecture (important)
    - UI ≠ Strategy
    - Strategy ≠ Backtester
    - Backtester ≠ Metrics
    """)

    st.success("Select **📈 Strategies** from the sidebar to begin.")

# ---------------- Strategies ----------------
elif page == "📈 Strategies":
    st.header("📈 Strategy Backtesting")

    # --- Discover strategies dynamically ---
    strategy_classes = {}

    for _, module_name, _ in pkgutil.iter_modules(["strategies"]):
        module = importlib.import_module(f"strategies.{module_name}")
        if hasattr(module, "Strategy"):
            strategy_classes[module_name] = module.Strategy

    if not strategy_classes:
        st.error("No valid strategies found.")
        st.stop()

    selected_strategy = st.selectbox(
        "Choose a strategy",
        ["-- Select --"] + list(strategy_classes.keys())
    )


    if selected_strategy == "-- Select --":
        st.info("Select a strategy to configure and run.")
        st.stop()

        # --- Strategy-specific params ---
    StrategyClass = strategy_classes[selected_strategy]

    # --- Common Inputs ---
    st.subheader("Configuration")

    col1, col2, col3 = st.columns(3)

    with col1:
        if (
                hasattr(StrategyClass, "supports_nifty50_dropdown")
                and StrategyClass.supports_nifty50_dropdown()
        ):
            selected_stock = st.selectbox(
                "Select Stock (NIFTY 50)",
                list(NIFTY50_TICKERS.keys()),
                index=0
            )
            ticker = NIFTY50_TICKERS[selected_stock]
            st.caption(f"📈 Yahoo Finance Symbol: `{ticker}`")
        else:
            ticker = st.text_input("Ticker", "NIFTYBEES.NS")

    with col2:
        start_date = st.date_input("Start Date", pd.to_datetime("2020-01-01"))

    with col3:
        end_date = st.date_input("End Date", pd.Timestamp.today())

    investment = st.number_input(
        "Investment per trade (₹)",
        value=5000,
        step=500
    )

    # --- Load Data ---
    data = yf.download(ticker, start=start_date, end=end_date)

    if data.empty:
        st.error("No data available.")
        st.stop()

    strategy = StrategyClass.render_parameters(st)

    # --- Run Backtest ---
    backtester = Backtester(
        data=data,
        strategy=strategy,
        default_investment=investment
    )

    results = backtester.run()
    charts = strategy.get_charts()

    st.divider()

    for chart in charts:
        if chart == "price_with_buys":
            render_price_with_buys(
                data=data,
                buy_days=results["buy_days"]
            )

        elif chart == "equity_curve":
            render_equity_curve(
                data=data,
                buy_days=results["buy_days"]
            )
        elif chart == "monthly_returns":
            render_monthly_returns(results["buy_days"],monthly_cap=50000)

    # --- Display Results ---
    st.subheader("Results")

    col1, col2, col3, col4, col5 = st.columns([3,3,3,3,3])

    col1.metric("Total Investment", f"₹{results['total_investment']:,.0f}")
    col2.metric("Current Value", f"₹{results['current_value']:,.0f}")
    col3.metric("Profit", f"₹{results['profit']:,.0f}")
    col4.metric("Total Return %", f"{results['total_return_pct']:.2f}%")
    st.metric("XIRR (%)", f"{results['xirr']:.2f}%")

    st.subheader("📋 Transaction Log")

    buy_df = results["buy_days"].copy()

    # Ensure Date is a column (not index)
    if "Date" not in buy_df.columns:
        buy_df = buy_df.reset_index()

    if buy_df.empty:
        st.info("No trades executed.")
    else:
        st.dataframe(
            buy_df[["Date", "Close","Fall %","Rule", "Investment", "Units Bought"]],
            use_container_width=True
        )

