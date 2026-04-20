import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def histogram(df: pd.DataFrame, col: str) -> go.Figure:
    n_unique = df[col].nunique()
    nbins = min(50, max(10, n_unique))
    fig = px.histogram(
        df,
        x=col,
        nbins=nbins,
        marginal="box",
        title=f"Distribution: {col}",
        template="plotly_white",
    )
    fig.update_layout(bargap=0.05, title_font_size=14)
    return fig


def bar_chart(df: pd.DataFrame, col: str, max_categories: int = 30) -> go.Figure:
    counts = df[col].value_counts().head(max_categories).reset_index()
    counts.columns = ["value", "count"]
    total = len(df[col].dropna())
    counts["pct"] = (counts["count"] / total * 100).round(1)
    fig = px.bar(
        counts,
        x="value",
        y="count",
        text=counts["pct"].astype(str) + "%",
        title=f"Value Counts: {col}" + (f" (top {max_categories})" if df[col].nunique() > max_categories else ""),
        template="plotly_white",
    )
    fig.update_traces(textposition="outside")
    fig.update_xaxes(tickangle=45, type="category")
    fig.update_layout(title_font_size=14)
    return fig


def time_series_plot(df: pd.DataFrame, date_col: str, value_col: str) -> go.Figure:
    plot_df = df[[date_col, value_col]].dropna().sort_values(date_col)
    fig = px.line(
        plot_df,
        x=date_col,
        y=value_col,
        title=f"{value_col} over time ({date_col})",
        template="plotly_white",
    )
    fig.update_xaxes(
        rangeslider_visible=True,
        rangeselector=dict(
            buttons=[
                dict(count=7, label="1w", step="day", stepmode="backward"),
                dict(count=1, label="1m", step="month", stepmode="backward"),
                dict(count=3, label="3m", step="month", stepmode="backward"),
                dict(count=6, label="6m", step="month", stepmode="backward"),
                dict(step="all", label="All"),
            ]
        ),
    )
    fig.update_layout(title_font_size=14)
    return fig


def datetime_distribution(df: pd.DataFrame, col: str) -> go.Figure:
    s = df[col].dropna()
    fig = px.histogram(
        x=s,
        title=f"Datetime Distribution: {col}",
        template="plotly_white",
        nbins=50,
    )
    fig.update_layout(xaxis_title=col, yaxis_title="Count", title_font_size=14)
    return fig
