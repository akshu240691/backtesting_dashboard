import streamlit as st

st.set_page_config(
    page_title="Trading Platform Dashboard",
    layout="wide"
)

st.title("📊 Trading Analytics Platform")
st.caption("Backtesting • Scanners • Research")

st.markdown("""
### What can you do here?
- 📈 **Backtest** investment strategies on historical data
- 🔍 **Scan** markets for opportunities
- 🧠 Build a disciplined, rule-based investing system
""")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Strategy Backtesting")
    st.write("""
    - Test dip-buy strategies  
    - View equity curve & XIRR  
    - Analyze trade-by-trade performance  
    """)
    if st.button("🚀 Go to Backtesting"):
        st.switch_page("pages/1_📈_Backtesting.py")

with col2:
    st.subheader("🔍 Market Scanners")
    st.write("""
    - Find stocks on dips  
    - Apply rule-based filters  
    - Discover opportunities quickly  
    """)
    if st.button("🔎 Go to Scanners"):
        st.switch_page("pages/2_🔍_Scanners.py")

st.divider()

st.info("👈 You can also navigate using the sidebar at any time.")
