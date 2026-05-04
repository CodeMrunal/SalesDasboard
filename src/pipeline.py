"""
pipeline.py — Data cleaning & feature engineering
Run this once before launching the dashboard.
"""

import pandas as pd
import numpy as np

def load_and_clean(path="data/sales_data.csv"):
    df = pd.read_csv(path, parse_dates=["order_date"])

    # ── Basic cleaning ──────────────────────────────────────────────
    df = df.drop_duplicates()
    df = df.dropna(subset=["order_id", "order_date", "revenue"])

    # Clamp negatives (shouldn't exist, but safety net)
    for col in ["revenue", "cost", "profit", "quantity"]:
        df[col] = df[col].clip(lower=0)

    # ── Date features ───────────────────────────────────────────────
    df["year"]       = df["order_date"].dt.year
    df["month"]      = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["quarter"]    = df["order_date"].dt.quarter
    df["quarter_label"] = "Q" + df["quarter"].astype(str) + " " + df["year"].astype(str)
    df["week"]       = df["order_date"].dt.isocalendar().week.astype(int)
    df["day_of_week"] = df["order_date"].dt.day_name()
    df["month_year"] = df["order_date"].dt.to_period("M").astype(str)

    # ── Derived KPIs ────────────────────────────────────────────────
    df["profit_margin_pct"] = (df["profit"] / df["revenue"].replace(0, np.nan) * 100).round(2)
    df["revenue_per_unit"]  = (df["revenue"] / df["quantity"].replace(0, np.nan)).round(2)

    # ── Order size bucket ───────────────────────────────────────────
    df["order_size"] = pd.cut(
        df["revenue"],
        bins=[0, 100, 500, 1500, np.inf],
        labels=["Small (<₹100)", "Medium (₹100–500)", "Large (₹500–1500)", "Enterprise (>₹1500)"]
    )

    print(f"✅ Cleaned dataset: {len(df):,} rows, {df.shape[1]} columns")
    print(f"   Date range : {df['order_date'].min().date()} → {df['order_date'].max().date()}")
    print(f"   Revenue    : ₹{df['revenue'].sum():,.0f}")
    print(f"   Avg margin : {df['profit_margin_pct'].mean():.1f}%")
    return df


def summary_stats(df):
    """Return a dict of top-level KPIs."""
    return {
        "total_revenue":   df["revenue"].sum(),
        "total_profit":    df["profit"].sum(),
        "total_orders":    len(df),
        "unique_customers":df["customer_id"].nunique(),
        "avg_order_value": df["revenue"].mean(),
        "avg_margin":      df["profit_margin_pct"].mean(),
        "top_category":    df.groupby("category")["revenue"].sum().idxmax(),
        "top_region":      df.groupby("region")["revenue"].sum().idxmax(),
    }


if __name__ == "__main__":
    df = load_and_clean()
    stats = summary_stats(df)
    print("\n📊 KPI Summary")
    for k, v in stats.items():
        if isinstance(v, float):
            print(f"   {k}: {v:,.2f}")
        else:
            print(f"   {k}: {v}")
    df.to_csv("data/sales_clean.csv", index=False)
    print("\n✅ Saved → data/sales_clean.csv")
