
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Executive BI Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# 2. CUSTOM DESIGN - NAVY & TEAL
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #E8F1F5;
    }

    [data-testid="stHeader"] {
        background-color: #E8F1F5;
    }

    [data-testid="stSidebar"] {
        background-color: #142D4E;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: white !important;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #D5E2E9;
        box-shadow: 0 2px 8px rgba(20, 45, 78, 0.06);
    }

    [data-testid="stMetricLabel"] {
        color: #526779;
    }

    [data-testid="stMetricValue"] {
        color: #142D4E;
    }

    h1, h2, h3 {
        color: #142D4E;
    }

    .stButton button,
    .stDownloadButton button {
        background-color: #167D8D;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 18px;
    }

    .stButton button:hover,
    .stDownloadButton button:hover {
        background-color: #116574;
        color: white;
        border: none;
    }

    div[data-baseweb="select"] > div {
        border-radius: 8px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #D5E2E9;
        border-radius: 10px;
    }

    hr {
        border-color: #D5E2E9;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. CHART DESIGN SETTINGS
# ==========================================

NAVY = "#142D4E"
TEAL = "#167D8D"
LIGHT_TEAL = "#62B6B7"
BACKGROUND = "#E8F1F5"

CHART_LAYOUT = {
    "template": "plotly_white",
    "paper_bgcolor": "#FFFFFF",
    "plot_bgcolor": "#FFFFFF",
    "font": {
        "family": "Arial",
        "color": NAVY,
        "size": 12
    },
    "title_font": {
        "size": 17,
        "color": NAVY
    },
    "margin": dict(l=20, r=20, t=60, b=30),
    "hoverlabel": {
        "bgcolor": NAVY,
        "font_color": "#FFFFFF"
    }
}


# ==========================================
# 4. LOAD AND CLEAN DATA
# ==========================================

DATA_PATH = Path(__file__).parent / "data" / "Online_Retail.xlsx"


@st.cache_data
def load_data():

    df = pd.read_excel(DATA_PATH)

    df = df.drop_duplicates()

    df["InvoiceNo"] = df["InvoiceNo"].astype(str)

    df["Quantity"] = pd.to_numeric(
        df["Quantity"], errors="coerce"
    )

    df["UnitPrice"] = pd.to_numeric(
        df["UnitPrice"], errors="coerce"
    )

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"], errors="coerce"
    )

    df = df.dropna(
        subset=[
            "Description",
            "Quantity",
            "UnitPrice",
            "InvoiceDate"
        ]
    )

    # Remove cancelled invoices
    df = df[~df["InvoiceNo"].str.startswith("C")]

    # Remove invalid quantities and prices
    df = df[
        (df["Quantity"] > 0) &
        (df["UnitPrice"] > 0)
    ]

    # Calculate Revenue
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]

    # Extract Month
    df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)

    return df


if not DATA_PATH.exists():
    st.error("Dataset not found. Check the data folder.")
    st.stop()

df = load_data()


# ==========================================
# 5. DASHBOARD HEADER
# ==========================================

st.title("📊 Executive Business Intelligence Dashboard")

st.markdown("### Online Retail Sales Performance")

st.caption(
    "An interactive analysis of retail sales, customers and products."
)

st.divider()


# ==========================================
# 6. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🔎 Dashboard Filters")

st.sidebar.markdown("---")

# Date Filter
min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Country Filter
countries = sorted(df["Country"].dropna().unique())

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=countries,
    default=[]
)

# Product Filter
product_keyword = st.sidebar.text_input(
    "Search Product",
    placeholder="Enter product name..."
)

st.sidebar.markdown("---")

st.sidebar.caption("Executive BI Dashboard | Online Retail")


# ==========================================
# 7. APPLY FILTERS
# ==========================================

filtered_df = df.copy()

if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:

        start_date, end_date = date_range

        filtered_df = filtered_df[
            (filtered_df["InvoiceDate"].dt.date >= start_date) &
            (filtered_df["InvoiceDate"].dt.date <= end_date)
        ]

    elif len(date_range) == 1:

        selected_date = date_range[0]

        filtered_df = filtered_df[
            filtered_df["InvoiceDate"].dt.date == selected_date
        ]

else:

    filtered_df = filtered_df[
        filtered_df["InvoiceDate"].dt.date == date_range
    ]


if selected_countries:

    filtered_df = filtered_df[
        filtered_df["Country"].isin(selected_countries)
    ]


if product_keyword.strip():

    filtered_df = filtered_df[
        filtered_df["Description"].str.contains(
            product_keyword.strip(),
            case=False,
            na=False
        )
    ]


if filtered_df.empty:

    st.warning("No data found for the selected filters.")
    st.stop()


# ==========================================
# 8. KPI CALCULATIONS
# ==========================================

total_revenue = filtered_df["Revenue"].sum()

total_orders = filtered_df["InvoiceNo"].nunique()

total_customers = filtered_df["CustomerID"].nunique()

total_units = filtered_df["Quantity"].sum()

average_order_value = (
    total_revenue / total_orders
    if total_orders > 0 else 0
)


# ==========================================
# 9. KPI CARDS
# ==========================================

st.subheader("📌 Business Performance Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Revenue",
    f"£{total_revenue:,.2f}"
)

col2.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Total Customers",
    f"{total_customers:,}"
)

col4.metric(
    "Units Sold",
    f"{total_units:,.0f}"
)

col5.metric(
    "Average Order Value",
    f"£{average_order_value:,.2f}"
)

st.divider()


# ==========================================
# 10. MONTHLY REVENUE TREND
# ==========================================

st.subheader("📈 Monthly Revenue Trend")

monthly_revenue = (
    filtered_df.groupby("Month")["Revenue"]
    .sum()
    .reset_index()
    .sort_values("Month")
)

fig1 = px.line(
    monthly_revenue,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Performance",
    labels={
        "Month": "Month",
        "Revenue": "Revenue (£)"
    },
    color_discrete_sequence=[TEAL]
)

fig1.update_traces(
    line=dict(width=3),
    marker=dict(
        size=8,
        color=TEAL,
        line=dict(width=1, color=NAVY)
    ),
    hovertemplate=(
        "Month: %{x}<br>"
        "Revenue: £%{y:,.2f}"
        "<extra></extra>"
    )
)

fig1.update_layout(
    **CHART_LAYOUT,
    hovermode="x unified",
    xaxis_title="Month",
    yaxis_title="Revenue (£)"
)

st.plotly_chart(
    fig1,
    use_container_width=True,
    key="monthly_revenue_chart"
)


# ==========================================
# 11. COUNTRY SALES ANALYSIS
# ==========================================

col1, col2 = st.columns(2)

with col1:

    st.subheader("🌍 Revenue by Country")

    country_revenue = (
        filtered_df.groupby("Country")["Revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("Revenue")
    )

    fig2 = px.bar(
        country_revenue,
        x="Revenue",
        y="Country",
        orientation="h",
        title="Top 10 Countries by Revenue",
        labels={
            "Revenue": "Revenue (£)",
            "Country": "Country"
        },
        color_discrete_sequence=[NAVY]
    )

    fig2.update_traces(
        marker_line_color=TEAL,
        marker_line_width=1,
        hovertemplate=(
            "Country: %{y}<br>"
            "Revenue: £%{x:,.2f}"
            "<extra></extra>"
        )
    )

    fig2.update_layout(
        **CHART_LAYOUT,
        xaxis_title="Revenue (£)",
        yaxis_title=""
    )

    st.plotly_chart(
        fig2,
        use_container_width=True,
        key="country_revenue_chart"
    )


# ==========================================
# 12. TOP PRODUCTS ANALYSIS
# ==========================================

with col2:

    st.subheader("🏆 Top Products")

    product_revenue = (
        filtered_df.groupby("Description")["Revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("Revenue")
    )

    fig3 = px.bar(
        product_revenue,
        x="Revenue",
        y="Description",
        orientation="h",
        title="Top 10 Products by Revenue",
        labels={
            "Revenue": "Revenue (£)",
            "Description": "Product"
        },
        color_discrete_sequence=[TEAL]
    )

    fig3.update_traces(
        marker_line_color=NAVY,
        marker_line_width=1,
        hovertemplate=(
            "Product: %{y}<br>"
            "Revenue: £%{x:,.2f}"
            "<extra></extra>"
        )
    )

    fig3.update_layout(
        **CHART_LAYOUT,
        xaxis_title="Revenue (£)",
        yaxis_title=""
    )

    st.plotly_chart(
        fig3,
        use_container_width=True,
        key="top_products_chart"
    )


# ==========================================
# 13. AUTOMATED BUSINESS INSIGHTS
# ==========================================

st.divider()

st.header("💡 Automated Business Insights")


# Country Performance
country_performance = (
    filtered_df.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)

best_country = country_performance.index[0]

lowest_country = country_performance.index[-1]


# Product Performance
product_performance = (
    filtered_df.groupby("Description")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)

best_product = product_performance.index[0]


# Best Month
best_month = monthly_revenue.loc[
    monthly_revenue["Revenue"].idxmax(), "Month"
]

best_month_revenue = monthly_revenue["Revenue"].max()


# Revenue Growth
monthly_sorted = monthly_revenue.sort_values("Month")

if len(monthly_sorted) >= 2:

    current_revenue = monthly_sorted.iloc[-1]["Revenue"]

    previous_revenue = monthly_sorted.iloc[-2]["Revenue"]

    if previous_revenue != 0:

        growth = (
            (current_revenue - previous_revenue)
            / previous_revenue
        ) * 100

        growth_text = f"{growth:+.1f}%"

    else:

        growth_text = "N/A"

else:

    growth_text = "Not enough data"


# Display Insights
col1, col2, col3 = st.columns(3)

with col1:

    st.success(
        f"🌍 **Top Country**\n\n"
        f"{best_country}\n\n"
        f"Revenue: £{country_performance.iloc[0]:,.2f}"
    )

with col2:

    st.info(
        f"🏆 **Top Product**\n\n"
        f"{best_product[:60]}\n\n"
        f"Revenue: £{product_performance.iloc[0]:,.2f}"
    )

with col3:

    st.warning(
        f"📉 **Lowest Revenue Country**\n\n"
        f"{lowest_country}\n\n"
        f"Revenue: £{country_performance.iloc[-1]:,.2f}"
    )


# Monthly Insights
col4, col5 = st.columns(2)

with col4:

    st.metric(
        "Best Revenue Month",
        best_month,
        f"£{best_month_revenue:,.2f}"
    )

with col5:

    st.metric(
        "Latest Month Revenue Change",
        growth_text,
        help="Comparison with the previous available month."
    )


# ==========================================
# 14. TOP 5 PRODUCTS TABLE
# ==========================================

st.subheader("🏅 Top 5 Products Performance")

top_5_products = (
    filtered_df.groupby("Description")
    .agg(
        Total_Revenue=("Revenue", "sum"),
        Units_Sold=("Quantity", "sum")
    )
    .sort_values("Total_Revenue", ascending=False)
    .head(5)
    .reset_index()
)

top_5_products["Total_Revenue"] = (
    top_5_products["Total_Revenue"].round(2)
)

st.dataframe(
    top_5_products,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 15. DATA EXPORT
# ==========================================

st.divider()

st.subheader("📥 Export Filtered Data")

csv = filtered_df.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    label="📥 Download Filtered CSV",
    data=csv,
    file_name="filtered_retail_data.csv",
    mime="text/csv",
    key="filtered_csv_download"
)


# ==========================================
# 16. FOOTER
# ==========================================

st.caption(
    "Data Source: UCI Online Retail Dataset | "
    "Revenue = Quantity × UnitPrice | "
    "All insights are calculated from the selected filters."
)

st.success("Dashboard loaded successfully!")


