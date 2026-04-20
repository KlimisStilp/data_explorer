import io
import streamlit as st
import pandas as pd

from modules.loader import load_file, detect_and_parse_datetimes, classify_columns
from modules.stats import compute_summary
from modules.plots import histogram, bar_chart, time_series_plot, datetime_distribution
from modules.missing import missing_summary, missing_bar, missing_heatmap

st.set_page_config(page_title="Data Explorer", layout="wide", page_icon="📊")

st.title("📊 Data Explorer")
st.caption("Upload a CSV or Excel file to explore distributions, statistics, missing values, and time series.")


@st.cache_data
def cached_load(file_bytes: bytes, filename: str) -> pd.DataFrame:
    buf = io.BytesIO(file_bytes)
    buf.name = filename

    class _NamedBuf(io.BytesIO):
        pass

    named = _NamedBuf(file_bytes)
    named.name = filename
    return load_file(named)


uploaded = st.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx", "xls", "xlsm"],
    help="Supported formats: CSV, Excel (.xlsx, .xls, .xlsm)",
)

if uploaded is None:
    st.info("Upload a file above to get started.")
    st.stop()

with st.spinner("Loading and analyzing your dataset..."):
    raw_bytes = uploaded.getvalue()
    df_raw = cached_load(raw_bytes, uploaded.name)
    df = detect_and_parse_datetimes(df_raw)
    col_types = classify_columns(df)
    summary = compute_summary(df, col_types)

n_rows, n_cols = df.shape
n_numeric = len(col_types["numeric"])
n_categorical = len(col_types["categorical"])
n_datetime = len(col_types["datetime"])
total_missing = df.isnull().sum().sum()
missing_pct = round(total_missing / (n_rows * n_cols) * 100, 2)

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Rows", f"{n_rows:,}")
m2.metric("Columns", n_cols)
m3.metric("Numeric", n_numeric)
m4.metric("Categorical", n_categorical)
m5.metric("Missing cells", f"{total_missing:,} ({missing_pct}%)")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Distributions", "Missing Values", "Time Series"])


with tab1:
    st.subheader("Dataset Preview")
    st.dataframe(df.head(100), use_container_width=True)

    if not summary["numeric_stats"].empty:
        st.subheader("Numeric Column Statistics")
        styled = (
            summary["numeric_stats"]
            .T.style.format("{:.3f}", na_rep="-")
            .background_gradient(axis=0, cmap="Blues", subset=["mean", "std", "50%"])
        )
        st.dataframe(styled, use_container_width=True)

    if not summary["categorical_stats"].empty:
        st.subheader("Categorical Column Statistics")
        st.dataframe(summary["categorical_stats"], use_container_width=True)

    if not summary["datetime_stats"].empty:
        st.subheader("Datetime Column Statistics")
        st.dataframe(summary["datetime_stats"], use_container_width=True)


with tab2:
    all_plot_cols = col_types["numeric"] + col_types["categorical"] + col_types["datetime"]

    if not all_plot_cols:
        st.info("No plottable columns found.")
    else:
        cols_per_row = 2
        for i in range(0, len(all_plot_cols), cols_per_row):
            row_cols = all_plot_cols[i: i + cols_per_row]
            grid = st.columns(cols_per_row)
            for j, col in enumerate(row_cols):
                with grid[j]:
                    if col in col_types["numeric"]:
                        st.plotly_chart(histogram(df, col), use_container_width=True)
                    elif col in col_types["categorical"]:
                        st.plotly_chart(bar_chart(df, col), use_container_width=True)
                    else:
                        st.plotly_chart(datetime_distribution(df, col), use_container_width=True)


with tab3:
    ms = missing_summary(df)
    if ms.empty:
        st.success("No missing values found in this dataset.")
    else:
        st.subheader(f"Missing Values Summary — {len(ms)} column(s) affected")
        st.dataframe(ms, use_container_width=True)

        bar_fig = missing_bar(df)
        if bar_fig:
            st.plotly_chart(bar_fig, use_container_width=True)

        st.subheader("Missing Value Pattern Heatmap")
        heatmap_fig = missing_heatmap(df)
        if heatmap_fig:
            st.plotly_chart(heatmap_fig, use_container_width=True)


with tab4:
    if not col_types["datetime"]:
        st.info(
            "No datetime columns detected. "
            "Datetime columns are auto-detected from string columns that look like dates (e.g. '2024-01-15'). "
            "If your date column wasn't detected, check that it contains standard date formats."
        )
    elif not col_types["numeric"]:
        st.info("No numeric columns found to plot against time.")
    else:
        c1, c2 = st.columns(2)
        date_col = c1.selectbox("Date / time column (X axis)", col_types["datetime"])
        value_col = c2.selectbox("Numeric column (Y axis)", col_types["numeric"])
        st.plotly_chart(time_series_plot(df, date_col, value_col), use_container_width=True)

        st.subheader("Time Series Statistics")
        ts_df = df[[date_col, value_col]].dropna().sort_values(date_col)
        ts_stats = ts_df[value_col].describe(percentiles=[0.25, 0.5, 0.75]).to_frame().T
        st.dataframe(ts_stats, use_container_width=True)
