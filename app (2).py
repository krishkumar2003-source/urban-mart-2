import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="Interactive Data Dashboard",
    layout="wide"
)

st.title("📊 Interactive Data Dashboard")
st.markdown("Upload or select a CSV file and explore your data interactively.")

DATA_FOLDER = "data"

@st.cache_data
def load_csv(file_path):
    return pd.read_csv(file_path)

# Sidebar
st.sidebar.header("⚙️ Controls")

uploaded_file = st.sidebar.file_uploader("Upload a CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
else:
    if os.path.exists(DATA_FOLDER):
        files = [f for f in os.listdir(DATA_FOLDER) if f.endswith(".csv")]
        if files:
            selected_file = st.sidebar.selectbox("Select a dataset", files)
            df = load_csv(os.path.join(DATA_FOLDER, selected_file))
        else:
            st.warning("No CSV files found in the data folder.")
            st.stop()
    else:
        st.warning("Data folder not found.")
        st.stop()

# Data preview
st.subheader("📄 Dataset Preview")
st.dataframe(df.head(), use_container_width=True)

# Filters
st.sidebar.subheader("🔍 Filters")
filtered_df = df.copy()

for col in df.select_dtypes(include=["object", "category"]).columns:
    options = st.sidebar.multiselect(f"Filter {col}", df[col].unique())
    if options:
        filtered_df = filtered_df[filtered_df[col].isin(options)]

# KPIs
st.subheader("📌 Key Metrics")
numeric_cols = filtered_df.select_dtypes(include=["int64", "float64"]).columns

if len(numeric_cols) > 0:
    cols = st.columns(len(numeric_cols))
    for i, col in enumerate(numeric_cols):
        cols[i].metric(col, f"{filtered_df[col].mean():.2f}")

# Charts
st.subheader("📈 Visualizations")

if len(numeric_cols) >= 1:
    x_axis = st.selectbox("X-axis", filtered_df.columns)
    y_axis = st.selectbox("Y-axis", numeric_cols)

    chart_type = st.selectbox(
        "Chart Type",
        ["Line", "Bar", "Scatter", "Histogram"]
    )

    if chart_type == "Line":
        fig = px.line(filtered_df, x=x_axis, y=y_axis)
    elif chart_type == "Bar":
        fig = px.bar(filtered_df, x=x_axis, y=y_axis)
    elif chart_type == "Scatter":
        fig = px.scatter(filtered_df, x=x_axis, y=y_axis)
    else:
        fig = px.histogram(filtered_df, x=y_axis)

    st.plotly_chart(fig, use_container_width=True)

# Download
st.subheader("⬇️ Download Filtered Data")
st.download_button(
    "Download CSV",
    filtered_df.to_csv(index=False),
    file_name="filtered_data.csv",
    mime="text/csv"
)