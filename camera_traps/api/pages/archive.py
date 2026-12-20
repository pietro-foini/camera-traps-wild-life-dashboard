from pathlib import Path

import dash
import dash_ag_grid as dag
import dash_mantine_components as dmc
from dash import Input, Output, State, callback, dcc, html
from dash.exceptions import PreventUpdate

from camera_traps.data import Classes
from camera_traps.db.config import db
from camera_traps.settings import S

dash.register_page(__name__, path="/archive", title="Archive", order=2)


layout = dmc.Container(
    fluid=True,
    p="md",
    children=[
        dmc.Grid(
            gutter="md",
            children=[
                dmc.GridCol(
                    span={"base": 12, "lg": 5},
                    children=dcc.Loading(
                        color="var(--primary)",
                        type="circle",
                        children=dag.AgGrid(
                            id="prediction-table",
                            rowData=[],
                            columnDefs=[
                                {
                                    "field": "filename",
                                    "headerName": "File",
                                    "headerTooltip": "Video file name",
                                    "tooltipField": "filename",
                                },
                                {
                                    "field": "site",
                                    "headerName": "Site",
                                    "headerTooltip": "Site where the camera trap is located",
                                },
                                {
                                    "field": "trackers",
                                    "headerName": "N° Tracks",
                                    "headerTooltip": "Number of distinct tracked individuals in the video",
                                },
                                {
                                    "field": "species",
                                    "headerName": "N° Species",
                                    "headerTooltip": "Number of distinct species detected in the video",
                                },
                                {
                                    "field": "labels",
                                    "headerName": "Species",
                                    "headerTooltip": "List of species identified by the model",
                                },
                                {
                                    "field": "date",
                                    "headerName": "Datetime",
                                    "headerTooltip": "Video creation date and time",
                                    "tooltipField": "date",
                                },
                            ],
                            style={"height": "80vh", "width": "100%"},
                            defaultColDef={"flex": 1, "filter": True, "minWidth": 110},
                            dashGridOptions={"rowSelection": {"mode": "singleRow"}, "tooltipShowDelay": 20},
                        ),
                    ),
                ),
                dmc.GridCol(
                    span={"base": 12, "lg": 7},
                    children=[
                        dmc.Stack(
                            children=[
                                dmc.Paper(
                                    withBorder=True,
                                    radius="md",
                                    p="md",
                                    style={"height": "40vh"},
                                    children=html.Div(
                                        id="video-container",
                                        style={
                                            "height": "36vh",
                                            "borderRadius": "8px",
                                        },
                                    ),
                                ),
                                dmc.Stack(
                                    h="38vh",
                                    gap="xs",
                                    p="xs",
                                    style={
                                        "borderRadius": "8px",
                                    },
                                    children=[
                                        dag.AgGrid(
                                            id="validation-table",
                                            rowData=[],
                                            columnDefs=[
                                                {
                                                    "headerName": "",
                                                    "colId": "delete",
                                                    "cellRenderer": "DeleteButton",
                                                    "lockPosition": "left",
                                                    "maxWidth": 35,
                                                    "filter": False,
                                                    "cellStyle": {"paddingRight": 0, "paddingLeft": 0},
                                                },
                                                {
                                                    "field": "tracker_id",
                                                    "headerName": "Track ID",
                                                    "headerTooltip": "Tracker ID referring to the individual in the video. It cannot be edited. If not true, set Label to None_of_the_above.",
                                                    "editable": False,
                                                    "width": 110,
                                                },
                                                {
                                                    "field": "label",
                                                    "headerName": "Species",
                                                    "headerTooltip": "Label associated to the individual in the video. It can be edited.",
                                                    "editable": True,
                                                    "width": 180,
                                                    "cellEditor": "agSelectCellEditor",
                                                    "cellEditorParams": {
                                                        "values": [c.value for c in Classes],
                                                        "valueListMaxHeight": 120,
                                                        "valueListMaxWidth": 180,
                                                    },
                                                },
                                                {
                                                    "field": "comments",
                                                    "headerName": "Comments",
                                                    "headerTooltip": "Leave an optional comment.",
                                                    "editable": True,
                                                    "cellEditorPopup": True,
                                                    "cellEditor": "agLargeTextCellEditor",
                                                    "flex": 1,
                                                },
                                            ],
                                            defaultColDef={},
                                            dashGridOptions={
                                                "singleClickEdit": True,
                                                "stopEditingWhenCellsLoseFocus": True,
                                                "rowHeight": 40,
                                                "suppressScrollOnNewData": True,
                                                "tooltipShowDelay": 20,
                                            },
                                            style={"height": "38vh", "width": "100%"},
                                        ),
                                        dmc.Group(
                                            justify="flex-start",
                                            children=[
                                                dmc.Group(
                                                    justify="space-between",
                                                    children=[
                                                        dmc.Button(
                                                            children="+",
                                                            id="add-fn-btn",
                                                            variant="light",
                                                            disabled=True,
                                                        ),
                                                        dmc.Button(
                                                            children="Save validation",
                                                            id="save-validation-btn",
                                                            disabled=True,
                                                        ),
                                                    ],
                                                ),
                                                dmc.Modal(
                                                    id="confirm-save-modal",
                                                    title="Confirm save",
                                                    centered=True,
                                                    children=[
                                                        dmc.Text("Are you sure you want to save the validation?"),
                                                        dmc.Group(
                                                            justify="flex-end",
                                                            mt="md",
                                                            children=[
                                                                dmc.Button(
                                                                    children="Cancel",
                                                                    id="cancel-save-btn",
                                                                    variant="subtle",
                                                                    color="gray",
                                                                ),
                                                                dmc.Button(
                                                                    children="Confirm",
                                                                    id="confirm-save-btn",
                                                                ),
                                                            ],
                                                        ),
                                                    ],
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        )
                    ],
                ),
            ],
        )
    ],
)


@callback(
    Output("prediction-table", "rowData"),
    Input("date-range-picker", "value"),
    Input("site-filter", "value"),
    Input("hour-range-slider", "value"),
)
def update_table(date_range: list[str | None], sites: list[str], hour_range: list[int]):
    """Update table containing the video predictions that need to be validated"""

    if not date_range[0] or not date_range[1]:
        raise PreventUpdate

    params = {
        "start_date": date_range[0],
        "end_date": date_range[1],
        "sites": sites if sites else None,
        "start_hour": hour_range[0],
        "end_hour": hour_range[1],
    }
    df = db.run_sql_file("archive/get_archive_eligible.sql", parameters=params)

    return df.to_dict("records")


@callback(
    Output("video-container", "children"),
    Input("prediction-table", "selectedRows"),
)
def display_video(selected_rows: list[dict]):
    """Load the selected video"""

    if not selected_rows:
        return dmc.Center(children="Select a record to visualize video", h="100%", c="dimmed")

    if selected_rows[0]["labels"]:
        src = f"{S.S3_ENDPOINT_URL}/buckets/bucket-cameratraps/output/{Path(selected_rows[0]['filename']).name}"
    else:
        src = f"{S.S3_ENDPOINT_URL}/buckets/bucket-cameratraps/input/{Path(selected_rows[0]['filename']).name}"

    return html.Video(
        src=src,
        controls=True,
        autoPlay=True,
        style={
            "width": "100%",
            "height": "100%",
            "borderRadius": "8px",
            "objectFit": "contain",
            "backgroundColor": "black",
        },
    )


@callback(
    Output("validation-table", "rowData"),
    Output("add-fn-btn", "disabled"),
    Output("save-validation-btn", "disabled"),
    Input("prediction-table", "selectedRows"),
)
def display_predictions(selected_rows: list[dict]):
    """Load predicted trackers data for the selected video"""

    if not selected_rows:
        return [], True, True

    params = {"video_id": selected_rows[0]["id"]}
    df = db.run_sql_file("archive/get_trackers.sql", parameters=params)
    records = df.to_dict("records")

    return records, False, len(records) == 0


@callback(
    Output("validation-table", "rowData", allow_duplicate=True),
    Output("save-validation-btn", "disabled", allow_duplicate=True),
    Input("add-fn-btn", "n_clicks"),
    State("validation-table", "rowData"),
    State("prediction-table", "selectedRows"),
    prevent_initial_call=True,
)
def add_manual_row(n_clicks: int, current_rows: list[dict], selected_video: list[dict]):
    """Add a manual row"""

    if not n_clicks or not selected_video:
        raise PreventUpdate

    current_rows = current_rows or []
    default_label = next(iter(Classes)).value

    current_rows.append(
        {
            "tracker_id": None,
            "label": default_label,
            "original_label": None,
        }
    )

    return current_rows, False


@callback(
    Output("validation-table", "rowData", allow_duplicate=True),
    Output("save-validation-btn", "disabled", allow_duplicate=True),
    Input("validation-table", "cellClicked"),
    State("validation-table", "rowData"),
    prevent_initial_call=True,
)
def remove_manual_row(cell, current_rows):
    """Sync rowData when a manual row is deleted"""

    if not cell or cell.get("colId") != "delete":
        raise PreventUpdate

    row_index = cell.get("rowIndex")
    if row_index is None or current_rows[row_index].get("tracker_id") is not None:
        raise PreventUpdate

    current_rows.pop(row_index)
    return current_rows, len(current_rows) == 0


@callback(
    Output("confirm-save-modal", "opened"),
    Input("save-validation-btn", "n_clicks"),
    Input("cancel-save-btn", "n_clicks"),
    State("confirm-save-modal", "opened"),
    prevent_initial_call=True,
)
def toggle_confirm_modal(open_clicks: bool, cancel_clicks: int, is_open: bool):
    """Toggle confirm validation modal"""

    ctx = dash.callback_context
    if not ctx.triggered:
        raise PreventUpdate

    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
    if trigger_id == "save-validation-btn":
        return True

    return False


@callback(
    Output("prediction-table", "rowData", allow_duplicate=True),
    Output("validation-table", "rowData", allow_duplicate=True),
    Output("confirm-save-modal", "opened", allow_duplicate=True),
    Output("save-validation-btn", "disabled", allow_duplicate=True),
    Input("confirm-save-btn", "n_clicks"),
    State("session-user-store", "data"),
    State("validation-table", "rowData"),
    State("prediction-table", "selectedRows"),
    State("date-range-picker", "value"),
    State("site-filter", "value"),
    State("hour-range-slider", "value"),
    prevent_initial_call=True,
)
def save_validation(
    n_clicks: int,
    user_data: dict[str, str],
    validation_rows: list[dict],
    selected_video: list[dict],
    date_range: list[str | None],
    sites: list[str],
    hour_range: list[int],
):
    """Save updated labels to the database"""

    if not n_clicks or not validation_rows or not selected_video:
        raise PreventUpdate

    params = [
        {
            "video_input_id": selected_video[0]["id"],
            "tracker_id": row.get("tracker_id"),
            "label": row["label"],
            "comments": row.get("comments"),
            "is_modified": (row.get("tracker_id") is None) or (row["label"] != row.get("original_label")),
            "validated_by": (user_data or {}).get("name", "Guest"),
        }
        for row in validation_rows
    ]

    db.execute_sql_file("archive/insert_video_validations.sql", parameters=params)

    return update_table(date_range, sites, hour_range), [], False, True
