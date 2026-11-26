"""Pruebas para el módulo src.ruta4_reto."""

import pandas as pd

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


def test_estructura_y_contenido_ruta4():
    assert len(PROMPTS_UTILIZADOS) == 11
    assert "Taranis Black" in obtener_resumen_ceo()
    assert len(obtener_ai_canvas()) == 3

    prio = obtener_priorizacion_y_cambio()
    assert isinstance(prio["matriz"], pd.DataFrame)
    assert len(prio["gestion_cambio"]) >= 2

    gob = obtener_gobernanza_ia()
    assert "25.326" in gob["riesgos_datos"]

    sipoc = obtener_matriz_sipoc()
    assert len(sipoc) == 5

    ishikawa = obtener_ishikawa_6m()
    assert len(ishikawa) == 6
    assert len(obtener_tres_causas_principales()) == 3
    assert len(obtener_intervencion_prioritaria()) > 20

    anomalias = obtener_anomalias_detectadas()
    assert len(anomalias) >= 6

    proy = obtener_proyeccion_escenarios_usd()
    assert {"Concepto (USD)", "T4 Real", "Conservador", "Base", "Optimista"}.issubset(proy.columns)

    assert len(obtener_detalle_escenarios()) == 3
    assert len(obtener_sensibilidad_base_usd()) == 5
    assert "Aviso de rigor" in obtener_conclusion_proyeccion()


def test_exportaciones_markdown_y_pdf():
    md = exportar_plantilla_ruta4_markdown("Walter Gomez", "walter@ejemplo.com", "G11")
    assert "CHALLENGE ONE G11" in md
    assert "Walter Gomez" in md

    pdf_bytes = exportar_plantilla_ruta4_pdf("Walter Gomez", "walter@ejemplo.com", "G11")
    assert isinstance(pdf_bytes, (bytes, bytearray))
    assert pdf_bytes[:4] == b"%PDF"
