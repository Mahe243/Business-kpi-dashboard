"""
app.py
------
Business KPI Dashboard
Built with: Streamlit + Plotly + TextBlob

Run with:
    streamlit run app.py
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from textblob import TextBlob

# ----------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Business KPI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SALES_PATH = os.path.join(BASE_DIR, "data", "sales_data.csv")
FEEDBACK_PATH = os.path.join(BASE_DIR, "data", "feedback_data.csv")


# ----------------------------------------------------------------------
# DATA LOADING (cached so the app stays fast)
# ----------------------------------------------------------------------
@st.cache_data
def load_sales_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"])
    df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    df["Year"] = df["Date"].dt.year
    return df


@st.cache_data
def load_feedback_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"])

    def get_sentiment(text: str) -> str:
        polarity = TextBlob(str(text)).sentiment.polarity
        if polarity > 0.1:
            return "Positive"
        elif polarity < -0.1:
            return "Negative"
        return "Neutral"

    def get_polarity(text: str) -> float:
        return TextBlob(str(text)).sentiment.polarity

    df["Polarity"] = df["FeedbackText"].apply(get_polarity)
    df["Sentiment"] = df["FeedbackText"].apply(get_sentiment)
    return df


if not os.path.exists(SALES_PATH) or not os.path.exists(FEEDBACK_PATH):
    st.error(
        "Data files not found. Please run `python generate_data.py` first "
        "to create the sample dataset in the `data/` folder."
    )
    st.stop()

sales_df = load_sales_data(SALES_PATH)
feedback_df = load_feedback_data(FEEDBACK_PATH)

# ----------------------------------------------------------------------
# SIDEBAR — INTERACTIVE FILTERS
# ----------------------------------------------------------------------
st.sidebar.title("🔍 Filters")

min_date = sales_df["Date"].min().date()
max_date = sales_df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

regions = sorted(sales_df["Region"].unique())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

categories = sorted(sales_df["Category"].unique())
selected_categories = st.sidebar.multiselect("Category", categories, default=categories)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Tip: adjust the date range, region, or category filters — "
    "every KPI and chart below updates instantly."
)

# Apply filters
mask = (
    (sales_df["Date"].dt.date >= start_date)
    & (sales_df["Date"].dt.date <= end_date)
    & (sales_df["Region"].isin(selected_regions))
    & (sales_df["Category"].isin(selected_categories))
)
filtered_df = sales_df.loc[mask].copy()

feedback_mask = (
    (feedback_df["Date"].dt.date >= start_date)
    & (feedback_df["Date"].dt.date <= end_date)
    & (feedback_df["Region"].isin(selected_regions))
    & (feedback_df["Category"].isin(selected_categories))
)
filtered_feedback = feedback_df.loc[feedback_mask].copy()

# ----------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------
st.title("📊 Business KPI Dashboard")
st.caption(
    f"Showing data from **{start_date}** to **{end_date}** | "
    f"Regions: {', '.join(selected_regions) if selected_regions else 'None'} | "
    f"Categories: {', '.join(selected_categories) if selected_categories else 'None'}"
)

if filtered_df.empty:
    st.warning("No data matches the selected filters. Please widen your filter selection.")
    st.stop()

# ----------------------------------------------------------------------
# KPI CALCULATIONS
# ----------------------------------------------------------------------
total_revenue = filtered_df["Revenue"].sum()
total_profit = filtered_df["Profit"].sum()
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0
new_customers = filtered_df.loc[filtered_df["NewCustomer"], "CustomerID"].nunique()
total_unique_customers = filtered_df["CustomerID"].nunique()

# Compare vs previous period of equal length (for delta indicators)
period_days = (end_date - start_date).days + 1
prev_end = pd.Timestamp(start_date) - pd.Timedelta(days=1)
prev_start = prev_end - pd.Timedelta(days=period_days - 1)

prev_mask = (
    (sales_df["Date"] >= prev_start)
    & (sales_df["Date"] <= prev_end)
    & (sales_df["Region"].isin(selected_regions))
    & (sales_df["Category"].isin(selected_categories))
)
prev_df = sales_df.loc[prev_mask]

prev_revenue = prev_df["Revenue"].sum()
prev_profit = prev_df["Profit"].sum()
prev_new_customers = prev_df.loc[prev_df["NewCustomer"], "CustomerID"].nunique()

def pct_change(current, previous):
    if previous == 0:
        return None
    return (current - previous) / previous * 100

revenue_delta = pct_change(total_revenue, prev_revenue)
profit_delta = pct_change(total_profit, prev_profit)
customer_delta = pct_change(new_customers, prev_new_customers)

# ----------------------------------------------------------------------
# KPI CARDS
# ----------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "💰 Total Revenue",
    f"${total_revenue:,.0f}",
    f"{revenue_delta:+.1f}% vs prev. period" if revenue_delta is not None else None,
)
col2.metric(
    "📈 Total Profit",
    f"${total_profit:,.0f}",
    f"{profit_delta:+.1f}% vs prev. period" if profit_delta is not None else None,
)
col3.metric(
    "🧮 Profit Margin",
    f"{profit_margin:.1f}%",
)
col4.metric(
    "👥 New Customers",
    f"{new_customers:,}",
    f"{customer_delta:+.1f}% vs prev. period" if customer_delta is not None else None,
)

st.markdown("---")

# ----------------------------------------------------------------------
# MONTHLY TRENDS — Revenue & Profit
# ----------------------------------------------------------------------
st.subheader("📆 Monthly Revenue & Profit Trend")

monthly = (
    filtered_df.groupby("Month")[["Revenue", "Profit"]]
    .sum()
    .reset_index()
    .sort_values("Month")
)

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=monthly["Month"], y=monthly["Revenue"],
    mode="lines+markers", name="Revenue",
    line=dict(color="#2E86DE", width=3),
))
fig_trend.add_trace(go.Scatter(
    x=monthly["Month"], y=monthly["Profit"],
    mode="lines+markers", name="Profit",
    line=dict(color="#10AC84", width=3),
))
fig_trend.update_layout(
    xaxis_title="Month",
    yaxis_title="Amount ($)",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=10, r=10, t=30, b=10),
)
st.plotly_chart(fig_trend, use_container_width=True)

# ----------------------------------------------------------------------
# CUSTOMER GROWTH TREND
# ----------------------------------------------------------------------
st.subheader("👥 Customer Growth Trend")

customer_growth = (
    filtered_df[filtered_df["NewCustomer"]]
    .groupby("Month")["CustomerID"]
    .nunique()
    .reset_index()
    .rename(columns={"CustomerID": "NewCustomers"})
    .sort_values("Month")
)
customer_growth["CumulativeCustomers"] = customer_growth["NewCustomers"].cumsum()

fig_customers = go.Figure()
fig_customers.add_trace(go.Bar(
    x=customer_growth["Month"], y=customer_growth["NewCustomers"],
    name="New Customers (monthly)", marker_color="#F39C12",
))
fig_customers.add_trace(go.Scatter(
    x=customer_growth["Month"], y=customer_growth["CumulativeCustomers"],
    name="Cumulative Customers", mode="lines+markers",
    line=dict(color="#8E44AD", width=3), yaxis="y2",
))
fig_customers.update_layout(
    xaxis_title="Month",
    yaxis=dict(title="New Customers"),
    yaxis2=dict(title="Cumulative Customers", overlaying="y", side="right"),
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=10, r=10, t=30, b=10),
)
st.plotly_chart(fig_customers, use_container_width=True)

# ----------------------------------------------------------------------
# REGION & CATEGORY BREAKDOWN
# ----------------------------------------------------------------------
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("🌍 Revenue by Region")
    region_rev = filtered_df.groupby("Region")["Revenue"].sum().reset_index()
    fig_region = px.bar(
        region_rev.sort_values("Revenue", ascending=True),
        x="Revenue", y="Region", orientation="h",
        color="Revenue", color_continuous_scale="Blues",
        text_auto=".2s",
    )
    fig_region.update_layout(margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_region, use_container_width=True)

with col_b:
    st.subheader("🛍️ Revenue Share by Category")
    cat_rev = filtered_df.groupby("Category")["Revenue"].sum().reset_index()
    fig_cat = px.pie(
        cat_rev, names="Category", values="Revenue", hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_cat.update_traces(textinfo="percent+label")
    fig_cat.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_cat, use_container_width=True)

# ----------------------------------------------------------------------
# PROFIT MARGIN BY CATEGORY
# ----------------------------------------------------------------------
st.subheader("📊 Profit Margin by Category")
cat_summary = filtered_df.groupby("Category")[["Revenue", "Profit"]].sum().reset_index()
cat_summary["Margin %"] = (cat_summary["Profit"] / cat_summary["Revenue"] * 100).round(1)

fig_margin = px.bar(
    cat_summary.sort_values("Margin %", ascending=False),
    x="Category", y="Margin %", color="Margin %",
    color_continuous_scale="Greens", text="Margin %",
)
fig_margin.update_traces(texttemplate="%{text}%", textposition="outside")
fig_margin.update_layout(margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
st.plotly_chart(fig_margin, use_container_width=True)

st.markdown("---")

# ----------------------------------------------------------------------
# CUSTOMER FEEDBACK SENTIMENT (TextBlob)
# ----------------------------------------------------------------------
st.subheader("💬 Customer Feedback Sentiment (powered by TextBlob)")

if filtered_feedback.empty:
    st.info("No feedback records for the selected filters.")
else:
    sent_col1, sent_col2 = st.columns([1, 2])

    with sent_col1:
        sentiment_counts = filtered_feedback["Sentiment"].value_counts().reset_index()
        sentiment_counts.columns = ["Sentiment", "Count"]
        fig_sentiment = px.pie(
            sentiment_counts, names="Sentiment", values="Count", hole=0.45,
            color="Sentiment",
            color_discrete_map={"Positive": "#2ECC71", "Neutral": "#F1C40F", "Negative": "#E74C3C"},
        )
        fig_sentiment.update_traces(textinfo="percent+label")
        fig_sentiment.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_sentiment, use_container_width=True)

        avg_polarity = filtered_feedback["Polarity"].mean()
        st.metric("Average Sentiment Polarity", f"{avg_polarity:+.2f}",
                   help="Range: -1 (very negative) to +1 (very positive)")

    with sent_col2:
        st.markdown("**Recent feedback**")
        display_cols = ["Date", "Region", "Category", "FeedbackText", "Sentiment", "Polarity"]
        st.dataframe(
            filtered_feedback[display_cols]
            .sort_values("Date", ascending=False)
            .head(15)
            .reset_index(drop=True),
            use_container_width=True,
            height=380,
        )

st.markdown("---")
st.caption("Business KPI Dashboard · Built with Streamlit, Plotly & TextBlob")
