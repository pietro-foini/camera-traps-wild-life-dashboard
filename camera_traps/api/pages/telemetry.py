import dash
import dash_mantine_components as dmc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc
from dash.exceptions import PreventUpdate
from plotly.subplots import make_subplots

from camera_traps.api.components import create_title
from camera_traps.api.config import GRAPH_CONFIG, PALETTE
from camera_traps.db.config import db

dash.register_page(__name__, path="/telemetry", title="Telemetry", order=3)


layout = dmc.Container(
    fluid=True,
    p="md",
    children=[
        dmc.Stack(
            gap="md",
            children=[
                dmc.Paper(
                    withBorder=True,
                    radius="md",
                    p="md",
                    style={"height": "50vh"},
                    children=dmc.Stack(
                        gap="xs",
                        children=[
                            create_title(
                                title="Battery voltage and solar power",
                                info="Synchronized trend of battery voltage (top) and solar generation (bottom) per site.",
                            ),
                            dcc.Loading(
                                color="var(--primary)",
                                type="circle",
                                children=dcc.Graph(
                                    id="battery-solar-chart",
                                    config=GRAPH_CONFIG,
                                    style={"height": "43vh", "width": "100%"},
                                ),
                            ),
                        ],
                    ),
                ),
            ],
        )
    ],
)


@callback(
    Output("battery-solar-chart", "figure"),
    Input("theme-radio", "value"),
    Input("date-range-picker", "value"),
    Input("site-filter", "value"),
    Input("hour-range-slider", "value"),
)
def update_battery_solar(theme: str, date_range: list[str | None], sites: list[str], hour_range: list[int]):
    """Display synchronized stacked subplots for battery voltage and solar power"""

    if not date_range[0] or not date_range[1]:
        raise PreventUpdate

    # Retrieve data.
    params = {
        "start_date": date_range[0],
        "end_date": date_range[1],
        "sites": sites if sites else None,
        "start_hour": hour_range[0],
        "end_hour": hour_range[1],
    }
    df_victron = db.run_sql_file("telemetry/get_victron.sql", parameters=params)
    df_victron["recorded_at"] = pd.to_datetime(df_victron["recorded_at"]).dt.tz_localize(None)

    # Create figure.
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.15,
        row_heights=[0.58, 0.42],
    )

    for idx, (site, df_site) in enumerate(df_victron.groupby("site")):
        color = PALETTE[idx % len(PALETTE)]
        fig.add_trace(
            go.Scatter(
                x=df_site["recorded_at"],
                y=df_site["battery_v"],
                name=str(site),
                legendgroup=str(site),
                mode="lines+markers",
                line=dict(color=color),
                customdata=df_site[["state"]],
                hovertemplate=f"<b>Site {site}</b> · Voltage: <b>%{{y:.2f}} V</b> (%{{customdata[0]}})<extra></extra>",
            ),
            row=1,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df_site["recorded_at"],
                y=df_site["solar_w"],
                name=str(site),
                legendgroup=str(site),
                showlegend=False,
                fill="tozeroy",
                opacity=0.85,
                mode="lines+markers",
                line=dict(color=color),
                customdata=df_site[["battery_a"]],
                hovertemplate=f"<b>Site {site}</b> · Solar: <b>%{{y:.0f}} W</b> (%{{customdata[0]:.1f}} A)<extra></extra>",
            ),
            row=2,
            col=1,
        )

    fig.update_traces(xaxis="x2")
    fig.add_shape(
        type="line",
        xref="paper",
        x0=0,
        x1=1,
        yref="y",
        y0=12.8,
        y1=12.8,
        line=dict(color="#FA5252", width=1.5, dash="dash"),
        opacity=0.8,
    )
    fig.update_yaxes(title_text="Voltage (V)", range=[12.5, 14.5], row=1, col=1)
    fig.update_yaxes(title_text="Power (W)", rangemode="tozero", row=2, col=1)
    fig.update_xaxes(title_text="Datetime", row=2, col=1)
    fig.update_layout(
        template="mantine_dark" if theme == "dark" else "mantine_light",
        legend=dict(title_text="Site"),
        hovermode="x unified",
        hoversubplots="axis",
        margin=dict(l=20, r=20, t=20, b=20),
        autosize=True,
    )

    return fig
