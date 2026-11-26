"""Pestaña 4 — Análisis Avanzado: ROI de iniciativas IA, waterfall de EBITDA,
concentración de riesgo por línea de producto y matriz de calor de KPIs."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from src.dashboard_ejecutivo import (
    DATOS_TRIMESTRALES_K,
    NOMBRES_CONCEPTOS,
    PRODUCTOS_ANUAL_K,
    ESCENARIOS_T1_K,
    T4_REAL_K,
    obtener_valor_k,
    fmt_k,
    fmt_pct_var,
    fmt_pct_literal,
)
from src.formato import formatear_moneda, formatear_porcentaje

# ---------------------------------------------------------------------------
# Datos de Iniciativas IA / ROI
# ---------------------------------------------------------------------------
INICIATIVAS_ROI = [
    {
        "Iniciativa": "1. Captura PDF + motor de reglas crediticias",
        "Inversión estimada (USD)": 180_000,
        "Ahorro anual estimado (USD)": 390_000,
        "Escenario 10% eficiencia": 39_000,
        "Escenario 20% eficiencia": 78_000,
        "Escenario 30% eficiencia": 117_000,
        "Payback (meses)": 5.5,
        "ROI 1er año (%)": 116.7,
        "Riesgo": "Bajo",
        "Área clave": "Crédito / Ventas B2B",
    },
    {
        "Iniciativa": "2. Conciliación automática de facturación y fletes CIF/FOB",
        "Inversión estimada (USD)": 960_000,
        "Ahorro anual estimado (USD)": 1_880_000,
        "Escenario 10% eficiencia": 188_000,
        "Escenario 20% eficiencia": 376_000,
        "Escenario 30% eficiencia": 564_000,
        "Payback (meses)": 6.1,
        "ROI 1er año (%)": 95.8,
        "Riesgo": "Medio",
        "Área clave": "Logística / Administración",
    },
    {
        "Iniciativa": "3. Scoring predictivo de cobranza B2B + tablero SLAs",
        "Inversión estimada (USD)": 1_250_000,
        "Ahorro anual estimado (USD)": 670_000,
        "Escenario 10% eficiencia": 67_000,
        "Escenario 20% eficiencia": 134_000,
        "Escenario 30% eficiencia": 201_000,
        "Payback (meses)": 22.4,
        "ROI 1er año (%)": -46.4,
        "Riesgo": "Alto",
        "Área clave": "Finanzas / Cobranzas",
    },
]

# ---------------------------------------------------------------------------
# KPI Heatmap por período y métrica
# ---------------------------------------------------------------------------
METRICAS_HEATMAP = ["tot", "net", "gp", "eb", "ni"]
PERIODOS_HEATMAP = ["T1", "T2", "T3", "T4"]


def _calcular_variacion_pct(clave: str, periodo: str) -> float:
    p = obtener_valor_k(clave, periodo, 0)
    r = obtener_valor_k(clave, periodo, 1)
    return ((r - p) / abs(p) * 100) if p != 0 else 0.0


def _graf_roi_iniciativas() -> go.Figure:
    nombres = [i["Iniciativa"].split(".")[1].strip() for i in INICIATIVAS_ROI]
    inversiones = [i["Inversión estimada (USD)"] / 1000 for i in INICIATIVAS_ROI]
    ahorros = [i["Ahorro anual estimado (USD)"] / 1000 for i in INICIATIVAS_ROI]
    roi = [i["ROI 1er año (%)"] for i in INICIATIVAS_ROI]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Inversión (k USD)", x=nombres, y=inversiones,
        marker_color="#c0392b", opacity=0.85,
        hovertemplate="%{x}<br>Inversión: USD %{y:,.0f}k<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Ahorro anual est. (k USD)", x=nombres, y=ahorros,
        marker_color="#1e8449", opacity=0.85,
        hovertemplate="%{x}<br>Ahorro anual: USD %{y:,.0f}k<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        name="ROI 1er año (%)", x=nombres, y=roi,
        mode="lines+markers+text",
        yaxis="y2",
        text=[f"{v:+.1f}%" for v in roi],
        textposition="top center",
        line=dict(color="#f39c12", width=2.5),
        marker=dict(size=10),
    ))
    fig.update_layout(
        barmode="group",
        height=380,
        margin=dict(l=10, r=10, t=35, b=10),
        yaxis=dict(title="Miles de USD (k)"),
        yaxis2=dict(
            title="ROI 1er año (%)",
            overlaying="y", side="right",
            zeroline=True, zerolinecolor="#aaa",
            showgrid=False,
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    return fig


def _graf_waterfall_ebitda_anual() -> go.Figure:
    """Descompone la brecha de EBITDA anual (Ppto vs Real) en factores."""
    brecha_total = obtener_valor_k("eb", "Anual", 1) - obtener_valor_k("eb", "Anual", 0)

    factores = [
        ("Ingresos brutos", obtener_valor_k("tot", "Anual", 1) - obtener_valor_k("tot", "Anual", 0)),
        ("Impuestos s/ ventas", obtener_valor_k("imp", "Anual", 1) - obtener_valor_k("imp", "Anual", 0)),
        ("Cancelaciones y descartes", obtener_valor_k("can", "Anual", 1) - obtener_valor_k("can", "Anual", 0)),
        ("Materia prima", obtener_valor_k("mp", "Anual", 1) - obtener_valor_k("mp", "Anual", 0)),
        ("Mano de obra directa", obtener_valor_k("mo", "Anual", 1) - obtener_valor_k("mo", "Anual", 0)),
        ("Comerciales y ventas", obtener_valor_k("com", "Anual", 1) - obtener_valor_k("com", "Anual", 0)),
        ("Fletes y logística CD", obtener_valor_k("fle", "Anual", 1) - obtener_valor_k("fle", "Anual", 0)),
        ("Reentregas y multas", obtener_valor_k("ree", "Anual", 1) - obtener_valor_k("ree", "Anual", 0)),
        ("Administrativos y sistemas", obtener_valor_k("adm", "Anual", 1) - obtener_valor_k("adm", "Anual", 0)),
        ("Provisión deudores dudosos", obtener_valor_k("pdd", "Anual", 1) - obtener_valor_k("pdd", "Anual", 0)),
        ("Marketing", obtener_valor_k("mkt", "Anual", 1) - obtener_valor_k("mkt", "Anual", 0)),
    ]

    etiquetas = ["EBITDA Ppto"] + [f[0] for f in factores] + ["EBITDA Real"]
    valores = [obtener_valor_k("eb", "Anual", 0)] + [f[1] for f in factores] + [brecha_total]
    medidas = ["absolute"] + ["relative"] * len(factores) + ["total"]
    colores = ["#1f4e79"] + ["#1e8449" if v > 0 else "#c0392b" for _, v in factores] + ["#1f4e79"]

    fig = go.Figure(go.Waterfall(
        name="Desglose EBITDA",
        orientation="v",
        measure=medidas,
        x=etiquetas,
        y=valores,
        connector=dict(line=dict(color="#aaa", width=1)),
        increasing=dict(marker_color="#1e8449"),
        decreasing=dict(marker_color="#c0392b"),
        totals=dict(marker_color="#1f4e79"),
        text=[fmt_k(v) for v in valores],
        textposition="outside",
    ))
    fig.update_layout(
        title="Waterfall: Descomposición de la brecha EBITDA Anual (k USD)",
        height=460,
        margin=dict(l=10, r=10, t=50, b=10),
        yaxis_title="Miles de USD (k)",
        showlegend=False,
        xaxis=dict(tickangle=-35),
    )
    return fig


def _graf_heatmap_kpi() -> go.Figure:
    """Mapa de calor de variación % (Real vs Ppto) por período y KPI."""
    etiquetas_m = [NOMBRES_CONCEPTOS[k] for k in METRICAS_HEATMAP]
    z = []
    texto = []
    for clave in METRICAS_HEATMAP:
        fila_z = []
        fila_t = []
        for periodo in PERIODOS_HEATMAP:
            var = _calcular_variacion_pct(clave, periodo)
            fila_z.append(var)
            fila_t.append(f"{var:+.1f}%")
        z.append(fila_z)
        texto.append(fila_t)

    fig = go.Figure(go.Heatmap(
        z=z,
        x=PERIODOS_HEATMAP,
        y=etiquetas_m,
        text=texto,
        texttemplate="%{text}",
        colorscale=[
            [0.0, "#c0392b"],
            [0.4, "#e67e22"],
            [0.5, "#f7f9fb"],
            [0.6, "#27ae60"],
            [1.0, "#1a5276"],
        ],
        zmid=0,
        colorbar=dict(title="Var %", ticksuffix="%"),
        hovertemplate="Métrica: %{y}<br>Período: %{x}<br>Variación: %{text}<extra></extra>",
    ))
    fig.update_layout(
        title="Mapa de calor — Variación % Real vs. Presupuesto por KPI y Trimestre",
        height=320,
        margin=dict(l=10, r=10, t=50, b=10),
        xaxis_title="Trimestre",
        yaxis_title="Métrica",
    )
    return fig


def _graf_concentracion_riesgo() -> go.Figure:
    """Treemap de concentración de riesgo (brecha absoluta) por categoría de gasto."""
    claves_gasto = ["mp", "mo", "can", "com", "fle", "ree", "adm", "pdd", "mkt", "fin"]
    datos = []
    for k in claves_gasto:
        p = obtener_valor_k(k, "Anual", 0)
        r = obtener_valor_k(k, "Anual", 1)
        brecha = abs(r - p)
        vp = ((r - p) / abs(p) * 100) if p != 0 else 0.0
        datos.append({
            "Concepto": NOMBRES_CONCEPTOS[k],
            "Brecha (k USD)": brecha,
            "Var %": vp,
            "Alerta": "CRÍTICO" if vp <= -25 else ("ATENCIÓN" if vp <= -5 else "OK"),
        })
    df = pd.DataFrame(datos).sort_values("Brecha (k USD)", ascending=False)

    colores_alerta = {"CRÍTICO": "#c0392b", "ATENCIÓN": "#e67e22", "OK": "#27ae60"}
    fig = px.treemap(
        df,
        path=["Alerta", "Concepto"],
        values="Brecha (k USD)",
        color="Alerta",
        color_discrete_map=colores_alerta,
        hover_data={"Var %": ":.1f", "Brecha (k USD)": ":.1f"},
        title="Treemap de concentración de riesgo (brecha anual por categoría de gasto)",
    )
    fig.update_traces(textinfo="label+value+percent root")
    fig.update_layout(height=400, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def _graf_evolucion_margenes() -> go.Figure:
    """Evolución trimestral de márgenes bruto y EBITDA (Real vs Ppto)."""
    
    trimestres = ["T1", "T2", "T3", "T4"]
    mg_bruto_ppto = [
        obtener_valor_k("gp", q, 0) / obtener_valor_k("net", q, 0) * 100 for q in trimestres
    ]
    mg_bruto_real = [
        obtener_valor_k("gp", q, 1) / obtener_valor_k("net", q, 1) * 100 for q in trimestres
    ]
    mg_ebitda_ppto = [
        obtener_valor_k("eb", q, 0) / obtener_valor_k("net", q, 0) * 100 for q in trimestres
    ]
    mg_ebitda_real = [
        obtener_valor_k("eb", q, 1) / obtener_valor_k("net", q, 1) * 100 for q in trimestres
    ]

    fig = go.Figure()
    for nombre, vals, color, dash in [
        ("Mg. Bruto Ppto", mg_bruto_ppto, "#9fb3c8", "dash"),
        ("Mg. Bruto Real", mg_bruto_real, "#1f4e79", "solid"),
        ("Mg. EBITDA Ppto", mg_ebitda_ppto, "#f0a500", "dash"),
        ("Mg. EBITDA Real", mg_ebitda_real, "#c0392b", "solid"),
    ]:
        fig.add_trace(go.Scatter(
            name=nombre, x=trimestres, y=vals,
            mode="lines+markers+text",
            text=[f"{v:.1f}%" for v in vals],
            textposition="top center",
            line=dict(color=color, dash=dash, width=2.2),
            marker=dict(size=8),
        ))
    # fig.update_layout(
    #     title="Evolución de márgenes % (s/ ingresos netos) — Ppto vs. Real",
    #     height=380,
    #     margin=dict(l=10, r=10, t=50, b=10),
    #     yaxis=dict(title="Margen (%)", ticksuffix="%"),
    #     xaxis_title="Trimestre",
    #     legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    # )
    fig.update_layout(
        title=dict(
            text="Evolución de márgenes % (s/ ingresos netos) — Ppto vs. Real",
            x=0,
            xanchor="left",
            y=0.97,
            yanchor="top",
        ),
        height=440,
        margin=dict(l=10, r=10, t=95, b=10),
        yaxis=dict(title="Margen (%)", ticksuffix="%", range=[0, 58]),
        xaxis_title="Trimestre",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="left",
            x=0,
        ),
    )
    return fig


def _tabla_roi_detalle(escenario_pct: int) -> pd.DataFrame:
    col_esc = f"Escenario {escenario_pct}% eficiencia"
    filas = []
    for ini in INICIATIVAS_ROI:
        ahorro_esc = ini[col_esc]
        roi_esc = (ahorro_esc / ini["Inversión estimada (USD)"]) * 100
        payback_esc = ini["Inversión estimada (USD)"] / ahorro_esc * 12 if ahorro_esc > 0 else float("inf")
        filas.append({
            "Iniciativa": ini["Iniciativa"],
            "Inversión (USD)": formatear_moneda(ini["Inversión estimada (USD)"]),
            f"Ahorro ({escenario_pct}% efic.)": formatear_moneda(ahorro_esc),
            "ROI 1er año (%)": f"{roi_esc:+.1f}%",
            "Payback (meses)": f"{payback_esc:.1f}",
            "Riesgo": ini["Riesgo"],
            "Área clave": ini["Área clave"],
        })
    return pd.DataFrame(filas)


def _colorear_roi(fila: pd.Series) -> list[str]:
    riesgo = fila.get("Riesgo", "")
    if riesgo == "Bajo":
        base = "background-color:#E5F3EA; color:#14532D;"
    elif riesgo == "Medio":
        base = "background-color:#FFF8E1; color:#78350F;"
    else:
        base = "background-color:#FCE4E4; color:#7F1D1D;"
    return [base] * len(fila)


# ---------------------------------------------------------------------------
# Render principal
# ---------------------------------------------------------------------------
def render_pestana_analisis_avanzado() -> None:
    """Pestaña 4 — Análisis Avanzado: ROI de IA, Waterfall, Heatmap y Concentración de Riesgo."""
    st.header("4. Análisis Avanzado — ROI, Waterfall, Heatmap y Riesgo por Producto")
    st.caption(
        "Cifras en USD (k = miles, M = millones). "
        "Variación = Real − Presupuesto (negativo = desfavorable para ingresos/márgenes, positivo = desfavorable para costos)."
    )

    sub1, sub2, sub3, sub4 = st.tabs([
        ":material/select_check_box: ROI Iniciativas IA",
        ":material/select_check_box: Waterfall EBITDA",
        ":material/select_check_box: Heatmap KPIs",
        ":material/select_check_box: Riesgo por Producto",
    ])

    # ── TAB A: ROI de Iniciativas IA ──────────────────────────────────────
    with sub1:
        st.subheader("Análisis de ROI — Iniciativas de IA y Automatización")
        st.info(
            "Los ahorros estimados provienen de los datos documentados en el Mock Kit de Taranis Black "
            "(USD 180k cierre contable, USD 1.250k PDD, USD 960k fletes/reentregas, USD 390k pedidos/cobranza). "
            "El ROI varía según el % de eficiencia operativa logrado."
        )

        escenario_pct = st.select_slider(
            "Escenario de eficiencia operativa (%)",
            options=[10, 20, 30],
            value=20,
            key="escenario_roi_pct",
        )

        col_g, col_t = st.columns([3, 2])
        with col_g:
            st.plotly_chart(_graf_roi_iniciativas(), width='stretch' )
        with col_t:
            df_roi = _tabla_roi_detalle(escenario_pct)
            st.dataframe(
                df_roi.style.apply(_colorear_roi, axis=1),
                width='stretch',
                hide_index=True,
            )

        # KPIs de retorno total
        total_inv = sum(i["Inversión estimada (USD)"] for i in INICIATIVAS_ROI)
        col_esc = f"Escenario {escenario_pct}% eficiencia"
        total_ahorro = sum(i[col_esc] for i in INICIATIVAS_ROI)
        total_roi = (total_ahorro / total_inv) * 100

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Inversión total (3 iniciativas)", formatear_moneda(total_inv))
        k2.metric(f"Ahorro combinado ({escenario_pct}% efic.)", formatear_moneda(total_ahorro))
        k3.metric("ROI combinado 1er año", f"{total_roi:+.1f}%")
        k4.metric(
            "Brecha EBITDA a recuperar",
            formatear_moneda(4_080_000),
            delta=f"{(total_ahorro / 4_080_000 * 100):.1f}% de recuperación",
        )

        st.caption(
            ":material/warning: **Aviso:** los ahorros son estimaciones basadas en los cuellos de botella documentados. "
            "El porcentaje de eficiencia refleja qué fracción del costo problemático se recupera con la iniciativa. "
            "Requieren validación con responsables y un plan de implementación formal."
        )

    # ── TAB B: Waterfall EBITDA ───────────────────────────────────────────
    with sub2:
        st.subheader("Waterfall — Descomposición de la brecha de EBITDA Anual")
        st.plotly_chart(_graf_waterfall_ebitda_anual(), width='stretch')

        # Tabla resumen de contribuciones
        filas_wf = []
        eb_ppto = obtener_valor_k("eb", "Anual", 0)
        eb_real = obtener_valor_k("eb", "Anual", 1)
        brecha = eb_real - eb_ppto
        factores_orden = [
            ("fle", "Fletes y logística CD"),
            ("ree", "Reentregas y multas"),
            ("pdd", "Provisión deudores dudosos"),
            ("can", "Cancelaciones y descartes"),
            ("adm", "Administrativos y sistemas"),
            ("mp", "Materia prima"),
            ("mo", "Mano de obra directa"),
            ("com", "Comerciales y ventas"),
            ("mkt", "Marketing"),
            ("tot", "Ingresos brutos"),
        ]
        for clave, nombre in factores_orden:
            delta = obtener_valor_k(clave, "Anual", 1) - obtener_valor_k(clave, "Anual", 0)
            aporte_pct = (delta / brecha * 100) if brecha != 0 else 0.0
            filas_wf.append({
                "Factor": nombre,
                "Δ Real − Ppto (k USD)": fmt_k(delta),
                "Aporte a brecha EBITDA": f"{aporte_pct:+.1f}%",
                "Sentido": "Desfavorable" if delta < 0 else "Favorable",
            })
        df_wf = pd.DataFrame(filas_wf).sort_values(
            "Aporte a brecha EBITDA",
            key=lambda s: s.str.replace("+", "", regex=False).str.replace("%", "", regex=False).astype(float),
        )

        st.markdown(f"**EBITDA Presupuestado anual:** {fmt_k(eb_ppto)} · **EBITDA Real:** {fmt_k(eb_real)} · **Brecha:** {fmt_k(brecha)}")
        st.dataframe(df_wf, width='stretch', hide_index=True)
        st.caption(
            "El aporte % indica qué porción de la brecha total de EBITDA explica cada factor. "
            "Factores con signo negativo amplían la brecha desfavorable."
        )

        # Evolución de márgenes
        st.subheader("Evolución de márgenes % trimestrales")
        st.plotly_chart(_graf_evolucion_margenes(), width='stretch')
        st.caption(
            "El margen EBITDA real cayó de 24,1% (T1) a 9,4% (T4), "
            "mientras el presupuesto asumía una mejora constante. "
            "La compresión es producto del aumento de costos operativos y logísticos."
        )

    # ── TAB C: Heatmap de KPIs ────────────────────────────────────────────
    with sub3:
        st.subheader("Mapa de calor — Variación % (Real vs. Presupuesto)")
        st.plotly_chart(_graf_heatmap_kpi(), width='stretch')

        # Tabla complementaria
        filas_hm = []
        for clave in METRICAS_HEATMAP:
            fila = {"KPI": NOMBRES_CONCEPTOS[clave]}
            for periodo in PERIODOS_HEATMAP:
                p = obtener_valor_k(clave, periodo, 0)
                r = obtener_valor_k(clave, periodo, 1)
                var = _calcular_variacion_pct(clave, periodo)
                fila[f"{periodo} Ppto"] = fmt_k(p)
                fila[f"{periodo} Real"] = fmt_k(r)
                fila[f"{periodo} Var%"] = f"{var:+.1f}%"
            filas_hm.append(fila)
        df_hm = pd.DataFrame(filas_hm)

        with st.expander("Ver tabla detallada por KPI y trimestre"):
            st.dataframe(df_hm, width='stretch', hide_index=True)

        # Métricas resumen Anual
        st.subheader("Resumen de variación anual por KPI")
        cols_hm = st.columns(len(METRICAS_HEATMAP))
        for col_hm, clave in zip(cols_hm, METRICAS_HEATMAP):
            var_anual = _calcular_variacion_pct(clave, "Anual")
            r_anual = obtener_valor_k(clave, "Anual", 1)
            p_anual = obtener_valor_k(clave, "Anual", 0)
            col_hm.metric(
                NOMBRES_CONCEPTOS[clave],
                fmt_k(r_anual),
                delta=f"{var_anual:+.1f}% vs. ppto ({fmt_k(p_anual)})",
                delta_color="normal" if clave in ("tot", "net", "gp", "eb", "ni") else "inverse",
            )

        st.caption(
            "🔴 Rojo = desvío desfavorable | 🟢 Verde = desvío favorable. "
            "El deterioro progresivo T1→T4 en EBITDA y Lucro líquido es la señal de alarma principal."
        )

    # ── TAB D: Concentración de riesgo por producto ───────────────────────
    with sub4:
        st.subheader("Concentración de riesgo — Brechas por categoría de gasto y línea de producto")

        c_izq, c_der = st.columns(2)
        with c_izq:
            st.markdown("**Treemap de brechas por categoría operativa (Anual)**")
            st.plotly_chart(_graf_concentracion_riesgo(), width='stretch')

        with c_der:
            st.markdown("**Composición de ingresos por línea de producto (Anual)**")
            lineas = [p[0] for p in PRODUCTOS_ANUAL_K]
            reales = [p[2] for p in PRODUCTOS_ANUAL_K]
            margenes = [p[3] * 100 for p in PRODUCTOS_ANUAL_K]
            fig_pie = go.Figure()
            fig_pie.add_trace(go.Pie(
                labels=lineas,
                values=reales,
                hole=0.4,
                marker_colors=["#1f4e79", "#2e86c1", "#7fb3d3", "#aed6f1"],
                textinfo="label+percent+value",
                hovertemplate="%{label}<br>Ingresos: USD %{value:,.0f}k<br>Participación: %{percent}<extra></extra>",
            ))
            fig_pie.update_layout(
                height=350,
                margin=dict(l=10, r=10, t=30, b=10),
                showlegend=False,
            )
            st.plotly_chart(fig_pie, width='stretch')

        # Tabla de riesgo por producto
        st.subheader("Perfil de riesgo por línea de producto")
        filas_prod = []
        for linea, ppto, real, margen, obs in PRODUCTOS_ANUAL_K:
            brecha = real - ppto
            var_pct = (brecha / ppto * 100) if ppto else 0.0
            margen_brecha_usd = real * margen - ppto * margen  # Δ lucro bruto implícito
            filas_prod.append({
                "Línea de producto": linea,
                "Ppto (k USD)": fmt_k(ppto),
                "Real (k USD)": fmt_k(real),
                "Δ Ingresos (k USD)": fmt_k(brecha),
                "Var %": f"{var_pct:+.1f}%",
                "Margen bruto %": f"{margen * 100:.1f}%",
                "Δ Lucro bruto impl. (k USD)": fmt_k(margen_brecha_usd),
                "Riesgo": "ATENCIÓN" if var_pct <= -5 else "OK",
                "Observación": obs,
            })

        def _color_prod(fila: pd.Series) -> list[str]:
            if fila.get("Riesgo") == "ATENCIÓN":
                return ["background-color:#FFF8E1; color:#78350F;"] * len(fila)
            return ["background-color:#E5F3EA; color:#14532D;"] * len(fila)

        df_prod = pd.DataFrame(filas_prod)
        st.dataframe(
            df_prod.style.apply(_color_prod, axis=1),
            width='stretch',
            hide_index=True,
        )
        st.caption(
            "SmartDesk y Silence presentan desvíos de ingresos negativos (−4,2% y −5,8% respectivamente). "
            "ErgoPro, aunque positivo en ingresos, tiene el margen más comprimido por fletes de emergencia."
        )

        # Comparación escenario Optimista vs brecha actual
        st.subheader("¿Cuánto del daño cubre el escenario Optimista?")
        brecha_ebitda = abs(obtener_valor_k("eb", "Anual", 1) - obtener_valor_k("eb", "Anual", 0))
        eb_opt = float(next(e for e in ESCENARIOS_T1_K if e["n"] == "Optimista")["eb"])
        eb_base = float(next(e for e in ESCENARIOS_T1_K if e["n"] == "Base")["eb"])
        ppto_t4 = obtener_valor_k("eb", "T4", 0)

        m1, m2, m3 = st.columns(3)
        m1.metric("Brecha EBITDA anual (Ppto vs Real)", fmt_k(-brecha_ebitda), delta="Daño acumulado", delta_color="inverse")
        m2.metric("EBITDA T+1 Escenario Base", fmt_k(eb_base), delta=f"{((eb_base - T4_REAL_K['eb']) / abs(T4_REAL_K['eb']) * 100):+.1f}% vs T4 real")
        m3.metric("EBITDA T+1 Escenario Optimista", fmt_k(eb_opt), delta=f"{((eb_opt / ppto_t4 - 1) * 100):+.1f}% vs Ppto T4")

        st.warning(
            ":material/page_footer: **Conclusión estratégica:** Incluso en el escenario Optimista (USD 2,06M de EBITDA en T+1), "
            "se cubre solo el **50,5%** de lo presupuestado para el T4. "
            "Sin contención de fletes, cancelaciones e incobrables, el deterioro continúa. "
            "Las 3 iniciativas de IA combinadas (escenario 20% eficiencia) recuperan ~**USD 128k** anuales, "
            "lo que equivale al **3,1% de la brecha acumulada** — el impacto mayor viene de la ejecución operativa."
        )
