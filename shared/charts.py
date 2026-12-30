import base64
import pandas as pd
import plotly.graph_objects as go

from shared.translations import t


def create_empty_time_series_plot(parameter, lat, lon):
    """Create an empty time series plot with a message to click on the map"""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],
            mode="lines+markers",
            line=dict(color="#000000", width=3.5),
            marker=dict(size=8, color="#000000"),
        )
    )
    fig.add_annotation(
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        text=t("click_to_view"),
        showarrow=False,
        font=dict(size=16, color="#ffffff"),
        align="center",
    )
    fig.update_layout(
        title=dict(
            text=t("time_series_title", parameter=t(parameter), lat=f"{lat:.4f}", lon=f"{lon:.4f}"),
            font=dict(color="#ffffff"),
            y=0.92,
            x=0.02,
            xanchor="left"
        ),
        xaxis=dict(
            title=dict(text=t("date"), font=dict(color="#ffffff")),
            tickmode="array",
            tickvals=[],
            ticktext=[],
            tickangle=45,
            showgrid=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff"),
        ),
        yaxis=dict(
            title=dict(text=t(parameter), font=dict(color="#ffffff")),
            showgrid=True,
            zeroline=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff"),
        ),
        paper_bgcolor="#0061ff",
        plot_bgcolor="#0061ff",
        height=350,
        margin=dict(t=50, b=80, l=50, r=50),
    )
    return fig


def create_time_series_plot(time_series_data, parameter, lat, lon, csv_data=None, filename=None):
    """Create time series plot with optional download button as annotation"""
    df = pd.DataFrame(time_series_data)
    if df.empty:
        return create_empty_time_series_plot(parameter, lat, lon)
    df = df.sort_values("date")
    months = [d.strftime("%Y-%m") for d in df["date"]]
    x_numeric = list(range(len(months)))
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x_numeric,
            y=df["value"].tolist(),
            mode="lines+markers",
            line=dict(color="#000000", width=3.5),
            marker=dict(size=8, color="#000000"),
            hovertemplate="%{text}: %{y:.2f}<extra></extra>",
            text=months,
        )
    )

    fig.update_layout(
        title=dict(
            text=t("time_series_title", parameter=t(parameter), lat=f"{lat:.4f}", lon=f"{lon:.4f}"),
            font=dict(color="#ffffff"),
            y=0.92,
            x=0.02,
            xanchor="left"
        ),
        xaxis=dict(
            title=dict(text=t("date"), font=dict(color="#ffffff")),
            tickmode="array",
            tickvals=x_numeric,
            ticktext=months,
            tickangle=45,
            showgrid=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff", weight="bold"),
        ),
        yaxis=dict(
            title=dict(text=t(parameter), font=dict(color="#ffffff")),
            showgrid=True,
            zeroline=True,
            gridcolor="rgba(255,255,255,0.2)",
            tickfont=dict(color="#ffffff", weight="bold"),
        ),
        paper_bgcolor="#0061ff",
        plot_bgcolor="#0061ff",
        height=350,
        margin=dict(t=50, b=80, l=50, r=50),
    )
    return fig


def to_csv_bytes(rows, value_col="value"):
    df = pd.DataFrame(rows)
    if not df.empty:
        df["date"] = df["date"].dt.strftime("%Y-%m")
    return df.to_csv(index=False).encode("utf-8")


def create_regional_summary_plot(summary_data, parameter, csv_data=None, filename=None, button_text="📥 Download as CSV"):
    """Create a dual-axis bar chart with a moving average trend line."""
    df = pd.DataFrame(summary_data)
    if df.empty:
        fig = go.Figure()
        fig.update_layout(
            title=t("no_data_location"),
            xaxis_title=t("date"),
            yaxis_title=t(parameter),
            height=300,
        )
        return fig

    df = df.sort_values("date")
    months_lbl = [d.strftime("%Y-%m") for d in df["date"]]
    df["trend"] = df["mean"].rolling(window=12, min_periods=1).mean()

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=months_lbl,
            y=df["mean"],
            name=t(parameter),
            marker=dict(
                color="#cbff49",
                line=dict(width=0)
            ),
            opacity=0.9,
        )
    )

    fig.add_trace(
        go.Scatter(
            x=months_lbl,
            y=df["trend"],
            name="12-Month Trend",
            mode="lines",
            line=dict(color="#000000", width=3.5),
            yaxis="y2"
        )
    )

    fig.update_layout(
        title=None,
        template="plotly_white",
        height=350,
        margin=dict(t=80, b=60, l=60, r=60),
        paper_bgcolor="#0061ff",
        plot_bgcolor="#0061ff",
        yaxis=dict(
            title=dict(text=f"Mean {t(parameter)}", font=dict(weight="bold", color="#ffffff")),
            showgrid=True,
            gridcolor="rgba(255,255,255,0.2)",
            zeroline=False,
            tickfont=dict(weight="bold", color="#ffffff")
        ),
        yaxis2=dict(
            title=dict(text="Trend", font=dict(weight="bold", color="#ffffff")),
            overlaying="y",
            side="right",
            showgrid=False,
            zeroline=False,
            tickfont=dict(weight="bold", color="#ffffff")
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.05,
            xanchor="center",
            x=0.5,
            font=dict(color="#ffffff", weight="bold"),
            bgcolor="rgba(0,0,0,0)"
        ),
        xaxis=dict(
            tickangle=45,
            showgrid=False,
            tickfont=dict(weight="bold", color="#ffffff")
        )
    )
    return fig
