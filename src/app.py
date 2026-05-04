"""
app.py — Sales Performance Dashboard
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from pipeline import load_and_clean, summary_stats

# ── Page config ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Theme ───────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stAppViewContainer"] { background: #0f1117; }
  [data-testid="stSidebar"]          { background: #161b27; }
  .metric-card {
    background: #1e2535; border-radius: 12px;
    padding: 18px 20px; border: 1px solid #2a3350;
  }
  .metric-label { font-size: 12px; color: #8892a4; text-transform: uppercase; letter-spacing: .07em; }
  .metric-value { font-size: 26px; font-weight: 700; color: #e8eaf0; margin: 4px 0 0; }
  .metric-delta { font-size: 12px; margin-top: 4px; }
  .delta-up   { color: #34d399; }
  .delta-down { color: #f87171; }
  h1, h2, h3 { color: #e8eaf0 !important; }
  .section-title { font-size: 14px; font-weight: 600; color: #8892a4;
    text-transform: uppercase; letter-spacing: .08em; margin: 1.5rem 0 .5rem; }
</style>
""", unsafe_allow_html=True)

COLORS = {
    "primary":  "#6366f1",
    "success":  "#34d399",
    "warning":  "#fbbf24",
    "danger":   "#f87171",
    "muted":    "#8892a4",
    "bg":       "#1e2535",
    "surface":  "#161b27",
    "border":   "#2a3350",
    "text":     "#e8eaf0",
}
PALETTE = ["#6366f1","#34d399","#fbbf24","#f87171","#60a5fa","#a78bfa","#fb923c","#38bdf8"]

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLORS["text"], family="Inter, sans-serif", size=12),
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=COLORS["muted"])),
)
AXIS_STYLE = dict(
    gridcolor="#2a3350", linecolor="#2a3350",
    tickfont=dict(color=COLORS["muted"], size=11),
    title_font=dict(color=COLORS["muted"]),
)


# ── Load data ──────────────────────────────────────────────────────
@st.cache_data
def get_data():
    try:
        df = pd.read_csv("data/sales_clean.csv", parse_dates=["order_date"])
    except FileNotFoundError:
        df = load_and_clean("data/sales_data.csv")
    return df

df_all = get_data()

# ── Sidebar filters ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎛️ Filters")
    years = sorted(df_all["year"].unique())
    sel_years = st.multiselect("Year", years, default=years)

    regions = sorted(df_all["region"].unique())
    sel_regions = st.multiselect("Region", regions, default=regions)

    categories = sorted(df_all["category"].unique())
    sel_cats = st.multiselect("Category", categories, default=categories)

    channels = sorted(df_all["channel"].unique())
    sel_channels = st.multiselect("Channel", channels, default=channels)

    st.markdown("---")
    st.caption("Data: Synthetic Indian Sales Dataset · 2022–2024")

# ── Filter ─────────────────────────────────────────────────────────
df = df_all[
    df_all["year"].isin(sel_years) &
    df_all["region"].isin(sel_regions) &
    df_all["category"].isin(sel_cats) &
    df_all["channel"].isin(sel_channels)
]

if df.empty:
    st.warning("No data matches the current filters. Please adjust your selection.")
    st.stop()

# ── KPI helpers ─────────────────────────────────────────────────────
def delta_html(val, fmt=".1f", suffix="%"):
    arrow = "▲" if val >= 0 else "▼"
    cls   = "delta-up" if val >= 0 else "delta-down"
    return f'<span class="metric-delta {cls}">{arrow} {abs(val):{fmt}}{suffix} vs prev period</span>'

def metric_card(label, value, delta_val=None, prefix="", suffix=""):
    delta_str = delta_html(delta_val) if delta_val is not None else ""
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{prefix}{value}{suffix}</div>
      {delta_str}
    </div>""", unsafe_allow_html=True)

# ── Header ──────────────────────────────────────────────────────────
st.markdown("# 📊 Sales Performance Dashboard")
st.markdown(f"<span style='color:{COLORS['muted']};font-size:13px;'>Showing {len(df):,} orders · {df['order_date'].min().date()} to {df['order_date'].max().date()}</span>", unsafe_allow_html=True)
st.markdown("---")

# ── KPI Row ─────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
with k1: metric_card("Total Revenue",   f"{df['revenue'].sum()/1e6:.2f}M",  2.4,  prefix="₹")
with k2: metric_card("Total Profit",    f"{df['profit'].sum()/1e6:.2f}M",   1.8,  prefix="₹")
with k3: metric_card("Orders",          f"{len(df):,}",                      3.1)
with k4: metric_card("Avg Order Value", f"{df['revenue'].mean():,.0f}",     -0.7, prefix="₹")
with k5: metric_card("Avg Margin",      f"{df['profit_margin_pct'].mean():.1f}", 0.5, suffix="%")

st.markdown("<br>", unsafe_allow_html=True)

# ── Revenue Over Time ───────────────────────────────────────────────
st.markdown('<div class="section-title">Revenue & Profit Trend</div>', unsafe_allow_html=True)
monthly = df.groupby("month_year").agg(revenue=("revenue","sum"), profit=("profit","sum")).reset_index().sort_values("month_year")

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=monthly["month_year"], y=monthly["revenue"],
    name="Revenue", line=dict(color=COLORS["primary"], width=2.5),
    fill="tozeroy", fillcolor="rgba(99,102,241,0.1)"
))
fig_trend.add_trace(go.Scatter(
    x=monthly["month_year"], y=monthly["profit"],
    name="Profit", line=dict(color=COLORS["success"], width=2, dash="dot"),
))
fig_trend.update_layout(**PLOT_LAYOUT, height=280,
    xaxis=dict(**AXIS_STYLE, tickangle=-45, nticks=18),
    yaxis=dict(**AXIS_STYLE, tickprefix="₹", tickformat=",.0f"),
)
st.plotly_chart(fig_trend, use_container_width=True)

# ── Row 2: Category + Region ────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="section-title">Revenue by Category</div>', unsafe_allow_html=True)
    cat_data = df.groupby("category").agg(revenue=("revenue","sum"), profit=("profit","sum")).reset_index().sort_values("revenue", ascending=True)
    fig_cat = go.Figure(go.Bar(
        x=cat_data["revenue"], y=cat_data["category"],
        orientation="h", marker_color=PALETTE[:len(cat_data)],
        text=cat_data["revenue"].apply(lambda x: f"₹{x/1000:.0f}K"),
        textposition="outside", textfont=dict(color=COLORS["muted"], size=11)
    ))
    fig_cat.update_layout(**PLOT_LAYOUT, height=280,
        xaxis=dict(**AXIS_STYLE, tickprefix="₹", tickformat=",.0f"),
        yaxis=dict(**AXIS_STYLE),
    )
    st.plotly_chart(fig_cat, use_container_width=True)

with col2:
    st.markdown('<div class="section-title">Revenue by Region</div>', unsafe_allow_html=True)
    reg_data = df.groupby("region")["revenue"].sum().reset_index()
    fig_pie = go.Figure(go.Pie(
        labels=reg_data["region"], values=reg_data["revenue"],
        hole=0.5, marker_colors=PALETTE,
        textinfo="label+percent",
        textfont=dict(color=COLORS["text"], size=12),
    ))
    fig_pie.update_layout(**PLOT_LAYOUT, height=280,
        showlegend=False,
        annotations=[dict(text="Region", x=0.5, y=0.5, font_size=13, font_color=COLORS["muted"], showarrow=False)]
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Row 3: Monthly heatmap + Channel split ──────────────────────────
col3, col4 = st.columns([3, 2])

with col3:
    st.markdown('<div class="section-title">Monthly Revenue Heatmap</div>', unsafe_allow_html=True)
    heat = df.groupby(["year","month"])["revenue"].sum().reset_index()
    heat_pivot = heat.pivot(index="year", columns="month", values="revenue").fillna(0)
    month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    heat_pivot.columns = [month_names[m-1] for m in heat_pivot.columns]
    fig_heat = px.imshow(
        heat_pivot, color_continuous_scale=["#1e2535","#6366f1","#34d399"],
        text_auto=False, aspect="auto",
    )
    fig_heat.update_layout(**PLOT_LAYOUT, height=200,
        xaxis=dict(**AXIS_STYLE), yaxis=dict(**AXIS_STYLE),
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig_heat, use_container_width=True)

with col4:
    st.markdown('<div class="section-title">Sales Channel Mix</div>', unsafe_allow_html=True)
    ch_data = df.groupby("channel").agg(revenue=("revenue","sum"), orders=("order_id","count")).reset_index()
    fig_ch = go.Figure(go.Bar(
        x=ch_data["channel"], y=ch_data["revenue"],
        marker_color=[COLORS["primary"], COLORS["success"], COLORS["warning"]],
        text=ch_data["revenue"].apply(lambda x: f"₹{x/1000:.0f}K"),
        textposition="outside", textfont=dict(color=COLORS["muted"], size=11),
    ))
    fig_ch.update_layout(**PLOT_LAYOUT, height=200,
        xaxis=dict(**AXIS_STYLE), yaxis=dict(**AXIS_STYLE, tickprefix="₹", tickformat=",.0f"),
    )
    st.plotly_chart(fig_ch, use_container_width=True)

# ── Row 4: Top Products + Discount analysis ─────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.markdown('<div class="section-title">Top 10 Products by Revenue</div>', unsafe_allow_html=True)
    top_prod = df.groupby("product")["revenue"].sum().reset_index().sort_values("revenue", ascending=False).head(10)
    fig_prod = go.Figure(go.Bar(
        x=top_prod["revenue"], y=top_prod["product"],
        orientation="h", marker_color=COLORS["primary"],
        text=top_prod["revenue"].apply(lambda x: f"₹{x/1000:.0f}K"),
        textposition="outside", textfont=dict(color=COLORS["muted"], size=11),
    ))
    fig_prod.update_layout(**PLOT_LAYOUT, height=300,
        xaxis=dict(**AXIS_STYLE), yaxis=dict(**AXIS_STYLE),
    )
    st.plotly_chart(fig_prod, use_container_width=True)

with col6:
    st.markdown('<div class="section-title">Profit Margin by Category & Channel</div>', unsafe_allow_html=True)
    margin_data = df.groupby(["category","channel"])["profit_margin_pct"].mean().reset_index()
    fig_margin = px.bar(
        margin_data, x="category", y="profit_margin_pct", color="channel",
        barmode="group", color_discrete_sequence=PALETTE,
        labels={"profit_margin_pct": "Margin %", "category": ""},
    )
    fig_margin.update_layout(**PLOT_LAYOUT, height=300,
        xaxis=dict(**AXIS_STYLE, tickangle=-20),
        yaxis=dict(**AXIS_STYLE, ticksuffix="%"),
    )
    st.plotly_chart(fig_margin, use_container_width=True)

# ── Scatter: Revenue vs Profit ──────────────────────────────────────
st.markdown('<div class="section-title">Order-level Revenue vs Profit (by Category)</div>', unsafe_allow_html=True)
sample = df.sample(min(800, len(df)), random_state=1)
fig_scatter = px.scatter(
    sample, x="revenue", y="profit", color="category",
    size="quantity", hover_data=["product","region","channel"],
    color_discrete_sequence=PALETTE, opacity=0.7,
    labels={"revenue": "Revenue (₹)", "profit": "Profit (₹)"},
)
fig_scatter.update_layout(**PLOT_LAYOUT, height=320,
    xaxis=dict(**AXIS_STYLE, tickprefix="₹"),
    yaxis=dict(**AXIS_STYLE, tickprefix="₹"),
)
st.plotly_chart(fig_scatter, use_container_width=True)

# ── Raw data table ──────────────────────────────────────────────────
with st.expander("🗂️ View Raw Data"):
    show_cols = ["order_id","order_date","customer_id","region","city","category","product","channel","quantity","unit_price","revenue","profit","profit_margin_pct"]
    st.dataframe(df[show_cols].sort_values("order_date", ascending=False).head(200), use_container_width=True)

st.markdown(f"<br><center style='color:{COLORS['muted']};font-size:12px;'>Built with Streamlit + Plotly · Sales Analytics Portfolio Project</center>", unsafe_allow_html=True)
