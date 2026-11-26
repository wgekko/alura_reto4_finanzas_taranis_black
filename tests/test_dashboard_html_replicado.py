"""Pruebas para src.dashboard_html_replicado."""

from src.dashboard_ejecutivo import (
    construir_comparativo_periodo,
    construir_ranking_desviaciones,
    construir_tabla_escenarios_t1,
    construir_tabla_productos,
    construir_tabla_sensibilidad,
    fmt_k,
    obtener_valor_k,
)


def test_formato_y_periodos_html_replicado():
    assert fmt_k(13400.0) == "13,40 M"
    assert fmt_k(-1480.0) == "−1,48 M"
    assert fmt_k(450.12) == "450 k"

    anual_real_eb = obtener_valor_k("eb", "Anual", 1)
    t4_real_eb = obtener_valor_k("eb", "T4", 1)
    assert anual_real_eb > t4_real_eb

    comp_t4 = construir_comparativo_periodo("T4")
    assert len(comp_t4) == 7

    rk_anual = construir_ranking_desviaciones("Anual")
    assert len(rk_anual) == 13
    assert rk_anual.iloc[0]["#"] == 1

    assert len(construir_tabla_productos()) == 5
    assert len(construir_tabla_escenarios_t1()) == 8
    assert len(construir_tabla_sensibilidad()) == 5
