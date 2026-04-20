import pandas as pd
from scipy.stats import skew, kurtosis


def compute_summary(df: pd.DataFrame, col_types: dict) -> dict:
    result = {}

    if col_types["numeric"]:
        num_df = df[col_types["numeric"]]
        stats = num_df.describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95])
        stats.loc["skewness"] = num_df.apply(lambda c: skew(c.dropna()))
        stats.loc["kurtosis"] = num_df.apply(lambda c: kurtosis(c.dropna()))
        stats.loc["missing"] = num_df.isnull().sum()
        stats.loc["missing_%"] = (num_df.isnull().mean() * 100).round(2)
        result["numeric_stats"] = stats
    else:
        result["numeric_stats"] = pd.DataFrame()

    if col_types["categorical"]:
        rows = []
        for col in col_types["categorical"]:
            s = df[col]
            top = s.value_counts()
            rows.append({
                "column": col,
                "count": s.notna().sum(),
                "unique": s.nunique(),
                "top_value": top.index[0] if len(top) > 0 else None,
                "top_freq": top.iloc[0] if len(top) > 0 else 0,
                "top_freq_%": round(top.iloc[0] / len(s) * 100, 2) if len(top) > 0 else 0,
                "missing": s.isnull().sum(),
                "missing_%": round(s.isnull().mean() * 100, 2),
            })
        result["categorical_stats"] = pd.DataFrame(rows).set_index("column")
    else:
        result["categorical_stats"] = pd.DataFrame()

    if col_types["datetime"]:
        rows = []
        for col in col_types["datetime"]:
            s = df[col].dropna()
            rows.append({
                "column": col,
                "count": len(s),
                "min": s.min(),
                "max": s.max(),
                "range_days": (s.max() - s.min()).days if len(s) > 0 else None,
                "missing": df[col].isnull().sum(),
            })
        result["datetime_stats"] = pd.DataFrame(rows).set_index("column")
    else:
        result["datetime_stats"] = pd.DataFrame()

    return result
