"""Aplicación Streamlit en español — Taranis Black (Análisis Financiero y Ruta 4)."""

import base64
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.dashboard_ejecutivo import render_pestana_dashboard_ejecutivo
from src.analisis_avanzado import render_pestana_analisis_avanzado
from src.analisis_financiero import (
    FormatoComparativoNoSoportado,
    calcular_indicadores_dashboard,
    generar_recomendaciones,
    identificar_alertas,
    leer_pestana_excel,
    listar_pestanas_excel,
    preparar_comparativos,
)
from src.formato import formatear_moneda, formatear_porcentaje
from src.reporte_financiero import generar_reporte_html, generar_reporte_pdf
from src.ruta4_reto import (
    PROMPTS_UTILIZADOS,
    exportar_plantilla_ruta4_markdown,
    exportar_plantilla_ruta4_pdf,
    obtener_ai_canvas,
    obtener_anomalias_detectadas,
    obtener_conclusion_proyeccion,
    obtener_contexto_operativo,
    obtener_detalle_escenarios,
    obtener_gobernanza_ia,
    obtener_intervencion_prioritaria,
    obtener_ishikawa_6m,
    obtener_matriz_sipoc,
    obtener_priorizacion_y_cambio,
    obtener_proyeccion_escenarios_usd,
    obtener_resumen_ceo,
    obtener_sensibilidad_base_usd,
    obtener_tres_causas_principales,
)
from src.visualizaciones import (
    grafico_evolucion,
    grafico_mayores_desvios,
    grafico_presupuestado_real,
)

CARPETA_DATA = Path(__file__).parent / "data"
EXCEL_POR_DEFECTO = CARPETA_DATA / "05_Finanzas_Presupuesto_vs_Real.xlsx"
DOC_SIPOC_POR_DEFECTO = CARPETA_DATA / "06_Descripcion_del_proceso_operativo_SIPOC.docx"


def _destacar_desfavorable(fila: pd.Series) -> list[str]:
    if fila["Clasificación"] == "Desfavorable":
        estilo = "background-color: #FCE4E4; color: #7F1D1D;"
    elif fila["Clasificación"] == "Favorable":
        estilo = "background-color: #E5F3EA; color: #14532D;"
    else:
        estilo = "background-color: #FFFFFF; color: #233044;"
    return [estilo] * len(fila)


def _preparar_para_exibicion(datos: pd.DataFrame) -> pd.DataFrame:
    exibicion = datos.copy()
    for col in exibicion.columns:
        vals = exibicion[col].dropna()
        if pd.api.types.is_object_dtype(exibicion[col]) and vals.map(type).nunique() > 1:
            exibicion[col] = exibicion[col].map(
                lambda v: None if pd.isna(v) else str(v)
            )
    return exibicion


def _exibir_metricas(datos: pd.DataFrame, periodo: str) -> None:
    metricas = calcular_indicadores_dashboard(datos, periodo)
    st.subheader("Indicadores clave del período")
    if not metricas:
        st.info("No hay indicadores resumen completos para el período seleccionado.")
        return

    cols = st.columns(min(len(metricas), 4))
    for idx, (nombre, valores) in enumerate(metricas.items()):
        col = cols[idx % len(cols)]
        if nombre == "Mayor desvío absoluto":
            col.metric(
                f"Mayor desvío abs. — {valores['Indicador']}",
                formatear_moneda(
                    abs(valores["Desvío absoluto (USD)"])
                    if pd.notna(valores["Desvío absoluto (USD)"])
                    else None
                ),
                delta=formatear_porcentaje(valores["Desvío porcentual (%)"]),
            )
        elif valores.get("es_porcentaje"):
            col.metric(
                f"{nombre} — Real",
                formatear_porcentaje(valores["Real (USD)"]),
                delta=(
                    f"Presup.: {formatear_porcentaje(valores['Presupuestado (USD)'])} | "
                    f"Var.: {valores['Desvío absoluto (USD)']:+.2f} p.p."
                ),
            )
        else:
            col.metric(
                f"{nombre} — Real",
                formatear_moneda(valores["Real (USD)"]),
                delta=(
                    f"Presup.: {formatear_moneda(valores['Presupuestado (USD)'])} | "
                    f"Desvío: {formatear_moneda(valores['Desvío absoluto (USD)'])} "
                    f"({formatear_porcentaje(valores['Desvío porcentual (%)'])})"
                ),
            )


def _exibir_graficos(datos: pd.DataFrame) -> None:
    st.subheader("Gráficos financieros (USD)")
    fig_barras = grafico_presupuestado_real(datos)
    if fig_barras is None:
        st.info("No hay valores comparables para el gráfico de barras.")
    else:
        st.plotly_chart(fig_barras, width='stretch')

    fig_lineas = grafico_evolucion(datos)
    if fig_lineas is None:
        st.info("La evolución trimestral requiere datos de T1–T4.")
    else:
        st.plotly_chart(fig_lineas, width='stretch')

    fig_desvios = grafico_mayores_desvios(datos)
    if fig_desvios is None:
        st.info("No hay desvíos desfavorables en el filtro actual.")
    else:
        st.plotly_chart(fig_desvios, width='stretch')


def _exibir_alertas(datos: pd.DataFrame, limite_pct: float) -> None:
    st.subheader("Alertas y recomendaciones")
    alertas = identificar_alertas(datos, limite_pct)
    if alertas.empty:
        st.success(
            f"Ningún desvío desfavorable con porcentaje calculable alcanzó {limite_pct:.0f}%."
        )
    else:
        for _, a in alertas.iterrows():
            msg = (
                f"{a['Indicador']} ({a['Período']}): desvío de "
                f"{formatear_moneda(a['Desvío absoluto (USD)'])} "
                f"({formatear_porcentaje(a['Desvío porcentual (%)'])})."
            )
            if a["Gravedad"] == "Alta":
                st.error(msg)
            else:
                st.warning(msg)

    for rec in generar_recomendaciones(alertas):
        st.markdown(f"- {rec}")
    st.caption(
        "Alertas y recomendaciones basados en reglas financieras; requieren validación humana."
    )


def _obtener_origen_excel() -> tuple[bytes | None, str]:
    archivo_subido = st.file_uploader(
        "Cargar otro archivo Excel (.xlsx) (opcional si ya existe en la carpeta data/)",
        type=["xlsx"],
    )
    if archivo_subido is not None:
        return archivo_subido.getvalue(), archivo_subido.name

    if EXCEL_POR_DEFECTO.exists():
        st.success(f"Planilla cargada automáticamente desde `data/{EXCEL_POR_DEFECTO.name}`.")
        return EXCEL_POR_DEFECTO.read_bytes(), EXCEL_POR_DEFECTO.name

    return None, ""


def _render_pestana_dashboard() -> None:
    st.header("1. Análisis Presupuestario y Financiero (USD)")
    contenido, nombre_archivo = _obtener_origen_excel()

    if not contenido:
        st.info(
            "Coloque `05_Finanzas_Presupuesto_vs_Real.xlsx` en la carpeta `data/` "
            "o cárguelo manualmente arriba."
        )
        return

    try:
        pestanas = listar_pestanas_excel(contenido)
    except Exception as err:
        st.error("No se pudo leer el archivo .xlsx.")
        st.exception(err)
        return

    pestana_sel = st.selectbox("Seleccione una pestaña", pestanas)
    try:
        datos = leer_pestana_excel(contenido, pestana_sel)
    except Exception as err:
        st.error("Error al leer la pestaña seleccionada.")
        st.exception(err)
        return

    c1, c2, c3 = st.columns(3)
    c1.metric("Pestaña activa", pestana_sel)
    c2.metric("Filas", len(datos))
    c3.metric("Columnas", len(datos.columns))
    st.dataframe(_preparar_para_exibicion(datos), width='stretch')

    try:
        comparativos = preparar_comparativos(datos)
    except FormatoComparativoNoSoportado:
        st.info(
            "Esta pestaña contiene métricas operativas / cuellos de botella "
            "(no es una tabla comparativa de presupuesto vs. real)."
        )
        return
    except Exception as err:
        st.error("Error al preparar comparativos.")
        st.exception(err)
        return

    if comparativos.empty:
        st.info("No hay filas comparables en esta pestaña.")
        return

    st.sidebar.header("Filtros del tablero")
    orden_p = ["T1", "T2", "T3", "T4", "Anual"]
    periodos = [p for p in orden_p if p in comparativos["Período"].values]
    categorias = comparativos["Categoría"].drop_duplicates().tolist()

    p_sel = st.sidebar.multiselect("Período", options=periodos, default=periodos)
    c_sel = st.sidebar.multiselect("Categoría", options=categorias, default=categorias)
    filtrado = comparativos[
        comparativos["Período"].isin(p_sel) & comparativos["Categoría"].isin(c_sel)
    ]
    indicadores = filtrado["Indicador"].drop_duplicates().tolist()
    i_sel = st.sidebar.multiselect("Indicador", options=indicadores, default=indicadores)
    filtrado = filtrado[filtrado["Indicador"].isin(i_sel)]

    limite_alerta = st.sidebar.slider(
        "Umbral de alerta (%)", min_value=0, max_value=100, value=10, step=1
    )

    if filtrado.empty:
        st.info("Ningún registro coincide con los filtros.")
        return

    if len(p_sel) == 1:
        _exibir_metricas(filtrado, p_sel[0])
    else:
        st.caption("Seleccione un único período en el menú lateral para ver las tarjetas de KPIs.")

    _exibir_graficos(filtrado)
    _exibir_alertas(filtrado, limite_alerta)

    st.subheader("Tabla detallada de desvíos")
    st.dataframe(
        filtrado.style.apply(_destacar_desfavorable, axis=1).format(
            {
                "Presupuestado (USD)": formatear_moneda,
                "Real (USD)": formatear_moneda,
                "Desvío absoluto (USD)": formatear_moneda,
                "Desvío porcentual (%)": formatear_porcentaje,
            },
            na_rep="—",
        ),
        width='stretch',
    )

    validos_rep = filtrado.dropna(subset=["Presupuestado (USD)", "Real (USD)"])
    if not validos_rep.empty:
        st.subheader("Exportación del Informe Ejecutivo")
        gerado_em = datetime.now().astimezone()
        html_rep = generar_reporte_html(filtrado, nombre_archivo, limite_alerta, gerado_em)
        pdf_rep = generar_reporte_pdf(filtrado, nombre_archivo, limite_alerta, gerado_em)

        col_dl1, col_dl2 = st.columns(2)
        col_dl1.download_button(
            "Descargar Informe Ejecutivo en PDF",
            data=pdf_rep,
            file_name="informe_ejecutivo_taranis_black_ruta4.pdf",
            mime="application/pdf",
        )
        col_dl2.download_button(
            "Descargar Informe Ejecutivo en HTML",
            data=html_rep.encode("utf-8"),
            file_name="informe_ejecutivo_taranis_black_ruta4.html",
            mime="text/html",
        )
        with st.expander("Vista previa del informe HTML"):
            b64 = base64.b64encode(html_rep.encode("utf-8")).decode("ascii")
            components.html(
                f'<iframe src="data:text/html;base64,{b64}" style="width:100%;height:600px;border:none;"></iframe>',
                height=620,
                scrolling=False,
            )


def _render_pestana_ruta4() -> None:
    st.header("2. Desarrollo del Reto — Plantilla Ruta 4 (Finanzas y Operaciones)")

    if DOC_SIPOC_POR_DEFECTO.exists():
        st.download_button(
            "Descargar documento base operativo (06_Descripcion_del_proceso_operativo_SIPOC.docx)",
            data=DOC_SIPOC_POR_DEFECTO.read_bytes(),
            file_name=DOC_SIPOC_POR_DEFECTO.name,
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    col_a, col_b, col_c = st.columns(3)
    nombre = col_a.text_input("Nombre completo", value="")
    correo = col_b.text_input("Correo electrónico", value="")
    cohorte = col_c.text_input("Grupo / Cohorte", value="G11")

    ctx = obtener_contexto_operativo()
    st.subheader("Contexto en Taranis Black — Ruta 4")
    st.markdown(f"- **Público destinatario:** {ctx['Público destinatario']}")
    st.markdown(f"- **Problema por resolver:** {ctx['Problema por resolver']}")

    st.subheader("Resumen ejecutivo para la CEO")
    st.info(obtener_resumen_ceo())

    st.subheader("Parte 1 · Base Estratégica Obligatoria (Ruta 0)")
    st.markdown("**Etapa 1 — AI Canvas e identificación de oportunidades**")
    st.dataframe(pd.DataFrame(obtener_ai_canvas()), width='stretch')

    st.markdown("**Etapa 2 — Priorización basada en datos y gestión del cambio**")
    prio = obtener_priorizacion_y_cambio()
    st.dataframe(prio["matriz"], width='stretch')
    for item_gc in prio["gestion_cambio"]:
        st.markdown(f"- {item_gc}")

    st.markdown("**Etapa 3 — Política de gobernanza, ética y cumplimiento**")
    gob = obtener_gobernanza_ia()
    st.markdown(f"- **Usos permitidos:** {gob['permitido']}")
    st.markdown(f"- **Usos prohibidos:** {gob['prohibido']}")
    st.markdown(f"- **Riesgos y protección de datos:** {gob['riesgos_datos']}")
    st.markdown(f"- **Comité y auditoría:** {gob['comite_auditoria']}")

    st.subheader("Parte 2 · Etapa 1: Matriz SIPOC y Diagnóstico Ishikawa (6M)")
    st.dataframe(obtener_matriz_sipoc(), width='stretch')

    st.markdown("**Diagrama de Ishikawa (6M)**")
    for factor, desc in obtener_ishikawa_6m().items():
        st.markdown(f"- **{factor}:** {desc}")

    st.markdown("**Las 3 causas principales**")
    for causa in obtener_tres_causas_principales():
        st.markdown(f"- {causa}")

    st.success(f"**Intervención prioritaria recomendada:** {obtener_intervencion_prioritaria()}")

    st.subheader("Parte 2 · Etapa 2: Panel Inteligente, Anomalías y Proyección Trimestral (USD)")
    with st.expander("Ver repositorio de Prompts utilizados (Prompts 01 a 11)"):
        for titulo_p, texto_p in PROMPTS_UTILIZADOS.items():
            st.markdown(f"**{titulo_p}**")
            st.code(texto_p, language="text")

    st.markdown("**Anomalías detectadas, causas, impacto financiero y validaciones**")
    st.dataframe(obtener_anomalias_detectadas(), width='stretch')

    st.markdown("**Proyección del próximo trimestre (T+1) — Escenarios de planificación (USD)**")
    st.dataframe(obtener_proyeccion_escenarios_usd(), width='stretch')

    for esc in obtener_detalle_escenarios():
        with st.expander(esc["Escenario"]):
            st.markdown(f"- **Método:** {esc['Método']}")
            st.markdown(f"- **Supuestos:** {esc['Supuestos']}")
            st.markdown(f"- **Riesgos principales:** {esc['Riesgos']}")

    st.markdown("**Análisis de sensibilidad (escenario Base)**")
    st.dataframe(obtener_sensibilidad_base_usd(), width='stretch')
    st.warning(obtener_conclusion_proyeccion())

    md_doc = exportar_plantilla_ruta4_markdown(nombre, correo, cohorte)
    pdf_doc = exportar_plantilla_ruta4_pdf(nombre, correo, cohorte)

    col_r1, col_r2 = st.columns(2)
    col_r1.download_button(
        "Descargar desarrollo Ruta 4 en PDF",
        data=pdf_doc,
        file_name="desarrollo_plantilla_ruta4_taranis_black.pdf",
        mime="application/pdf",
    )
    col_r2.download_button(
        "Descargar desarrollo Ruta 4 en Markdown (.md)",
        data=md_doc.encode("utf-8"),
        file_name="desarrollo_plantilla_ruta4_taranis_black.md",
        mime="text/markdown",
    )


st.set_page_config(
    page_title="Taranis Black | Finanzas y Ruta 4",
    page_icon=":material/analytics:",
    layout="wide",
)
st.title("Taranis Black — Tablero Financiero y Reto Ruta 4")
st.caption("Challenge ONE G11 — AI for Business · Especialización Finanzas y Operaciones")

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Tablero Financiero (Excel USD)",
        "Plantilla Ruta 4 (Desarrollo)",
        "Dashboard Ejecutivo",
        "Análisis Avanzado & ROI",
    ]
)
with tab1:
    _render_pestana_dashboard()
with tab2:
    _render_pestana_ruta4()
with tab3:
    render_pestana_dashboard_ejecutivo()
with tab4:
    render_pestana_analisis_avanzado()