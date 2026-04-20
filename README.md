# 📊 Data Explorer

A standalone, browser-based data exploration app. Upload a CSV or Excel file and instantly get interactive plots, summary statistics, missing value analysis, and automatic time-series detection — no setup beyond one command.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.20%2B-3F4F75?logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

| Tab | What you get |
|-----|-------------|
| **Overview** | Dataset preview · numeric stats (mean, std, percentiles, skewness, kurtosis) · categorical stats · datetime stats |
| **Distributions** | Histogram + box plot for every numeric column · value-count bar chart for every categorical column |
| **Missing Values** | Per-column missing count & % · bar chart · heatmap of the null pattern |
| **Time Series** | Interactive line chart with 1w / 1m / 3m / 6m / All zoom — auto-activates when date columns are found |

**Supported file formats:** `.csv`, `.xlsx`, `.xls`, `.xlsm`

**Smart datetime detection:** string columns that look like dates are automatically converted, including timezone-aware formats (e.g. `2024-01-15T10:30:00+00:00`).

---

## Quickstart

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/data-explorer.git
cd data-explorer

# 2. Install dependencies (one time)
pip install -r requirements.txt

# 3. Launch
streamlit run app.py
```

Your browser opens at `http://localhost:8501`. Upload a file and explore.

> **No virtual environment?** The app works fine with a plain `pip install`. If you prefer isolation, create one first:
> ```bash
> python -m venv venv && source venv/bin/activate  # Windows: venv\Scripts\activate
> pip install -r requirements.txt
> ```

---

## Project Structure

```
data_explorer/
├── app.py                  # Streamlit entry point — layout, tabs, widgets
├── requirements.txt
└── modules/
    ├── loader.py           # File ingestion, datetime detection, column classification
    ├── stats.py            # Summary statistics (numeric, categorical, datetime)
    ├── plots.py            # Plotly figure factories (histogram, bar, time series)
    └── missing.py          # Missing value summary, bar chart, heatmap
```

---

## Screenshots

### Overview — summary statistics with gradient highlighting
> Upload your file → see shape metrics, a styled numeric stats table, and categorical breakdowns instantly.

### Distributions — every column plotted automatically
> Numeric columns get a histogram with an overlaid box plot. Categorical columns get a ranked value-count bar chart (top 30 categories).

### Missing Values — heatmap of null patterns
> The heatmap samples up to 500 rows so it stays fast even on large files. Red = missing, green = present.

### Time Series — interactive zoom controls
> Pick your date column and any numeric column. Range slider + 1w / 1m / 3m / 6m / All buttons for quick navigation.

---

## Requirements

| Package | Version |
|---------|---------|
| streamlit | ≥ 1.32 |
| pandas | ≥ 2.0 |
| plotly | ≥ 5.20 |
| openpyxl | ≥ 3.1 |
| xlrd | ≥ 2.0 |
| scipy | ≥ 1.12 |
| python-dateutil | ≥ 2.9 |

Python 3.9 or newer is required.

---

## How datetime detection works

On file load, every string column is sampled (up to 200 rows) and passed through `pd.to_datetime`. If ≥ 80 % of non-null values parse successfully, the whole column is converted — including timezone-aware strings (normalized to UTC). This threshold avoids false positives on columns like product codes or IDs that start with digits.

---

## License

MIT — do whatever you like with it.
