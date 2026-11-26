import unittest
from datetime import datetime, timezone
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from streamlit.testing.v1 import AppTest

from src.analisis_financiero import calcular_indicadores_dashboard
from src.reporte_financiero import (
    AVISO_RESPONSABILIDAD,
    generar_reporte_html,
    generar_reporte_pdf,
)


class VerificadorHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)


def _crear_comparativos():
    return pd.DataFrame(
        [
            {
                "Indicador": "TOTAL DE INGRESOS BRUTOS",
                "Categoría": "ingreso",
                "Período": "Anual",
                "Presupuestado (USD)": 1000.0,
                "Real (USD)": 900.0,
                "Desvío absoluto (USD)": -100.0,
                "Desvío porcentual (%)": -10.0,
                "Clasificación": "Desfavorable",
            },
            {
                "Indicador": "EBITDA",
                "Categoría": "resultado",
                "Período": "Anual",
                "Presupuestado (USD)": 200.0,
                "Real (USD)": 150.0,
                "Desvío absoluto (USD)": -50.0,
                "Desvío porcentual (%)": -25.0,
                "Clasificación": "Desfavorable",
            },
            {
                "Indicador": "Fletes y Logística",
                "Categoría": "gasto",
                "Período": "Anual",
                "Presupuestado (USD)": -100.0,
                "Real (USD)": -120.0,
                "Desvío absoluto (USD)": -20.0,
                "Desvío porcentual (%)": 20.0,
                "Clasificación": "Desfavorable",
            },
        ]
    )


class ReporteFinancieroTests(unittest.TestCase):
    def setUp(self):
        self.datos = _crear_comparativos()
        self.fecha_generacion = datetime(2026, 11, 5, 12, 0, tzinfo=timezone.utc)

    def test_reporte_refleja_metricas_del_dashboard_y_clasificacion(self):
        metricas_dashboard = calcular_indicadores_dashboard(
            self.datos, "Anual"
        )
        html = generar_reporte_html(
            self.datos,
            "planilla_original.xlsx",
            10.0,
            self.fecha_generacion,
        )

        self.assertIn("USD 900,00", html)
        self.assertIn("USD 1.000,00", html)
        self.assertIn("USD 150,00", html)
        self.assertIn("USD 120,00", html)
        self.assertIn("Desfavorable", html)
        clave_ingresos = (
            "Ingresos brutos" if "Ingresos brutos" in metricas_dashboard else "Ingresos"
        )
        self.assertEqual(
            metricas_dashboard[clave_ingresos]["Real (USD)"], 900.0
        )
        self.assertIn("05/11/2026", html)
        self.assertIn("planilla_original.xlsx", html)

    def test_reporte_pdf_se_genera_con_cabecera_valida(self):
        pdf_bytes = generar_reporte_pdf(
            self.datos,
            "planilla_original.xlsx",
            10.0,
            self.fecha_generacion,
        )
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertGreater(len(pdf_bytes), 1000)

    def test_reporte_respeta_el_conjunto_filtrado(self):
        filtrados = self.datos[self.datos["Indicador"].eq("EBITDA")]
        html = generar_reporte_html(
            filtrados, "origen.xlsx", 10.0, self.fecha_generacion
        )

        self.assertIn(">EBITDA<", html)
        self.assertNotIn("TOTAL DE INGRESOS BRUTOS", html)
        self.assertNotIn("Fletes y Logística", html)

    # def test_recomendaciones_dependen_de_las_alertas(self):
    #     html_con_alertas = generar_reporte_html(
    #         self.datos, "origen.xlsx", 10.0, self.fecha_generacion
    #     )
    #     html_sin_alertas = generar_reporte_html(
    #         self.datos, "origen.xlsx", 100.0, self.fecha_generacion
    #     )

    #     self.assertIn("Auditar fletes exprés", html_con_alertas)
    #     self.assertIn("Analizar la compresión del margen", html_con_alertas)
    #     self.assertNotIn("Auditar fletes exprés", html_sin_alertas)
    #     self.assertIn(
    #         "Ninguna recomendación específica fue justificada",
    #         html_sin_alertas,
    #     )
    def test_recomendaciones_dependen_de_las_alertas(self):
        html_con_alertas = generar_reporte_html(
            self.datos, "origen.xlsx", 10.0, self.fecha_generacion
        )
        html_sin_alertas = generar_reporte_html(
            self.datos, "origen.xlsx", 100.0, self.fecha_generacion
        )

        self.assertIn("Auditar contratos de fletes exprés", html_con_alertas)
        self.assertIn("Revisar compresión de margen operativo", html_con_alertas)
        self.assertNotIn("Auditar contratos de fletes exprés", html_sin_alertas)
        self.assertIn(
            "Sin recomendaciones activas para el filtro actual.",
            html_sin_alertas,
        )

    def test_html_escapa_contenido_de_planilla_y_nombre_de_archivo(self):
        datos = self.datos.iloc[[0]].copy()
        datos.loc[datos.index[0], "Indicador"] = '<script>alert("x")</script>'
        html = generar_reporte_html(
            datos,
            'archivo"><img src=x onerror=alert(1)>.xlsx',
            10.0,
            self.fecha_generacion,
        )

        self.assertNotIn("<script>alert", html)
        self.assertNotIn("<img src=x", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("&lt;img", html)

    def test_html_es_legible_y_valores_faltantes_se_marcan(self):
        ausente = self.datos.iloc[[0]].copy()
        ausente.loc[ausente.index[0], "Desvío porcentual (%)"] = None
        parcial = self.datos.iloc[[1]].copy()
        parcial.loc[parcial.index[0], "Real (USD)"] = None
        parcial.loc[parcial.index[0], "Desvío absoluto (USD)"] = None
        parcial.loc[parcial.index[0], "Desvío porcentual (%)"] = None
        datos = pd.concat([ausente, parcial], ignore_index=True)
        html = generar_reporte_html(
            datos, "origen.xlsx", 10.0, self.fecha_generacion
        )
        parser = VerificadorHTML()
        parser.feed(html)
        parser.close()

        self.assertIn("html", parser.tags)
        self.assertIn("table", parser.tags)
        self.assertIn("—", html)
        self.assertIn("EBITDA", html)
        self.assertIn(AVISO_RESPONSABILIDAD, html)

    def test_no_genera_reporte_vacio_o_sin_pares_comparables(self):
        with self.assertRaises(ValueError):
            generar_reporte_html(
                self.datos.iloc[0:0],
                "origen.xlsx",
                gerado_em=self.fecha_generacion,
            )

        with self.assertRaises(ValueError):
            generar_reporte_pdf(
                self.datos.iloc[0:0],
                "origen.xlsx",
                gerado_em=self.fecha_generacion,
            )

        datos_sin_pares = self.datos.iloc[[0]].copy()
        datos_sin_pares["Real (USD)"] = None
        with self.assertRaises(ValueError):
            generar_reporte_html(
                datos_sin_pares,
                "origen.xlsx",
                gerado_em=self.fecha_generacion,
            )

    def test_dashboard_expone_descarga_pdf_y_html_con_preview(self):
        workbook = Workbook()
        sheet = workbook.active
        sheet.append(
            [
                "Línea de producto",
                "Presupuestado anual (USD)",
                "Real anual (USD)",
            ]
        )
        sheet.append(["Producto de prueba", 100.0, 100.0])
        contenido = BytesIO()
        workbook.save(contenido)

        app_path = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(app_path)).run()
        app.file_uploader[0].set_value(
            (
                "datos.xlsx",
                contenido.getvalue(),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        ).run()

        self.assertFalse(app.exception)
        botones = app.get("download_button")
        etiquetas = [b.label for b in botones]
        self.assertIn("Descargar Informe Ejecutivo en PDF", etiquetas)
        self.assertIn("Descargar Informe Ejecutivo en HTML", etiquetas)


if __name__ == "__main__":
    unittest.main()
