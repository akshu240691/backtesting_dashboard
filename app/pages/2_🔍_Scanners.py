import streamlit as st
import importlib
import pkgutil
import pandas as pd
import sys
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from screeners.base import BaseScanner
from core.universes import NIFTY50_TICKERS

st.set_page_config(page_title="Stock Scanners", layout="wide")
st.title("🔍 Stock Scanners")
st.caption("Run prebuilt scanners to find opportunities")

# -------- Discover scanners --------
scanner_classes = {}

for _, module_name, _ in pkgutil.iter_modules(["screeners"]):
    module = importlib.import_module(f"screeners.{module_name}")
    if hasattr(module, "Scanner"):
        scanner_classes[module_name] = module.Scanner

if not scanner_classes:
    st.error("No scanners found")
    st.stop()

scanner_key = st.selectbox(
    "Choose a scanner",
    list(scanner_classes.keys())
)

ScannerClass = scanner_classes[scanner_key]
scanner: BaseScanner = ScannerClass()

st.subheader(scanner.name)
st.info(scanner.description)

# -------- Parameters (slider etc.) --------
params = scanner.render_parameters(st)

# -------- Run scanner --------
if st.button("▶ Run Scanner"):
    with st.spinner("Scanning market..."):
        df = scanner.scan(
            tickers=NIFTY50_TICKERS,
            params=params
        )

    if df.empty:
        st.warning("No stocks matched this scanner")
        st.stop()

    # Ensure numeric sort
    sort_col = scanner.sort_column()

    if sort_col in df.columns:
        df[sort_col] = pd.to_numeric(df[sort_col], errors="coerce")
        df = df.sort_values(sort_col)

    st.dataframe(df, use_container_width=True)
