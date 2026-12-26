import dash
import dash_mantine_components as dmc
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html
from dash.exceptions import PreventUpdate
from plotly.subplots import make_subplots

from camera_traps.api.components import create_card, create_title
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
                dmc.Grid(
                    gutter="md",
                    children=[
                        dmc.GridCol(
                            span={"base": 12, "lg": 5},
                            children=dmc.Paper(
                                withBorder=True,
                                radius="md",
                                p="md",
                                children=dmc.Stack(
                                    gap="xs",
                                    children=[
                                        create_title(
                                            title="Power flow diagram",
                                            info="Latest reading from the solar charger: solar power, battery status and load current.",
                                        ),
                                        dcc.Loading(
                                            color="var(--primary)",
                                            type="circle",
                                            children=html.Div(
                                                style={"height": "45vh", "width": "100%", "containerType": "size"},
                                                children=html.Div(
                                                    style={
                                                        "position": "relative",
                                                        "aspectRatio": "830 / 520",
                                                        "width": "min(100cqw, calc(100cqh * 830 / 520))",
                                                        "margin": "0 auto",
                                                    },
                                                    children=[
                                                        html.Div(
                                                            style={
                                                                "position": "absolute",
                                                                "left": "21.33%",
                                                                "top": "40.96%",
                                                                "width": 2,
                                                                "height": "31.54%",
                                                                "background": "#868e96",
                                                            }
                                                        ),
                                                        html.Div(
                                                            style={
                                                                "position": "absolute",
                                                                "left": "21.33%",
                                                                "top": "72.31%",
                                                                "width": "20.24%",
                                                                "height": 2,
                                                                "background": "#868e96",
                                                            }
                                                        ),
                                                        html.Div(
                                                            style={
                                                                "position": "absolute",
                                                                "left": "65.66%",
                                                                "top": "72.31%",
                                                                "width": "15.06%",
                                                                "height": 2,
                                                                "background": "#868e96",
                                                            }
                                                        ),
                                                        html.Div(
                                                            style={
                                                                "position": "absolute",
                                                                "left": "80.60%",
                                                                "top": "48.08%",
                                                                "width": 2,
                                                                "height": "24.42%",
                                                                "background": "#868e96",
                                                            }
                                                        ),
                                                        html.Img(
                                                            src="/assets/solar.png",
                                                            style={
                                                                "position": "absolute",
                                                                "left": "11.69%",
                                                                "top": "13.08%",
                                                                "width": "21.08%",
                                                                "height": "25.96%",
                                                                "objectFit": "contain",
                                                            },
                                                        ),
                                                        html.Img(
                                                            src="/assets/battery.png",
                                                            style={
                                                                "position": "absolute",
                                                                "left": "42.77%",
                                                                "top": "59.04%",
                                                                "width": "22.29%",
                                                                "height": "22.96%",
                                                                "objectFit": "contain",
                                                            },
                                                        ),
                                                        html.Img(
                                                            src="/assets/icon.png",
                                                            style={
                                                                "position": "absolute",
                                                                "left": "71.45%",
                                                                "top": "30.19%",
                                                                "width": "18.07%",
                                                                "height": "16.35%",
                                                                "objectFit": "contain",
                                                            },
                                                        ),
                                                        html.Div(
                                                            dmc.Text(
                                                                children="--",
                                                                id="bubble-a",
                                                                fw=600,
                                                                ta="center",
                                                                size="sm",
                                                            ),
                                                            style={
                                                                "position": "absolute",
                                                                "left": "7.37%",
                                                                "top": "48.08%",
                                                                "width": "14.46%",
                                                                "height": "23.08%",
                                                                "display": "flex",
                                                                "alignItems": "center",
                                                                "justifyContent": "center",
                                                            },
                                                        ),
                                                        html.Div(
                                                            dmc.Text(
                                                                children="--",
                                                                id="bubble-b",
                                                                fw=600,
                                                                ta="center",
                                                                size="sm",
                                                            ),
                                                            style={
                                                                "position": "absolute",
                                                                "left": "47.23%",
                                                                "top": "33.08%",
                                                                "width": "14.46%",
                                                                "height": "23.08%",
                                                                "display": "flex",
                                                                "alignItems": "center",
                                                                "justifyContent": "center",
                                                            },
                                                        ),
                                                        html.Div(
                                                            dmc.Text(
                                                                children="--",
                                                                id="bubble-c",
                                                                fw=600,
                                                                ta="center",
                                                                size="sm",
                                                            ),
                                                            style={
                                                                "position": "absolute",
                                                                "left": "74.34%",
                                                                "top": "10.04%",
                                                                "width": "14.70%",
                                                                "height": "23.46%",
                                                                "display": "flex",
                                                                "alignItems": "center",
                                                                "justifyContent": "center",
                                                            },
                                                        ),
                                                        dmc.Text(
                                                            children="--",
                                                            id="system-info",
                                                            size="xs",
                                                            c="dimmed",
                                                            ta="center",
                                                            style={
                                                                "position": "absolute",
                                                                "left": "30%",
                                                                "top": "90%",
                                                                "width": "47.8%",
                                                            },
                                                        ),
                                                    ],
                                                ),
                                            ),
                                        ),
                                    ],
                                ),
                            ),
                        ),
                        dmc.GridCol(
                            span={"base": 12, "lg": 7},
                            children=dmc.Paper(
                                withBorder=True,
                                radius="md",
                                p="md",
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
                                                style={"height": "45vh", "width": "100%"},
                                            ),
                                        ),
                                    ],
                                ),
                            ),
                        ),
                    ],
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
                customdata=df_site[["state", "temperature"]],
                hovertemplate=f"<b>Site {site}</b> · Battery: <b>%{{y:.2f}} V</b> (%{{customdata[0]}}; %{{customdata[1]}} °C)<extra></extra>",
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
    fig.update_yaxes(title_text="Battery Voltage (V)", range=[12.5, 14.5], row=1, col=1)
    fig.update_yaxes(title_text="Solar Power (W)", rangemode="tozero", row=2, col=1)
    fig.update_xaxes(title_text="Datetime", row=2, col=1)
    fig.update_layout(
        template="mantine_dark" if theme == "dark" else "mantine_light",
        hoverlabel=dict(
            bgcolor="rgba(37, 38, 43, 0.95)" if theme == "dark" else "rgba(255, 255, 255, 0.95)",
            bordercolor="#373A40" if theme == "dark" else "#dee2e6",
            font=dict(color="#C1C2C5" if theme == "dark" else "#212529"),
        ),
        hoverdistance=1,
        legend=dict(title_text="Site"),
        hovermode="x unified",
        hoversubplots="axis",
        margin=dict(l=20, r=20, t=20, b=20),
        autosize=True,
    )

    return fig


@callback(
    Output("bubble-a", "children"),
    Output("bubble-b", "children"),
    Output("bubble-c", "children"),
    Output("system-info", "children"),  # <-- aggiungi
    Input("date-range-picker", "value"),
    Input("site-filter", "value"),
    Input("hour-range-slider", "value"),
)
def update_system_overview(date_range: list[str | None], sites: list[str], hour_range: list[int]):
    """Display the latest solar power, battery status and load current"""

    if not date_range[0] or not date_range[1]:
        raise PreventUpdate

    if len(sites) != 1:
        return "--", "--", "--", "Select a specific site"

    # Retrieve data.
    params = {
        "start_date": date_range[0],
        "end_date": date_range[1],
        "sites": sites,
        "start_hour": hour_range[0],
        "end_hour": hour_range[1],
    }
    df_victron = db.run_sql_file("telemetry/get_victron.sql", parameters=params)

    if df_victron.empty:
        return "--", "--", "--", "--"

    df_victron["recorded_at"] = pd.to_datetime(df_victron["recorded_at"]).dt.tz_localize(None)

    # Latest reading per site.
    df_latest = df_victron.sort_values("recorded_at").tail(1)

    solar_w = df_latest["solar_w"].iloc[0]
    battery_v = df_latest["battery_v"].iloc[0]
    battery_a = df_latest["battery_a"].iloc[0]
    state = df_latest["state"].iloc[0]
    load_a = df_latest["load_a"].iloc[0]
    temperature = df_latest["temperature"].iloc[0]
    site_label = df_latest["site"].iloc[0]
    last_update = df_latest["recorded_at"].iloc[0]

    return (
        f"{solar_w:.0f} W",
        [f"{battery_v:.2f} V", html.Br(), f"{battery_a:+.1f} A", html.Br(), f"{temperature} °C", html.Br(), state],
        f"{load_a:.1f} A",
        f"Site: {site_label} - Last update: {last_update}",
    )
