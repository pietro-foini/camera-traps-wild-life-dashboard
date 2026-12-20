from datetime import datetime, timedelta

import dash_mantine_components as dmc
import plotly.io as pio
from dash import Dash, Input, Output, State, callback, ctx, dcc, no_update, page_container, page_registry
from dash_iconify import DashIconify
from flask import session

from camera_traps.api.server import server
from camera_traps.data import Classes
from camera_traps.db.config import db

dmc.add_figure_templates(default="mantine_light")

for template_name in ["mantine_light", "mantine_dark"]:
    pio.templates[template_name].layout.update(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(gridcolor="rgba(0,0,0,0)"),
        yaxis=dict(gridcolor="rgba(200, 200, 200, 0.2)"),
        colorway=["#2E6F40", "#E07A5F", "#3D5A80", "#F2CC8F", "#81559B"],
    )

app = Dash(
    __name__,
    server=server,
    use_pages=True,
    pages_folder="pages",
    assets_folder="assets",
    external_stylesheets=dmc.styles.ALL,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
app.title = "Dashboard"


def nav_links(**kwargs):
    """Navigation links for every page except the welcome page"""

    return [
        dmc.NavLink(
            label=page["name"],
            href=page["relative_path"],
            active="exact",
            **kwargs,
        )
        for page in page_registry.values()
        if page["path"] != "/"
    ]


app.layout = dmc.MantineProvider(
    id="mantine-provider",
    forceColorScheme="light",
    theme={
        "colors": {
            "palette": [
                "#eaf4ed",
                "#cbe4d2",
                "#a9d3b5",
                "#85c196",
                "#66b27c",
                "#489860",
                "#2E6F40",
                "#255a34",
                "#1c4527",
                "#122f1a",
            ]
        },
        "primaryColor": "palette",
        "defaultRadius": "md",
    },
    children=[
        dcc.Store(id="session-user-store", storage_type="session"),
        dmc.Drawer(
            id="mobile-menu",
            opened=False,
            size="75%",
            title="Menu",
            hiddenFrom="md",
            children=[
                *nav_links(),
                dmc.Divider(my="md"),
                dmc.Text(children="Appearance", size="sm", fw=600, mb="xs"),
                dmc.RadioGroup(
                    id="theme-radio-mobile",
                    value="light",
                    children=dmc.Group(
                        gap="md",
                        children=[dmc.Radio(label="Light", value="light"), dmc.Radio(label="Dark", value="dark")],
                    ),
                ),
                dmc.Text(children="Language", size="sm", fw=600, mt="md", mb="xs"),
                dmc.Select(
                    id="language-select-mobile",
                    data=[{"value": "en", "label": "English"}],
                    value="en",
                    allowDeselect=False,
                ),
            ],
        ),
        dmc.AppShell(
            header={"height": 60},
            padding=0,
            children=[
                dmc.AppShellHeader(
                    bg="palette.6",
                    px={"base": "xs", "md": "md"},
                    style={"borderBottom": "none"},
                    children=[
                        dmc.Group(
                            justify="space-between",
                            align="center",
                            wrap="nowrap",
                            h="100%",
                            children=[
                                dmc.Group(
                                    gap="xs",
                                    wrap="nowrap",
                                    children=[
                                        dmc.ActionIcon(
                                            id="burger-btn",
                                            variant="transparent",
                                            hiddenFrom="md",
                                            size="lg",
                                            children=dmc.Burger(id="burger", opened=False, color="white", size="sm"),
                                        ),
                                        dcc.Link(
                                            href="/",
                                            style={"textDecoration": "none"},
                                            children=dmc.Group(
                                                gap="xs",
                                                mr="md",
                                                children=[
                                                    dmc.Text(children="Dashboard", fw=700, size="lg", c="white"),
                                                ],
                                            ),
                                        ),
                                        dmc.Group(
                                            visibleFrom="md",
                                            gap="xs",
                                            children=nav_links(
                                                className="nav-header-link",
                                                w="auto",
                                                px="sm",
                                                py="xs",
                                                c="white",
                                                style={"borderRadius": "6px"},
                                            ),
                                        ),
                                    ],
                                ),
                                dmc.Group(
                                    gap="lg",
                                    align="center",
                                    wrap="nowrap",
                                    children=[
                                        dmc.Group(
                                            visibleFrom="md",
                                            gap="xs",
                                            align="center",
                                            children=[
                                                dmc.Text(children="Appearance", size="sm", fw=600, c="white"),
                                                dmc.RadioGroup(
                                                    id="theme-radio",
                                                    value="light",
                                                    size="sm",
                                                    children=dmc.Group(
                                                        gap="sm",
                                                        children=[
                                                            dmc.Radio(
                                                                label="Light",
                                                                value="light",
                                                                color="palette.8",
                                                                styles={
                                                                    "label": {"color": "white", "paddingLeft": "6px"}
                                                                },
                                                            ),
                                                            dmc.Radio(
                                                                label="Dark",
                                                                value="dark",
                                                                color="palette.8",
                                                                styles={
                                                                    "label": {"color": "white", "paddingLeft": "6px"}
                                                                },
                                                            ),
                                                        ],
                                                    ),
                                                ),
                                            ],
                                        ),
                                        dmc.Group(
                                            visibleFrom="md",
                                            gap="xs",
                                            align="center",
                                            children=[
                                                dmc.Text(children="Language", size="sm", fw=600, c="white"),
                                                dmc.Select(
                                                    id="language-select",
                                                    data=[
                                                        {"value": "en", "label": "English"},
                                                    ],
                                                    value="en",
                                                    w=120,
                                                    size="xs",
                                                    allowDeselect=False,
                                                ),
                                            ],
                                        ),
                                        dmc.Tooltip(
                                            dmc.Avatar(radius="xl", color="white"),
                                            id="user-tooltip",
                                            position="bottom",
                                            label="Guest",
                                        ),
                                    ],
                                ),
                            ],
                        )
                    ],
                ),
                dmc.AppShellMain(
                    children=[
                        dmc.Paper(
                            id="filters-bar",
                            px={"base": "xs", "md": "md"},
                            py="sm",
                            radius=0,
                            style={"borderBottom": "1px solid var(--mantine-color-default-border)"},
                            children=[
                                dmc.Group(
                                    gap="sm",
                                    align="center",
                                    children=[
                                        dmc.ActionIcon(
                                            id="toggle-filters-btn",
                                            variant="outline",
                                            color="palette",
                                            size="lg",
                                            radius="sm",
                                            children=DashIconify(icon="lucide:sliders-horizontal", width=20),
                                        ),
                                        dmc.Text(children="Filters", fw=500, size="sm"),
                                    ],
                                ),
                                dmc.Collapse(
                                    id="filters-collapse",
                                    opened=True,
                                    children=[
                                        dmc.SimpleGrid(
                                            cols={"base": 1, "sm": 2, "md": 5},
                                            spacing="xs",
                                            pt="md",
                                            pb="xs",
                                            px={"base": 0, "md": "md"},
                                            children=[
                                                dmc.DatePickerInput(
                                                    id="date-range-picker",
                                                    label="Date Range",
                                                    type="range",
                                                ),
                                                dmc.MultiSelect(
                                                    id="site-filter",
                                                    value=[],
                                                    label="Site",
                                                    placeholder="All",
                                                    data=[
                                                        {"value": row["site"], "label": str(row["site"])}
                                                        for _, row in db.run_sql_file("get_sites.sql").iterrows()
                                                    ],
                                                    clearable=True,
                                                ),
                                                dmc.MultiSelect(
                                                    id="class-filter",
                                                    value=[],
                                                    label="Class",
                                                    placeholder="All",
                                                    data=[c.value for c in Classes],
                                                    clearable=True,
                                                ),
                                                dmc.Stack(
                                                    gap=6,
                                                    children=[
                                                        dmc.Group(
                                                            justify="space-between",
                                                            children=[
                                                                dmc.Text(children="Time Range", size="sm", fw=500),
                                                                dmc.Group(
                                                                    gap=4,
                                                                    children=[
                                                                        dmc.ActionIcon(
                                                                            DashIconify(
                                                                                icon="lucide:sunrise", width=14
                                                                            ),
                                                                            id="btn-dawn",
                                                                            variant="subtle",
                                                                            color="palette",
                                                                            size="sm",
                                                                        ),
                                                                        dmc.ActionIcon(
                                                                            DashIconify(icon="lucide:sun", width=14),
                                                                            id="btn-day",
                                                                            variant="subtle",
                                                                            color="palette",
                                                                            size="sm",
                                                                        ),
                                                                        dmc.ActionIcon(
                                                                            DashIconify(icon="lucide:moon", width=14),
                                                                            id="btn-night",
                                                                            variant="subtle",
                                                                            color="palette",
                                                                            size="sm",
                                                                        ),
                                                                        dmc.Badge(
                                                                            id="hour-range-label",
                                                                            children="00:00 - 24:00",
                                                                            color="palette",
                                                                            size="sm",
                                                                        ),
                                                                    ],
                                                                ),
                                                            ],
                                                        ),
                                                        dmc.RangeSlider(
                                                            id="hour-range-slider",
                                                            min=0,
                                                            max=24,
                                                            step=1,
                                                            value=[0, 24],
                                                            minRange=1,
                                                            color="palette",
                                                            marks=[
                                                                {"value": 0, "label": "00"},
                                                                {"value": 6, "label": "06"},
                                                                {"value": 12, "label": "12"},
                                                                {"value": 18, "label": "18"},
                                                                {"value": 24, "label": "24"},
                                                            ],
                                                            mb="sm",
                                                        ),
                                                    ],
                                                ),
                                                dmc.Group(
                                                    justify="flex-end",
                                                    align="flex-end",
                                                    children=[
                                                        dmc.Button(
                                                            children="Reset",
                                                            id="reset-filters-btn",
                                                            variant="outline",
                                                        )
                                                    ],
                                                ),
                                            ],
                                        )
                                    ],
                                ),
                            ],
                        ),
                        dmc.Box(
                            page_container,
                            style={"position": "relative", "zIndex": 1},
                        ),
                    ]
                ),
            ],
        ),
    ],
)


@callback(
    Output("session-user-store", "data"),
    Output("filters-bar", "display"),
    Input("_pages_location", "pathname"),
)
def store_user_session(pathname: str):
    """Read session user data and hide filters on welcome page"""

    user = session.get("user", {})
    user_data = {
        "email": user.get("email", ""),
        "name": user.get("name", "User"),
    }

    return user_data, "none" if pathname == "/" else "block"


@callback(
    Output("mobile-menu", "opened"),
    Output("burger", "opened"),
    Input("burger-btn", "n_clicks"),
    State("mobile-menu", "opened"),
    prevent_initial_call=True,
)
def toggle_mobile_menu(n_clicks: int, is_open: bool):
    """Open or close the mobile menu"""

    return not is_open, not is_open


@callback(
    Output("mobile-menu", "opened", allow_duplicate=True),
    Output("burger", "opened", allow_duplicate=True),
    Input("_pages_location", "pathname"),
    prevent_initial_call=True,
)
def close_mobile_menu(pathname: str):
    """Close the mobile menu after navigating"""

    return False, False


@callback(
    Output("filters-collapse", "opened"),
    Input("toggle-filters-btn", "n_clicks"),
    State("filters-collapse", "opened"),
    prevent_initial_call=True,
)
def toggle_filters(n_clicks: int, is_open: bool):
    """Open or close filters header"""

    return not is_open


@callback(
    Output("theme-radio", "value"),
    Input("theme-radio-mobile", "value"),
    prevent_initial_call=True,
)
def sync_mobile_theme(theme_value: str):
    """Mobile theme selector drives the main one"""

    return theme_value


@callback(
    Output("mantine-provider", "forceColorScheme"),
    Input("theme-radio", "value"),
    prevent_initial_call=True,
)
def switch_theme(theme_value: str):
    """Change the theme colorscheme"""

    return theme_value


@callback(
    Output("user-tooltip", "label"),
    Input("session-user-store", "data"),
)
def update_header_user(user_data: dict[str, str]):
    """Update the user tooltip"""

    return user_data.get("name", "Guest")


@callback(
    Output("hour-range-slider", "value", allow_duplicate=True),
    Input("btn-dawn", "n_clicks"),
    Input("btn-day", "n_clicks"),
    Input("btn-night", "n_clicks"),
    prevent_initial_call=True,
)
def set_preset_hours(dawn, day, night):
    """Set preset hours"""

    if ctx.triggered_id == "btn-dawn":
        return [0, 6]
    if ctx.triggered_id == "btn-day":
        return [6, 20]
    if ctx.triggered_id == "btn-night":
        return [20, 24]

    return no_update


@callback(
    Output("date-range-picker", "value"),
    Output("site-filter", "value"),
    Output("class-filter", "value"),
    Output("hour-range-slider", "value"),
    Input("reset-filters-btn", "n_clicks"),
)
def reset_filters(n_clicks: int):
    """Reset filters to default values"""

    return [datetime.now().date() - timedelta(days=7), datetime.now().date()], [], [], [0, 24]
