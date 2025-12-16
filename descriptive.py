from dash import html, dcc, Input, Output
import pandas as pd
import plotly.express as px

# ===== STYLE =====
PAGE = {
    "padding": "24px",
    "backgroundColor": "#f4f6fb",
    "fontFamily": "system-ui"
}

GRID_KPI = {
    "display": "grid",
    "gridTemplateColumns": "repeat(4, 1fr)",
    "gap": "16px",
    "marginBottom": "24px"
}

CARD = {
    "backgroundColor": "white",
    "padding": "18px",
    "borderRadius": "16px",
    "boxShadow": "0 10px 20px rgba(0,0,0,0.06)"
}

TITLE = {"fontSize": "14px", "color": "#6b7280"}
VALUE = {"fontSize": "28px", "fontWeight": "800"}


def descriptive_layout():
    return html.Div([

        # ===== KPI CARDS =====
        html.Div([
            html.Div([
                html.Div("Total Mahasiswa", style=TITLE),
                html.Div(id="kpi-total", style=VALUE),
            ], style=CARD),

            html.Div([
                html.Div("Persentase Drop-out", style=TITLE),
                html.Div(id="kpi-dropout", style=VALUE),
            ], style=CARD),

            html.Div([
                html.Div("Rata-rata IPK", style=TITLE),
                html.Div(id="kpi-ipk", style=VALUE),
            ], style=CARD),

            html.Div([
                html.Div("Rata-rata Kehadiran", style=TITLE),
                html.Div(id="kpi-kehadiran", style=VALUE),
            ], style=CARD),
        ], style=GRID_KPI),

        # ===== GRAPHS =====
        html.Div([
            html.H3("Distribusi Status Studi"),
            dcc.Graph(id="status-chart")
        ], style=CARD),

        html.Div([
            html.H3("Top 10 Prodi IPK Tertinggi"),
            dcc.Graph(id="ipk-top-chart")
        ], style=CARD),

        html.Div([
            html.H3("Top 10 Prodi Tersulit (IPK Terendah)"),
            dcc.Graph(id="ipk-low-chart")
        ], style=CARD),

        html.Div([
            html.H3("Korelasi Kehadiran vs IPK"),
            dcc.Graph(id="hadir-ipk-chart")
        ], style=CARD),

    ], style=PAGE)


def register_descriptive_callbacks(app, df):

    @app.callback(
        Output("kpi-total", "children"),
        Output("kpi-dropout", "children"),
        Output("kpi-ipk", "children"),
        Output("kpi-kehadiran", "children"),
        Output("status-chart", "figure"),
        Output("ipk-top-chart", "figure"),
        Output("ipk-low-chart", "figure"),
        Output("hadir-ipk-chart", "figure"),
        Input("status-chart", "id")
    )
    def update(_):

        total = len(df)
        dropout_rate = df["dropout"].mean() * 100
        avg_ipk = df["ipk_rata2"].mean()
        avg_hadir = df["kehadiran_rata2"].mean() * 100

        # Status chart
        st = df["status_studi"].value_counts().reset_index()
        st.columns = ["Status", "Jumlah"]
        fig1 = px.bar(st, x="Status", y="Jumlah", text="Jumlah")
        fig1.update_layout(template="plotly_white")

        # IPK Top
        top = (
            df.groupby("prodi")["ipk_rata2"]
            .mean().sort_values(ascending=False)
            .head(10).reset_index()
        )
        fig2 = px.bar(
            top.sort_values("ipk_rata2"),
            x="ipk_rata2", y="prodi", orientation="h",
            labels={"ipk_rata2": "IPK"}
        )
        fig2.update_layout(template="plotly_white")

        # IPK Low
        low = (
            df.groupby("prodi")["ipk_rata2"]
            .mean().sort_values()
            .head(10).reset_index()
        )
        fig3 = px.bar(low, x="prodi", y="ipk_rata2")
        fig3.update_layout(template="plotly_white")

        # Kehadiran vs IPK
        bins = [0, 0.5, 0.8, 1]
        labels = ["Rendah", "Sedang", "Tinggi"]
        dff = df.copy()
        dff["Kategori Kehadiran"] = pd.cut(
            dff["kehadiran_rata2"], bins=bins, labels=labels, include_lowest=True
        )
        avg = dff.groupby("Kategori Kehadiran")["ipk_rata2"].mean().reset_index()
        corr = df["kehadiran_rata2"].corr(df["ipk_rata2"])
        fig4 = px.bar(
            avg, x="Kategori Kehadiran", y="ipk_rata2",
            title=f"IPK per Kehadiran (r ≈ {corr:.2f})"
        )
        fig4.update_layout(template="plotly_white")

        return (
            f"{total:,}",
            f"{dropout_rate:.1f}%",
            f"{avg_ipk:.2f}",
            f"{avg_hadir:.1f}%",
            fig1, fig2, fig3, fig4
        )
