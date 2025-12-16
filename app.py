from dash import Dash, html, dcc
from data_loader import load_data, train_models
from descriptive import descriptive_layout, register_descriptive_callbacks
from predictive import predictive_layout, register_predictive_callbacks

df = load_data()
feature_cols, m_do, m_ipk = train_models(df)

app = Dash(__name__)
server = app.server

app.layout = html.Div([
    html.H1("📊 Dashboard Analitik Kinerja Mahasiswa",
            style={"marginBottom": "12px"}),
    dcc.Tabs([
        dcc.Tab(label=" Descriptive Analytics", children=[descriptive_layout()]),
        dcc.Tab(label=" Predictive Analytics", children=[predictive_layout(df)]),
    ])
])

register_descriptive_callbacks(app, df)
register_predictive_callbacks(app, feature_cols, m_do, m_ipk)

if __name__ == "__main__":
    app.run(debug=True)
