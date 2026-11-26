"""Pruebas unitarias para src.analisis_financiero."""

import pandas as pd
import pytest

from src.analisis_financiero import (
    FormatoComparativoNoSoportado,
    calcular_desvios,
    calcular_indicadores_dashboard,
    clasificar_desvio,
    generar_recomendaciones,
    identificar_alertas,
    preparar_comparativos,
)


def test_calcular_desvios_basico():
    presup = pd.Series([1000.0, 500.0])
    real = pd.Series([800.0, 650.0])
    res = calcular_desvios(presup, real)

    assert res["Desvío absoluto (USD)"].tolist() == [-200.0, 150.0]
    assert res["Desvío porcentual (%)"].tolist() == pytest.approx([-20.0, 30.0])


def test_clasificar_desvio_ingreso_gasto_resultado():
    assert clasificar_desvio(100.0, "ingreso") == "Favorable"
    assert clasificar_desvio(-100.0, "ingreso") == "Desfavorable"
    assert clasificar_desvio(100.0, "resultado") == "Favorable"
    assert clasificar_desvio(-100.0, "resultado") == "Desfavorable"
    # En gastos con signo negativo en planilla: real más negativo (-200 vs -100) => desvío -100 => Desfavorable
    assert clasificar_desvio(-100.0, "gasto", presupuestado=-100.0, real=-200.0) == "Desfavorable"
    assert clasificar_desvio(50.0, "gasto", presupuestado=-100.0, real=-50.0) == "Favorable"


def test_preparar_comparativos_estructura_contable():
    df = pd.DataFrame(
        {
            "Estructura Contabil": [
                "1 Ingresos",
                "Total de Ingresos Brutos",
                "Ingresos Operativos Netos",
                "Lucro Bruto",
                "2 Costos y Gastos",
                "Fletes y Logística",
                "EBITDA Resultado Operativo antes de Juros Imp",
                "Lucro Liquido del Exercicio",
            ],
            "T1 Presupuestado": [None, 1000.0, 900.0, 500.0, None, -50.0, 200.0, 120.0],
            "T1 Real": [None, 950.0, 850.0, 450.0, None, -80.0, 150.0, 90.0],
        }
    )
    comp = preparar_comparativos(df)
    assert not comp.empty
    assert set(comp["Período"]) == {"T1"}

    metricas = calcular_indicadores_dashboard(comp, "T1")
    assert "Ingresos brutos" in metricas
    assert "Lucro bruto" in metricas
    assert "EBITDA" in metricas
    assert "Margen EBITDA (%)" in metricas
    assert "Lucro líquido" in metricas


def test_preparar_comparativos_formato_no_soportado():
    df_operativo = pd.DataFrame({"Cuello de botella": ["Aprobación crédito"], "Horas": [48]})
    with pytest.raises(FormatoComparativoNoSoportado):
        preparar_comparativos(df_operativo)


def test_alertas_y_recomendaciones():
    tabla = pd.DataFrame(
        {
            "Indicador": ["Fletes y logística", "Lucro bruto"],
            "Categoría": ["gasto", "resultado"],
            "Período": ["T4", "T4"],
            "Presupuestado (USD)": [-680.0, 5644.0],
            "Real (USD)": [-1220.0, 4872.0],
            "Desvío absoluto (USD)": [-540.0, -772.0],
            "Desvío porcentual (%)": [-79.41, -13.68],
            "Clasificación": ["Desfavorable", "Desfavorable"],
        }
    )
    alertas = identificar_alertas(tabla, limite_porcentual=10.0)
    assert len(alertas) == 1
    assert alertas.iloc[0]["Gravedad"] == "Alta"

    recs = generar_recomendaciones(alertas)
    assert any("fletes" in r.lower() or "cif/fob" in r.lower() for r in recs)
