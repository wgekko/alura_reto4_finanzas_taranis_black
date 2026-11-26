"""Generación de informes ejecutivos financieros en HTML y PDF (en español y USD)."""

from datetime import datetime
from html import escape
from typing import Any

import pandas as pd
from fpdf import FPDF

from src.analisis_financiero import (
    calcular_indicadores_dashboard,
    generar_recomendaciones,
    identificar_alertas,
)
from src.formato import formatear_moneda, formatear_porcentaje

COLUMNAS_OBLIGATORIAS = {
    "Indicador",
    "Categoría",
    "Período",
    "Presupuestado (USD)",
    "Real (USD)",
    "Desvío absoluto (USD)",
    "Desvío porcentual (%)",
    "Clasificación",
}

AVISO_RESPONSABILIDAD = (
    "Este informe fue generado a partir de los datos financieros cargados. "
    "Las alertas y recomendaciones aplican reglas financieras parametrizadas y "
    "requieren validación de un responsable humano (Human-in-the-Loop)."
)


def limpiar_texto_pdf(texto: str) -> str:
    """Normaliza símbolos para compatibilidad con fuentes estándar del PDF."""
    reemplazos = {
        "—": "-",
        "–": "-",
        "•": "*",
        "“": '"',
        "”": '"',
        "’": "'",
        "≥": ">=",
        "≤": "<=",
    }
    for orig, dest in reemplazos.items():
        texto = texto.replace(orig, dest)
    return texto.encode("latin-1", "replace").decode("latin-1")


def generar_reporte_pdf(
    datos: pd.DataFrame,
    nombre_planilla: str,
    limite_porcentual: float = 10.0,
    gerado_em: datetime | None = None,
) -> bytes:
    """Genera un informe ejecutivo descargable en formato PDF."""
    faltantes = COLUMNAS_OBLIGATORIAS.difference(datos.columns)
    if faltantes:
        raise ValueError(
            "Faltan columnas obligatorias en la tabla: "
            + ", ".join(sorted(faltantes))
        )

    comparables = datos.dropna(subset=["Presupuestado (USD)", "Real (USD)"])
    if comparables.empty:
        raise ValueError(
            "No hay comparativos válidos con presupuesto y real para generar el PDF."
        )

    momento = gerado_em or datetime.now().astimezone()
    fecha_str = momento.astimezone().strftime("%d/%m/%Y %H:%M")
    periodos = datos["Período"].dropna().drop_duplicates().astype(str).tolist()
    periodo_str = ", ".join(periodos)
    alertas = identificar_alertas(datos, limite_porcentual)
    recomendaciones = generar_recomendaciones(alertas)

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    pdf.set_fill_color(24, 59, 91)
    pdf.rect(0, 0, 297, 26, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_xy(12, 6)
    pdf.cell(
        0,
        7,
        limpiar_texto_pdf("TARANIS BLACK - INFORME EJECUTIVO DE ANÁLISIS FINANCIERO (USD)"),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_font("Helvetica", "", 9)
    pdf.set_x(12)
    pdf.cell(
        0,
        6,
        limpiar_texto_pdf(
            f"Challenge ONE G11 · Ruta 4 | Archivo: {nombre_planilla} | "
            f"Períodos: {periodo_str} | Umbral alerta: {limite_porcentual:.0f}% | Fecha: {fecha_str}"
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.set_y(31)
    pdf.set_text_color(35, 48, 68)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, limpiar_texto_pdf("1. Resumen Ejecutivo"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(
        0,
        5,
        limpiar_texto_pdf(
            f"Registros analizados: {len(comparables)} | "
            f"Alertas desfavorables (>= {limite_porcentual:.0f}%): {len(alertas)}."
        ),
    )

    for p in periodos[:2]:
        metricas = calcular_indicadores_dashboard(datos, p)
        if metricas:
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 9.5)
            pdf.cell(
                0,
                6,
                limpiar_texto_pdf(f"Indicadores clave - Período {p}:"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font("Helvetica", "", 8.5)
            for nombre, v in metricas.items():
                linea_kpi = (
                    f"  * {nombre}: Real {formatear_moneda(v['Real (USD)'])} | "
                    f"Presup. {formatear_moneda(v['Presupuestado (USD)'])} | "
                    f"Desvío {formatear_moneda(v['Desvío absoluto (USD)'])} "
                    f"({formatear_porcentaje(v['Desvío porcentual (%)'])})"
                )
                pdf.cell(0, 5, limpiar_texto_pdf(linea_kpi), new_x="LMARGIN", new_y="NEXT")

    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(
        0,
        7,
        limpiar_texto_pdf("2. Detalle Comparativo Presupuestado vs. Real (USD)"),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    anchos = [80, 22, 17, 32, 32, 32, 22, 24]
    headers = [
        "Indicador",
        "Categoría",
        "Período",
        "Presup. (USD)",
        "Real (USD)",
        "Desvío (USD)",
        "Var. (%)",
        "Estado",
    ]
    pdf.set_fill_color(36, 76, 112)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    for ancho, h in zip(anchos, headers):
        pdf.cell(ancho, 6, limpiar_texto_pdf(h), border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 7.5)
    for idx, (_, fila) in enumerate(datos.iterrows()):
        es_desf = str(fila["Clasificación"]) == "Desfavorable"
        if es_desf:
            pdf.set_fill_color(255, 232, 232)
            pdf.set_text_color(158, 41, 41)
        else:
            if idx % 2:
                pdf.set_fill_color(247, 249, 251)
            else:
                pdf.set_fill_color(255, 255, 255)
            pdf.set_text_color(35, 48, 68)

        ind_txt = str(fila["Indicador"])
        if len(ind_txt) > 52:
            ind_txt = ind_txt[:49] + "..."

        valores = [
            ind_txt,
            str(fila["Categoría"]),
            str(fila["Período"]),
            formatear_moneda(fila["Presupuestado (USD)"]),
            formatear_moneda(fila["Real (USD)"]),
            formatear_moneda(fila["Desvío absoluto (USD)"]),
            formatear_porcentaje(fila["Desvío porcentual (%)"]),
            str(fila["Clasificación"]),
        ]
        alineaciones = ["L", "C", "C", "R", "R", "R", "R", "C"]
        for ancho, val, al in zip(anchos, valores, alineaciones):
            pdf.cell(ancho, 5.5, limpiar_texto_pdf(val), border=1, fill=True, align=al)
        pdf.ln()

    pdf.ln(3)
    pdf.set_text_color(35, 48, 68)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(
        0,
        7,
        limpiar_texto_pdf("3. Alertas y Recomendaciones"),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_font("Helvetica", "", 8.5)
    if alertas.empty:
        pdf.cell(
            0,
            5,
            limpiar_texto_pdf("No se registraron desvíos desfavorables sobre el umbral."),
            new_x="LMARGIN",
            new_y="NEXT",
        )
    else:
        for _, a in alertas.head(8).iterrows():
            txt = (
                f"[{a['Gravedad']}] {a['Indicador']} ({a['Período']}): "
                f"Desvío de {formatear_moneda(a['Desvío absoluto (USD)'])} "
                f"({formatear_porcentaje(a['Desvío porcentual (%)'])})"
            )
            pdf.cell(0, 5, limpiar_texto_pdf(txt), new_x="LMARGIN", new_y="NEXT")
    
    if recomendaciones:
        pdf.ln(2)

        # Título de recomendaciones.
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(pdf.l_margin)

        pdf.multi_cell(
            pdf.epw,
            5,
            limpiar_texto_pdf("Sugerencias para revisión humana:"),
            new_x="LMARGIN",
            new_y="NEXT",
        )

        # Texto de recomendaciones.
        pdf.set_font("Helvetica", "", 8.5)

        for rec in recomendaciones:
            texto = limpiar_texto_pdf(str(rec))

            # Normalizar espacios y eliminar saltos problemáticos.
            texto = " ".join(texto.split())

            if not texto:
                continue

            # Comenzar siempre desde el margen izquierdo.
            pdf.set_x(pdf.l_margin)

            pdf.multi_cell(
                pdf.epw,
                4.8,
                "- " + texto,
                new_x="LMARGIN",
                new_y="NEXT",
            )

    # Aviso de responsabilidad.
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 7.5)
    pdf.set_text_color(90, 105, 120)
    pdf.set_x(pdf.l_margin)

    pdf.multi_cell(
        pdf.epw,
        4.2,
        limpiar_texto_pdf(AVISO_RESPONSABILIDAD),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    return bytes(pdf.output())





def generar_reporte_html(
    datos: pd.DataFrame,
    nombre_planilha: str,
    limite_porcentual: float = 10.0,
    gerado_em: datetime | None = None,
) -> str:
    """Genera un informe ejecutivo HTML a partir de los datos filtrados."""
    faltantes = COLUMNAS_OBLIGATORIAS.difference(datos.columns)
    if faltantes:
        raise ValueError(
            "Faltan columnas obligatorias en la tabla: "
            + ", ".join(sorted(faltantes))
        )

    comparables = datos.dropna(subset=["Presupuestado (USD)", "Real (USD)"])
    if comparables.empty:
        raise ValueError(
            "No hay comparativos válidos con presupuesto y real para generar el informe."
        )

    momento = gerado_em or datetime.now().astimezone()
    fecha_str = momento.astimezone().strftime("%d/%m/%Y %H:%M:%S %Z")
    periodos = datos["Período"].dropna().drop_duplicates().astype(str).tolist()
    periodo_str = ", ".join(periodos)
    alertas = identificar_alertas(datos, limite_porcentual)
    recomendaciones = generar_recomendaciones(alertas)

    indicadores_por_periodo = []
    for p in periodos:
        metricas = calcular_indicadores_dashboard(datos, p)
        if metricas:
            indicadores_por_periodo.append((p, metricas))

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Informe Ejecutivo Financiero — Taranis Black (Ruta 4)</title>
  <style>
    :root {{ color-scheme: light; font-family: Arial, Helvetica, sans-serif; }}
    body {{ margin: 0; background: #f3f6fa; color: #233044; line-height: 1.5; }}
    main {{ max-width: 1180px; margin: 32px auto; padding: 36px; background: #fff;
            box-shadow: 0 4px 24px #172b4d18; }}
    header {{ border-bottom: 4px solid #244c70; padding-bottom: 18px; }}
    h1 {{ margin: 0; color: #183b5b; font-size: 28px; }}
    h2 {{ color: #244c70; margin-top: 28px; border-bottom: 1px solid #d8e0e8; padding-bottom: 8px; }}
    .metadata {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
                 gap: 12px; margin-top: 18px; }}
    .metadata div, .metric {{ padding: 14px; background: #f3f6fa; border-radius: 6px; }}
    .label {{ display: block; color: #5b6b7b; font-size: 12px; text-transform: uppercase; }}
    .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; }}
    table {{ width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 13px; }}
    th, td {{ border: 1px solid #d8e0e8; padding: 8px 10px; text-align: left; }}
    th {{ background: #244c70; color: #fff; }}
    tbody tr:nth-child(even) {{ background: #f7f9fb; }}
    .desfavorable {{ color: #9e2929; font-weight: 700; }}
    .favorable {{ color: #236b43; font-weight: 700; }}
    .alerta {{ border-left: 4px solid #c94c4c; background: #fff3f1; margin: 10px 0; padding: 12px 16px; }}
    .gravedad-alta {{ border-color: #9e2929; }}
    .nota {{ margin-top: 32px; padding: 16px; background: #eef3f8; border-left: 4px solid #557b9b; font-size: 13px; }}
  </style>
</head>
<body>
<main>
  <header>
    <p class="label">Taranis Black — Challenge ONE G11 · Ruta 4 (Finanzas y Operaciones)</p>
    <h1>Informe Ejecutivo de Análisis Presupuestario (USD)</h1>
    <div class="metadata">
      <div><span class="label">Fecha de generación</span>{escape(fecha_str)}</div>
      <div><span class="label">Período analizado</span>{escape(periodo_str)}</div>
      <div><span class="label">Planilla utilizada</span>{escape(str(nombre_planilha))}</div>
      <div><span class="label">Umbral de alerta</span>{formatear_porcentaje(limite_porcentual)}</div>
    </div>
  </header>
  <section>
    <h2>1. Resumen ejecutivo e indicadores</h2>
    {_generar_resumo(datos, alertas)}
    {_generar_metricas(indicadores_por_periodo)}
  </section>
  <section>
    <h2>2. Análisis Presupuestado vs. Real (USD)</h2>
    {_generar_tabla(datos)}
  </section>
  <section>
    <h2>3. Alertas financieras</h2>
    {_generar_tabla_alertas(alertas, limite_porcentual)}
  </section>
  <section>
    <h2>4. Recomendaciones para revisión humana</h2>
    {_generar_recomendaciones(recomendaciones)}
  </section>
  <footer class="nota">{escape(AVISO_RESPONSABILIDAD)}</footer>
</main>
</body>
</html>"""


def _generar_resumo(datos: pd.DataFrame, alertas: pd.DataFrame) -> str:
    partes = ["<p>Comparativos filtrados sin mezclar períodos distintos.</p>"]
    desf = datos[datos["Clasificación"].eq("Desfavorable")].dropna(
        subset=["Desvío absoluto (USD)"]
    )
    if not desf.empty:
        top3 = desf.assign(_mag=desf["Desvío absoluto (USD)"].abs()).nlargest(3, "_mag")
        items = "".join(
            f"<li>{escape(str(r['Indicador']))} ({escape(str(r['Período']))}): "
            f"{formatear_moneda(r['Desvío absoluto (USD)'])} "
            f"({formatear_porcentaje(r['Desvío porcentual (%)'])})</li>"
            for _, r in top3.iterrows()
        )
        partes.append(f"<p>Principales desvíos desfavorables:</p><ul>{items}</ul>")
    partes.append(f"<p>Total de alertas sobre el umbral: <strong>{len(alertas)}</strong>.</p>")
    return "\n".join(partes)


def _generar_metricas(
    indicadores_por_periodo: list[tuple[str, dict[str, dict[str, Any]]]],
) -> str:
    if not indicadores_por_periodo:
        return "<p>Seleccione un único período para visualizar tarjetas de indicadores resumen.</p>"
    bloques = []
    for periodo, metricas in indicadores_por_periodo:
        bloques.append(f'<h3>Período {escape(periodo)}</h3><div class="metrics">')
        for nombre, v in metricas.items():
            if nombre == "Mayor desvío absoluto":
                titulo = f"Mayor desvío absoluto — {v['Indicador']}"
                principal = formatear_moneda(
                    abs(v["Desvío absoluto (USD)"])
                    if pd.notna(v["Desvío absoluto (USD)"])
                    else None
                )
            else:
                titulo = f"{nombre} — Real"
                principal = formatear_moneda(v["Real (USD)"])
            bloques.append(
                '<div class="metric">'
                f'<span class="label">{escape(str(titulo))}</span>'
                f"<strong>{principal}</strong><br>"
                f"Presupuestado: {formatear_moneda(v['Presupuestado (USD)'])}<br>"
                f"Desvío: {formatear_moneda(v['Desvío absoluto (USD)'])} "
                f"({formatear_porcentaje(v['Desvío porcentual (%)'])})"
                "</div>"
            )
        bloques.append("</div>")
    return "\n".join(bloques)


def _generar_tabla(datos: pd.DataFrame) -> str:
    cab = [
        "Indicador",
        "Categoría",
        "Período",
        "Presupuestado (USD)",
        "Real (USD)",
        "Desvío abs. (USD)",
        "Desvío (%)",
        "Clasificación",
    ]
    filas = []
    for _, r in datos.iterrows():
        cls = {"Desfavorable": "desfavorable", "Favorable": "favorable"}.get(
            str(r["Clasificación"]), ""
        )
        celdas = [
            escape(str(r["Indicador"])),
            escape(str(r["Categoría"])),
            escape(str(r["Período"])),
            formatear_moneda(r["Presupuestado (USD)"]),
            formatear_moneda(r["Real (USD)"]),
            formatear_moneda(r["Desvío absoluto (USD)"]),
            formatear_porcentaje(r["Desvío porcentual (%)"]),
            f'<span class="{cls}">{escape(str(r["Clasificación"]))}</span>',
        ]
        filas.append("<tr>" + "".join(f"<td>{c}</td>" for c in celdas) + "</tr>")
    return (
        "<table><thead><tr>"
        + "".join(f"<th>{escape(h)}</th>" for h in cab)
        + "</tr></thead><tbody>"
        + "".join(filas)
        + "</tbody></table>"
    )


def _generar_tabla_alertas(alertas: pd.DataFrame, limite: float) -> str:
    if alertas.empty:
        return f"<p>Ningún desvío desfavorable alcanzó el umbral de {formatear_porcentaje(limite)}.</p>"
    bloques = []
    for _, a in alertas.iterrows():
        grav = str(a["Gravedad"])
        cls = "gravedad-alta" if grav == "Alta" else ""
        bloques.append(
            f'<div class="alerta {cls}"><strong>{escape(str(a["Indicador"]))} '
            f"— {escape(str(a['Período']))} ({escape(grav)})</strong><br>"
            f"Desvío: {formatear_moneda(a['Desvío absoluto (USD)'])} "
            f"({formatear_porcentaje(a['Desvío porcentual (%)'])})</div>"
        )
    return "".join(bloques)


def _generar_recomendaciones(recs: list[str]) -> str:
    if not recs:
        return "<p>Sin recomendaciones activas para el filtro actual.</p>"
    return "<ul>" + "".join(f"<li>{escape(x)}</li>" for x in recs) + "</ul>"