# 📊 Sales Performance Dashboard

A full-stack data analytics portfolio project built with Python, Pandas, and Streamlit.

## 🗂️ Project Structure
```
sales_dashboard/
├── data/
│   ├── generate_data.py     ← Creates synthetic sales dataset
│   └── sales_clean.csv      ← Generated after running pipeline
├── src/
│   ├── pipeline.py          ← Data cleaning & feature engineering
│   └── app.py               ← Streamlit dashboard
├── requirements.txt
└── README.md
```

## 🚀 Setup & Run

### 1. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate the dataset
```bash
cd data
python generate_data.py
cd ..
```

### 4. Run the data pipeline
```bash
python src/pipeline.py
```

### 5. Launch the dashboard
```bash
cd src
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 📈 Features
- **KPI Cards** — Revenue, Profit, Orders, AOV, Margin
- **Revenue & Profit Trend** — Monthly line chart with fill
- **Category Breakdown** — Horizontal bar chart
- **Regional Distribution** — Donut chart
- **Heatmap** — Month × Year revenue intensity
- **Channel Mix** — Bar chart by sales channel
- **Top Products** — Top 10 by revenue
- **Margin Analysis** — Category × Channel grouped bars
- **Scatter Plot** — Order-level revenue vs profit
- **Raw Data Table** — Filterable, sortable

## 🎛️ Sidebar Filters
All charts respond to: Year, Region, Category, Channel filters.

## 🛠️ Tech Stack
| Tool | Purpose |
|------|---------|
| Python | Core language |
| Pandas | Data manipulation |
| NumPy | Numerical ops |
| Plotly | Interactive charts |
| Streamlit | Web dashboard framework |

## 📌 Next Steps (Enhancements)
- Connect to a real MySQL/PostgreSQL database
- Add date range picker filter
- Export filtered data to Excel
- Add forecasting with Prophet or ARIMA
- Deploy to Streamlit Cloud (free)

---
*Portfolio project — Data Analytics Domain*
