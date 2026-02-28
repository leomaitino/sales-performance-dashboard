# 📊 Sales Performance Dashboard

An interactive sales analytics dashboard built with **Python**, **Plotly**, and **Dash** — designed to turn raw sales data into clear, actionable insights for business stakeholders.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Dash](https://img.shields.io/badge/Dash-2.17-lightblue?style=flat-square)
![Plotly](https://img.shields.io/badge/Plotly-5.22-brightgreen?style=flat-square)

---

## 🎯 Overview

This dashboard provides a comprehensive view of sales performance across regions, products, and sales representatives. It includes dynamic filtering, KPI cards, and multiple chart types — all updating in real time based on user selections.

**Use cases:** Sales teams, operations managers, and business analysts who need a fast, visual way to monitor revenue performance without digging through spreadsheets.

---

## ✨ Features

- **KPI Cards** — Total Revenue, Deals Closed, Avg. Ticket, and Conversion Rate with year-over-year comparison
- **Revenue Trend** — Monthly bar chart with 4-week moving average overlay
- **Product Mix** — Donut chart showing revenue breakdown by product line
- **Regional Performance** — Horizontal bar chart ranked by revenue
- **Rep Performance Scatter** — Conversion rate vs. revenue bubble chart per sales rep
- **Sortable Data Table** — Full rep-level breakdown with pagination
- **Interactive Filters** — Filter by Region, Product, and Year — all charts update simultaneously

---

## 🛠 Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| Dash 2.17 | Web app framework |
| Plotly 5.22 | Interactive charts |
| Pandas | Data manipulation |
| NumPy | Data generation & computation |

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/sales-dashboard.git
cd sales-dashboard
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:8050
```

---

## 📁 Project Structure

```
sales-dashboard/
│
├── app.py              # Main application — layout, data, callbacks
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 💡 Customization

This dashboard uses **generated sample data** for demonstration purposes. To connect it to real data:

1. Replace the data generation block in `app.py` with your data source (CSV, SQL, or API)
2. Adjust column names in the `filter_df()` function and chart callbacks accordingly
3. Update filters to match your data dimensions

---

## 📬 Contact

Built by a Python data visualization specialist. Available for freelance projects on Upwork.
Interested in a custom dashboard for your business? Feel free to reach out.
