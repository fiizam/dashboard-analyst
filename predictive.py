import pandas as pd
from dash import html, dcc, Input, Output, ctx
import plotly.graph_objects as go


# =========================
# STYLE
# =========================
PAGE = {
    "padding": "24px",
    "backgroundColor": "#f4f6fb",
    "fontFamily": "system-ui"
}

GRID_2 = {
    "display": "grid",
    "gridTemplateColumns": "1fr 1fr",
    "gap": "16px",
    "marginBottom": "20px"
}

CARD = {
    "backgroundColor": "white",
    "padding": "20px",
    "borderRadius": "16px",
    "boxShadow": "0 10px 20px rgba(0,0,0,0.06)"
}

VALUE = {"fontSize": "32px", "fontWeight": "800"}


# =========================
# HELPER: EMPTY GAUGE
# =========================
def empty_gauge(title):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=0,
        number={"suffix": "%"},
        title={"text": title},
        gauge={"axis": {"range": [0, 100]}}
    ))
    fig.update_layout(height=260)
    return fig


# =========================
# LAYOUT
# =========================
def predictive_layout(df):

    return html.Div([

        # ===== KPI =====
        html.Div([
            html.Div([
                html.Div("Risiko Drop-out"),
                html.Div("–", id="pred-dropout", style=VALUE),
            ], style=CARD),

            html.Div([
                html.Div("Risiko IPK Turun"),
                html.Div("–", id="pred-ipk", style=VALUE),
            ], style=CARD),
        ], style=GRID_2),

        # ===== GAUGE =====
        html.Div([
            dcc.Graph(id="gauge-do", figure=empty_gauge("Drop-out")),
            dcc.Graph(id="gauge-ipk", figure=empty_gauge("IPK Turun")),
        ], style=GRID_2),

        # ===== PRESET =====
        html.Div([
            html.H4("Preset Profil Mahasiswa"),
            html.Div([
                html.Button("Low Risk", id="btn-low", n_clicks=0,
                            style={"background": "#dcfce7", "border": "none",
                                   "padding": "10px 14px", "borderRadius": "12px",
                                   "fontWeight": "700"}),

                html.Button("High Risk", id="btn-high", n_clicks=0,
                            style={"background": "#fee2e2", "border": "none",
                                   "padding": "10px 14px", "borderRadius": "12px",
                                   "fontWeight": "700"}),
            ], style={"display": "flex", "gap": "12px"}),
        ], style=CARD),

        # ===== INPUT =====
        html.Div([
            html.H3("Profil Mahasiswa"),

            html.Label("IPK Semester 1"),
            dcc.Slider(0, 4, 0.1, value=2.8, id="ipk1"),

            html.Label("IPK Semester 2"),
            dcc.Slider(0, 4, 0.1, value=2.6, id="ipk2"),

            html.Label("Kehadiran Rata-rata"),
            dcc.Slider(0, 1, 0.05, value=0.8, id="hadir"),

            html.Label("Umur Masuk"),
            dcc.Slider(17, 60, 1, value=20, id="umur"),

            html.Label("Beasiswa"),
            dcc.Dropdown(["Ya", "Tidak"], "Tidak", id="bea"),

            html.Label("Tunggakan"),
            dcc.Dropdown(["Ya", "Tidak"], "Tidak", id="tung"),

            html.Label("Pembayaran Lancar"),
            dcc.Dropdown(["Ya", "Tidak"], "Ya", id="lan"),
        ], style=CARD),

    ], style=PAGE)


# =========================
# CALLBACKS
# =========================
def register_predictive_callbacks(app, feature_cols, model_do, model_ipk):

    # ---- PRESET LOW / HIGH ----
    @app.callback(
        Output("ipk1", "value"),
        Output("ipk2", "value"),
        Output("hadir", "value"),
        Output("umur", "value"),
        Output("bea", "value"),
        Output("tung", "value"),
        Output("lan", "value"),
        Input("btn-low", "n_clicks"),
        Input("btn-high", "n_clicks"),
        prevent_initial_call=True
    )
    def apply_preset(n_low, n_high):

        trigger = ctx.triggered_id

        if trigger == "btn-low":
            return 3.6, 3.5, 0.95, 19, "Ya", "Tidak", "Ya"

        if trigger == "btn-high":
            return 1.8, 1.7, 0.35, 28, "Tidak", "Ya", "Tidak"

        return 2.8, 2.6, 0.8, 20, "Tidak", "Tidak", "Ya"


    # ---- PREDICTION (AUTO RUN DI AWAL) ----
    @app.callback(
        Output("pred-dropout", "children"),
        Output("pred-ipk", "children"),
        Output("gauge-do", "figure"),
        Output("gauge-ipk", "figure"),
        Input("ipk1", "value"),
        Input("ipk2", "value"),
        Input("hadir", "value"),
        Input("umur", "value"),
        Input("bea", "value"),
        Input("tung", "value"),
        Input("lan", "value"),
        prevent_initial_call=False   # <<< PENTING
    )
    def predict(ipk1, ipk2, hadir, umur, bea, tung, lan):

        X = pd.DataFrame([{
            "ipk_sem1": ipk1,
            "ipk_sem2": ipk2,
            "ipk_rata2": (ipk1 + ipk2) / 2,
            "kehadiran_rata2": hadir,
            "umur_masuk": umur,
            "beasiswa_bin": 1 if bea == "Ya" else 0,
            "tunggakan_bin": 1 if tung == "Ya" else 0,
            "bayar_lancar_bin": 1 if lan == "Ya" else 0,
        }])[feature_cols]

        p_do = model_do.predict_proba(X)[0][1] * 100
        p_ipk = model_ipk.predict_proba(X)[0][1] * 100

        def gauge(title, val):
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=val,
                number={"suffix": "%"},
                title={"text": title},
                gauge={"axis": {"range": [0, 100]}}
            ))
            fig.update_layout(height=260)
            return fig

        return (
            f"{p_do:.1f}%",
            f"{p_ipk:.1f}%",
            gauge("Drop-out", p_do),
            gauge("IPK Turun", p_ipk),
        )
