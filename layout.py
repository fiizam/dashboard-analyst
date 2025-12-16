# layout.py
from dash import html, dcc

def serve_layout(df, feature_cols):
    # Hitung ringkasan cepat
    total_mhs = len(df)
    dropout_rate = (df['status_studi'] == 'Dropout').mean() * 100
    avg_ipk = df['ipk_rata2'].mean()

    prodi_options = [
        {"label": str(p), "value": str(p)}
        for p in sorted(df['prodi'].astype(str).unique())
    ]

    return html.Div(className="app-container", children=[
        # ===== HEADER =====
        html.Header(className="app-header", children=[
            html.Div(className="app-title-block", children=[
                html.H1("Analitik Kinerja Mahasiswa & Beasiswa"),
                html.P(
                    "Dashboard untuk melihat performa akademik, kehadiran, dan "
                    "mensimulasikan risiko drop-out atau penurunan IPK."
                ),
                html.Div(className="app-badges", children=[
                    html.Span("Descriptive", className="badge badge-blue"),
                    html.Span("Predictive", className="badge badge-green"),
                ])
            ])
        ]),

        # ===== MAIN CONTENT (TABS) =====
        dcc.Tabs(className="tabs-container", children=[
            dcc.Tab(
                label="Descriptive Analytics",
                className="custom-tab",
                selected_className="custom-tab--selected",
                children=[
                    html.Div(className="tab-content", children=[

                        # ---- STAT CARDS ----
                        html.Div(className="cards-row", children=[
                            html.Div(className="stat-card", children=[
                                html.P("Total Mahasiswa", className="stat-label"),
                                html.H2(f"{total_mhs:,}".replace(",", "."), className="stat-value"),
                            ]),
                            html.Div(className="stat-card", children=[
                                html.P("Drop-out Rate", className="stat-label"),
                                html.H2(f"{dropout_rate:.1f}%", className="stat-value"),
                            ]),
                            html.Div(className="stat-card", children=[
                                html.P("Rata-rata IPK", className="stat-label"),
                                html.H2(f"{avg_ipk:.2f}", className="stat-value"),
                            ]),
                        ]),

                        # ---- FILTER + IPK PER PRODI ----
                        html.Div(className="section", children=[
                            html.Div(className="section-header", children=[
                                html.H2("Performa IPK per Prodi / Angkatan"),
                                html.P(
                                    "Lihat sebaran IPK rata-rata per program studi. "
                                    "Gunakan filter untuk fokus ke prodi tertentu."
                                )
                            ]),
                            html.Div(className="section-controls", children=[
                                html.Label("Filter Prodi", className="field-label"),
                                dcc.Dropdown(
                                    id="prodi-filter",
                                    options=[{"label": "Semua Prodi", "value": "ALL"}] + prodi_options,
                                    value="ALL",
                                    clearable=False,
                                    className="dropdown-control"
                                ),
                            ]),
                            dcc.Graph(id="ipk-per-prodi-chart", className="graph-card"),
                        ]),

                        # ---- PRODI TERSULIT ----
                        html.Div(className="section two-column", children=[
                            html.Div(className="section-item", children=[
                                html.Div(className="section-header", children=[
                                    html.H2("Prodi / Mata Kuliah Tersulit"),
                                    html.P(
                                        "10 prodi dengan IPK rata-rata terendah. "
                                        "Semakin rendah IPK, semakin menantang program tersebut."
                                    )
                                ]),
                                dcc.Graph(id="prodi-tersulit-chart", className="graph-card"),
                            ]),

                            # ---- KORELASI KEHADIRAN – IPK ----
                            html.Div(className="section-item", children=[
                                html.Div(className="section-header", children=[
                                    html.H2("Korelasi Kehadiran vs IPK"),
                                    html.P(
                                        "Setiap titik mewakili satu mahasiswa. "
                                        "Warna menunjukkan status studi (lulus, DO, masih terdaftar)."
                                    )
                                ]),
                                dcc.Graph(id="scatter-kehadiran-ipk", className="graph-card"),
                            ]),
                        ]),
                    ])
                ],
            ),

            dcc.Tab(
                label="Predictive Analytics",
                className="custom-tab",
                selected_className="custom-tab--selected",
                children=[
                    html.Div(className="tab-content", children=[

                        html.Div(className="section-header", children=[
                            html.H2("Simulasi Risiko Drop-out & Penurunan IPK"),
                            html.P(
                                "Atur profil mahasiswa di panel kiri, lalu lihat estimasi risiko "
                                "drop-out dan penurunan IPK di panel kanan."
                            ),
                        ]),

                        html.Div(className="predictive-grid", children=[

                            # ---- INPUT PANEL ----
                            html.Div(className="input-panel card", children=[
                                html.H3("Profil Mahasiswa", className="panel-title"),

                                html.Div(className="form-field", children=[
                                    html.Label("IPK Semester 1", className="field-label"),
                                    dcc.Slider(
                                        id="input-ipk-sem1",
                                        min=float(df['ipk_sem1'].min()),
                                        max=float(df['ipk_sem1'].max()),
                                        step=0.1,
                                        value=float(df['ipk_sem1'].median()),
                                        marks=None,
                                        tooltip={"placement": "bottom", "always_visible": True}
                                    ),
                                ]),

                                html.Div(className="form-field", children=[
                                    html.Label("IPK Semester 2", className="field-label"),
                                    dcc.Slider(
                                        id="input-ipk-sem2",
                                        min=float(df['ipk_sem2'].min()),
                                        max=float(df['ipk_sem2'].max()),
                                        step=0.1,
                                        value=float(df['ipk_sem2'].median()),
                                        marks=None,
                                        tooltip={"placement": "bottom", "always_visible": True}
                                    ),
                                ]),

                                html.Div(className="form-field", children=[
                                    html.Label("Kehadiran Rata-rata (0–1)", className="field-label"),
                                    dcc.Slider(
                                        id="input-kehadiran",
                                        min=0.0, max=1.0, step=0.05,
                                        value=float(df['kehadiran_rata2'].median()),
                                        marks={0: "0", 0.5: "0.5", 1: "1"},
                                        tooltip={"placement": "bottom", "always_visible": True}
                                    ),
                                ]),

                                html.Div(className="form-field inline-field", children=[
                                    html.Div(children=[
                                        html.Label("Penerima Beasiswa", className="field-label"),
                                        dcc.RadioItems(
                                            id="input-beasiswa",
                                            options=[
                                                {"label": "Tidak", "value": 0},
                                                {"label": "Ya", "value": 1},
                                            ],
                                            value=0,
                                            inline=True,
                                            className="radio-group"
                                        ),
                                    ]),
                                ]),

                                html.Div(className="form-field inline-field", children=[
                                    html.Div(children=[
                                        html.Label("Punya Tunggakan", className="field-label"),
                                        dcc.RadioItems(
                                            id="input-tunggakan",
                                            options=[
                                                {"label": "Tidak", "value": 0},
                                                {"label": "Ya", "value": 1},
                                            ],
                                            value=0,
                                            inline=True,
                                            className="radio-group"
                                        ),
                                    ]),
                                ]),

                                html.Div(className="form-field inline-field", children=[
                                    html.Div(children=[
                                        html.Label("Bayaran Lancar", className="field-label"),
                                        dcc.RadioItems(
                                            id="input-lancar",
                                            options=[
                                                {"label": "Tidak", "value": 0},
                                                {"label": "Ya", "value": 1},
                                            ],
                                            value=1,
                                            inline=True,
                                            className="radio-group"
                                        ),
                                    ]),
                                ]),

                                html.Div(className="form-field", children=[
                                    html.Label("Umur Saat Masuk", className="field-label"),
                                    dcc.Slider(
                                        id="input-umur",
                                        min=int(df['umur_masuk'].min()),
                                        max=int(df['umur_masuk'].max()),
                                        step=1,
                                        value=int(df['umur_masuk'].median()),
                                        marks=None,
                                        tooltip={"placement": "bottom", "always_visible": True}
                                    ),
                                ]),
                            ]),

                            # ---- OUTPUT PANEL ----
                            html.Div(className="output-panel card", children=[
                                html.H3("Hasil Prediksi", className="panel-title"),

                                html.Div(className="prediction-card", children=[
                                    html.P("Risiko Drop-out", className="prediction-label"),
                                    html.H2(id="prediksi-dropout", className="prediction-value"),
                                    html.P(
                                        "Estimasi probabilitas mahasiswa ini akan mengalami drop-out "
                                        "berdasarkan profil akademik dan kondisi keuangan.",
                                        className="prediction-desc"
                                    ),
                                ]),

                                html.Div(className="prediction-card", children=[
                                    html.P("Risiko Penurunan IPK", className="prediction-label"),
                                    html.H2(id="prediksi-ipk-turun", className="prediction-value"),
                                    html.P(
                                        "Estimasi probabilitas IPK semester berikutnya turun dibanding semester ini.",
                                        className="prediction-desc"
                                    ),
                                ]),
                            ]),
                        ]),
                    ])
                ]
            ),
        ])
    ])
