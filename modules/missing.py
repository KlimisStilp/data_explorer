import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    null_counts = df.isnull().sum()
    total = len(df)
    summary = pd.DataFrame({
        "column": null_counts.index,
        "dtype": df.dtypes.astype(str).values,
        "missing_count": null_counts.values,
        "missing_%": (null_counts.values / total * 100).round(2),
        "present_count": total - null_counts.values,
    })
    return summary.query("missing_count > 0").sort_values("missing_%", ascending=False).reset_index(drop=True)


def missing_bar(df: pd.DataFrame) -> go.Figure:
    summary = missing_summary(df)
    if summary.empty:
        return None
    fig = px.bar(
        summary,
        x="column",
        y="missing_%",
        text="missing_%",
        title="Missing Values by Column (%)",
        template="plotly_white",
        color="missing_%",
        color_continuous_scale="Reds",
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(coloraxis_showscale=False, title_font_size=14)
    return fig


def missing_heatmap(df: pd.DataFrame, max_rows: int = 500) -> go.Figure:
    cols_with_nulls = df.columns[df.isnull().any()].tolist()
    if not cols_with_nulls:
        return None

    sample = df[cols_with_nulls]
    if len(sample) > max_rows:
        sample = sample.sample(max_rows, random_state=42)

    null_matrix = sample.isnull().astype(int)
    fig = px.imshow(
        null_matrix.T,
        color_continuous_scale=["#e8f5e9", "#c62828"],
        labels={"color": "Missing", "x": "Row index", "y": "Column"},
        title=f"Missing Value Pattern ({len(sample)} rows sampled)",
        aspect="auto",
        template="plotly_white",
    )
    fig.update_coloraxes(showscale=False)
    fig.update_layout(title_font_size=14)
    return fig
