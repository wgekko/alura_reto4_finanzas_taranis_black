"""Lectura de planillas y cálculos comparativos financieros (USD)."""

import re
import unicodedata
from io import BytesIO

import pandas as pd

COLUMNAS_COMPARATIVO = [
    "Indicador",
    "Categoría",
    "Período",
    "Presupuestado (USD)",
    "Real (USD)",
    "Desvío absoluto (USD)",
    "Desvío porcentual (%)",
    "Clasificación",
]

PERIODOS_RESULTADOS = ["T1", "T2", "T3", "T4", "Anual"]


class FormatoComparativoNoSoportado(ValueError):
    """Indica que la pestaña no contiene pares reconocibles de presupuesto y real."""


def listar_pestanas_excel(contenido: bytes) -> list[str]:
    """Devuelve los nombres de las pestañas de un archivo Excel (.xlsx)."""
    if not contenido:
        raise ValueError("El archivo recibido está vacío.")

    with pd.ExcelFile(BytesIO(contenido), engine="openpyxl") as planilla:
        return planilla.sheet_names


def leer_pestana_excel(contenido: bytes, nombre_pestana: str) -> pd.DataFrame:
    """Lee una pestaña seleccionada y devuelve sus datos sin modificarlos."""
    if not contenido:
        raise ValueError("El archivo recibido está vacío.")

    return pd.read_excel(
        BytesIO(contenido),
        sheet_name=nombre_pestana,
        engine="openpyxl",
    )


def calcular_desvios(presupuestado: pd.Series, real: pd.Series) -> pd.DataFrame:
    """Calcula desvíos absolutos y porcentuales preservando valores faltantes."""
    presup_num = _convertir_a_numerico(presupuestado, "Presupuestado")
    real_num = _convertir_a_numerico(real, "Real")

    desvio = real_num - presup_num
    denominador = presup_num.where(presup_num.ne(0))
    porcentaje = (desvio.div(denominador) * 100).where(
        presup_num.notna() & real_num.notna()
    )
    return pd.DataFrame(
        {
            "Desvío absoluto (USD)": desvio,
            "Desvío porcentual (%)": porcentaje,
        }
    )


def clasificar_desvio(
    desvio: float,
    categoria: str,
    presupuestado: float | None = None,
    real: float | None = None,
) -> str:
    """Clasifica el desvío según naturaleza y signo contable del indicador."""
    if pd.isna(desvio):
        return "Sin comparativo"
    if desvio == 0:
        return "Neutro"

    cat = _normalizar_texto(categoria)
    if cat not in {"ingreso", "gasto", "resultado"}:
        return "No clasificado"

    if cat in {"ingreso", "resultado"}:
        return "Favorable" if desvio > 0 else "Desfavorable"

    if presupuestado is not None and real is not None:
        if pd.notna(presupuestado) and pd.notna(real):
            if presupuestado * real < 0:
                return "No clasificado"
            if presupuestado < 0:
                return "Desfavorable" if desvio < 0 else "Favorable"
            if presupuestado > 0:
                return "Desfavorable" if desvio > 0 else "Favorable"

    return "Desfavorable"


def preparar_comparativos(datos: pd.DataFrame) -> pd.DataFrame:
    """Convierte una pestaña de resultados o productos en comparativos sin agregar filas."""
    if datos.empty:
        return pd.DataFrame(columns=COLUMNAS_COMPARATIVO)

    col_estructura = _encontrar_columna(datos, "estructura contabil") or _encontrar_columna(
        datos, "estructura contable"
    )
    col_producto = _encontrar_columna(datos, "linea de producto")

    if col_estructura is not None:
        filas = _extraer_filas_resultados(datos, col_estructura)
    elif col_producto is not None:
        filas = _extraer_filas_producto(datos, col_producto)
    else:
        raise FormatoComparativoNoSoportado(
            "La pestaña no contiene una estructura de presupuesto vs. real "
            "reconocida (disponible para resultados trimestrales e ingresos por producto)."
        )

    if not filas:
        return pd.DataFrame(columns=COLUMNAS_COMPARATIVO)

    tabla = pd.DataFrame(filas)
    desvios = calcular_desvios(tabla["Presupuestado (USD)"], tabla["Real (USD)"])
    tabla["Desvío absoluto (USD)"] = desvios["Desvío absoluto (USD)"]
    tabla["Desvío porcentual (%)"] = desvios["Desvío porcentual (%)"]
    tabla["Clasificación"] = [
        clasificar_desvio(desvio, categoria, presup, real)
        for desvio, categoria, presup, real in zip(
            tabla["Desvío absoluto (USD)"],
            tabla["Categoría"],
            tabla["Presupuestado (USD)"],
            tabla["Real (USD)"],
        )
    ]
    return tabla[COLUMNAS_COMPARATIVO]


def obtener_indicadores_resumen(tabla: pd.DataFrame, periodo: str) -> pd.DataFrame:
    """Devuelve totales explícitos de la planilla sin sumarlos a sus componentes."""
    resumenes = {
        "total de ingresos brutos": "Ingresos brutos totales",
        "ingresos operativos netos": "Ingresos operativos netos",
        "lucro bruto": "Lucro bruto",
        "ebitda resultado operativo antes de juros imp": "EBITDA operativo",
        "lucro liquido del exercicio": "Lucro líquido del ejercicio",
        "total taranis black": "Ingresos totales por línea de producto",
    }
    filas_resumen = []

    for indicador_norm, nombre_visible in resumenes.items():
        coincidencias = tabla[
            (tabla["Período"] == periodo)
            & tabla["Indicador"].map(_normalizar_texto).eq(indicador_norm)
        ]
        if (
            len(coincidencias) == 1
            and coincidencias["Presupuestado (USD)"].notna().all()
            and coincidencias["Real (USD)"].notna().all()
        ):
            fila = coincidencias.iloc[0].copy()
            fila["Indicador"] = nombre_visible
            filas_resumen.append(fila)

    return pd.DataFrame(filas_resumen, columns=COLUMNAS_COMPARATIVO)


# def identificar_alertas(
#     tabla: pd.DataFrame, limite_porcentual: float = 10.0
# ) -> pd.DataFrame:
#     """Identifica alertas desfavorables que alcanzan o superan el umbral porcentual."""
#     if limite_porcentual < 0:
#         raise ValueError("El límite porcentual no puede ser negativo.")

#     columnas_alerta = [
#         "Indicador",
#         "Categoría",
#         "Período",
#         "Presupuestado (USD)",
#         "Real (USD)",
#         "Desvío absoluto (USD)",
#         "Desvío porcentual (%)",
#         "Clasificación",
#         "Gravedad",
#     ]
#     if tabla.empty:
#         return pd.DataFrame(columns=columnas_alerta)

#     indicadores_norm = tabla["Indicador"].map(_normalizar_texto)
#     es_ebitda = indicadores_norm.str.contains("ebitda", regex=False)
#     elegibles = tabla["Categoría"].isin(["ingreso", "gasto"]) | es_ebitda
#     desfavorables = tabela["Classificação"].eq("Desfavorable") if "Classificação" in tabla.columns else tabla["Clasificación"].eq("Desfavorable")
#     porcentajes = pd.to_numeric(tabela["Desvío porcentual (%)"], errors="coerce")
#     alcanza_limite = percentuais = porcentajes.abs().ge(limite_porcentual)

#     alertas = tabla.loc[elegibles & desfavorables & alcanza_limite].copy()
#     alertas["Gravedad"] = (
#         porcentajes.loc[alertas.index]
#         .abs()
#         .ge(limite_porcentual * 2)
#         .map({True: "Alta", False: "Atención"})
#     )
#     return alertas[columnas_alerta].sort_values(
#         "Desvío porcentual (%)",
#         key=lambda valores: valores.abs(),
#         ascending=False,
#     )
def identificar_alertas(
    tabla: pd.DataFrame, limite_porcentual: float = 10.0
) -> pd.DataFrame:
    """Identifica alertas desfavorables que alcanzan o superan el umbral porcentual."""
    if limite_porcentual < 0:
        raise ValueError("El límite porcentual no puede ser negativo.")

    columnas_alerta = [
        "Indicador",
        "Categoría",
        "Período",
        "Presupuestado (USD)",
        "Real (USD)",
        "Desvío absoluto (USD)",
        "Desvío porcentual (%)",
        "Clasificación",
        "Gravedad",
    ]
    if tabla.empty:
        return pd.DataFrame(columns=columnas_alerta)

    indicadores_norm = tabla["Indicador"].map(_normalizar_texto)
    es_ebitda = indicadores_norm.str.contains("ebitda", regex=False)
    elegibles = tabla["Categoría"].isin(["ingreso", "gasto"]) | es_ebitda
    desfavorables = tabla["Clasificación"].eq("Desfavorable")
    porcentajes = pd.to_numeric(tabla["Desvío porcentual (%)"], errors="coerce")
    alcanza_limite = porcentajes.abs().ge(limite_porcentual)

    alertas = tabla.loc[elegibles & desfavorables & alcanza_limite].copy()
    alertas["Gravedad"] = (
        porcentajes.loc[alertas.index]
        .abs()
        .ge(limite_porcentual * 2)
        .map({True: "Alta", False: "Atención"})
    )
    return alertas[columnas_alerta].sort_values(
        "Desvío porcentual (%)",
        key=lambda valores: valores.abs(),
        ascending=False,
    )


def generar_recomendaciones(alertas: pd.DataFrame) -> list[str]:
    """Genera sugerencias estructuradas para revisión humana a partir de alertas."""
    if alertas.empty:
        return []

    indicadores = alertas["Indicador"].map(_normalizar_texto)
    recomendaciones = []
    reglas = [
        (
            ("frete", "flete", "logistica", "reentrega", "cancelaciones"),
            "Auditar contratos de fletes exprés, reglas CIF/FOB y despacho en centro de distribución para reducir sobrecostos logísticos y cancelaciones.",
        ),
        (
            ("pdd", "inadimplencia", "deudores", "credito"),
            "Implementar scoring crediticio automatizado y alertas tempranas de cobranza B2B para contener la provisión por incobrables.",
        ),
        (
            ("legados", "administrativos", "facturacion", "boletos"),
            "Automatizar lectura de órdenes/facturas y conciliar catálogos de precios para eliminar retrabajos y cierres tardíos.",
        ),
        (
            ("ebitda", "lucro", "utilidad"),
            "Revisar compresión de margen operativo por sobrecostos logísticos, incobrabilidad y desvíos en líneas B2B.",
        ),
    ]
    for terminos, recomendacion in reglas:
        if indicadores.map(lambda ind: any(t in ind for t in terminos)).any():
            recomendaciones.append(recomendacion)
    return recomendaciones


def calcular_indicadores_dashboard(
    tabela: pd.DataFrame, periodo: str
) -> dict[str, dict[str, object]]:
    """Calcula KPIs del período incluyendo Ingresos, Lucro bruto, EBITDA, Margen EBITDA y Lucro líquido."""
    datos = tabela[tabela["Período"].eq(periodo)]
    metricas: dict[str, dict[str, object]] = {}
    resumenes = obtener_indicadores_resumen(datos, periodo)

    ingresos = resumenes[
        resumenes["Indicador"].isin(
            ["Ingresos brutos totales", "Ingresos totales por línea de producto"]
        )
    ]
    if len(ingresos) == 1:
        metricas["Ingresos brutos"] = _valores_metrica(ingresos.iloc[0])

    lucro_bruto = resumenes[resumenes["Indicador"].eq("Lucro bruto")]
    if len(lucro_bruto) == 1:
        metricas["Lucro bruto"] = _valores_metrica(lucro_bruto.iloc[0])

    ebitdas = datos[
        datos["Indicador"].map(_normalizar_texto).str.contains("ebitda", regex=False)
    ]
    if len(ebitdas) == 1:
        metricas["EBITDA"] = _valores_metrica(ebitdas.iloc[0])

    netos = resumenes[resumenes["Indicador"].eq("Ingresos operativos netos")]
    if len(ebitdas) == 1 and len(netos) == 1:
        eb_p = float(ebitdas.iloc[0]["Presupuestado (USD)"])
        eb_r = float(ebitdas.iloc[0]["Real (USD)"])
        nt_p = float(netos.iloc[0]["Presupuestado (USD)"])
        nt_r = float(netos.iloc[0]["Real (USD)"])
        if nt_p != 0 and nt_r != 0:
            margen_p = (eb_p / nt_p) * 100.0
            margen_r = (eb_r / nt_r) * 100.0
            metricas["Margen EBITDA (%)"] = {
                "Indicador": "Margen EBITDA (s/ ingresos netos)",
                "Presupuestado (USD)": margen_p,
                "Real (USD)": margen_r,
                "Desvío absoluto (USD)": margen_r - margen_p,
                "Desvío porcentual (%)": margen_r - margen_p,
                "es_porcentaje": True,
            }

    lucro_liq = resumenes[resumenes["Indicador"].eq("Lucro líquido del ejercicio")]
    if len(lucro_liq) == 1:
        metricas["Lucro líquido"] = _valores_metrica(lucro_liq.iloc[0])

    gastos = datos[datos["Categoría"].eq("gasto")]
    gastos = gastos[
        ~gastos["Indicador"].map(_normalizar_texto).map(_es_totalizador)
    ]
    if (
        not gastos.empty
        and gastos["Presupuestado (USD)"].notna().all()
        and gastos["Real (USD)"].notna().all()
    ):
        presup = gastos["Presupuestado (USD)"].sum(min_count=1)
        real = gastos["Real (USD)"].sum(min_count=1)
        desvios = calcular_desvios(pd.Series([presup]), pd.Series([real])).iloc[0]
        metricas["Costos y gastos (filtrados)"] = {
            "Presupuestado (USD)": presup,
            "Real (USD)": real,
            "Desvío absoluto (USD)": desvios["Desvío absoluto (USD)"],
            "Desvío porcentual (%)": desvios["Desvío porcentual (%)"],
        }

    desvios_validos = datos.dropna(subset=["Desvío absoluto (USD)"])
    if not desvios_validos.empty:
        indice = desvios_validos["Desvío absoluto (USD)"].abs().idxmax()
        metricas["Mayor desvío absoluto"] = _valores_metrica(datos.loc[indice])

    return metricas


def _valores_metrica(fila: pd.Series) -> dict[str, object]:
    return {
        "Indicador": fila["Indicador"],
        "Presupuestado (USD)": fila["Presupuestado (USD)"],
        "Real (USD)": fila["Real (USD)"],
        "Desvío absoluto (USD)": fila["Desvío absoluto (USD)"],
        "Desvío porcentual (%)": fila["Desvío porcentual (%)"],
    }


def _es_totalizador(indicador: str) -> bool:
    return indicador.startswith(("total ", "subtotal "))


def _extraer_filas_resultados(
    datos: pd.DataFrame, columna_indicador: str
) -> list[dict[str, object]]:
    pares = []
    for periodo in PERIODOS_RESULTADOS[:4]:
        presup = _encontrar_columna(datos, f"{periodo.lower()} presupuestado")
        real = _encontrar_columna(datos, f"{periodo.lower()} real")
        if presup is not None and real is not None:
            pares.append((periodo, presup, real))

    presup_anual = _encontrar_columna(datos, "total anual presupuesto")
    real_anual = _encontrar_columna(datos, "total anual realizado")
    if presup_anual is not None and real_anual is not None:
        pares.append(("Anual", presup_anual, real_anual))

    if not pares:
        raise FormatoComparativoNoSoportado(
            "La pestaña no contiene columnas compatibles de presupuestado y real."
        )

    filas = []
    secao = ""
    for _, registro in datos.iterrows():
        indicador = registro[columna_indicador]
        if pd.isna(indicador):
            continue
        indicador = str(indicador).strip()
        indicador_norm = _normalizar_texto(indicador)
        if re.match(r"^[1-4]\s", indicador_norm):
            secao = indicador_norm
            continue

        categoria = _categorizar_fila_resultados(indicador_norm, secao)
        for periodo, col_presup, col_real in pares:
            val_presup = _convertir_valor(registro[col_presup], col_presup, indicador)
            val_real = _convertir_valor(registro[col_real], col_real, indicador)
            if pd.isna(val_presup) and pd.isna(val_real):
                continue
            filas.append(
                {
                    "Indicador": indicador,
                    "Categoría": categoria,
                    "Período": periodo,
                    "Presupuestado (USD)": val_presup,
                    "Real (USD)": val_real,
                }
            )
    return filas


def _extraer_filas_producto(
    datos: pd.DataFrame, columna_indicador: str
) -> list[dict[str, object]]:
    col_presup = _encontrar_columna(datos, "presupuestado anual")
    col_real = _encontrar_columna(datos, "real anual")
    if col_presup is None or col_real is None:
        raise FormatoComparativoNoSoportado(
            "La pestaña de productos no contiene las columnas anuales presupuestado/real."
        )

    filas = []
    for _, registro in datos.iterrows():
        indicador = registro[columna_indicador]
        if pd.isna(indicador):
            continue
        indicador = str(indicador).strip()
        val_presup = _convertir_valor(registro[col_presup], col_presup, indicador)
        val_real = _convertir_valor(registro[col_real], col_real, indicador)
        if pd.isna(val_presup) and pd.isna(val_real):
            continue
        filas.append(
            {
                "Indicador": indicador,
                "Categoría": "ingreso",
                "Período": "Anual",
                "Presupuestado (USD)": val_presup,
                "Real (USD)": val_real,
            }
        )
    return filas


def _categorizar_fila_resultados(indicador: str, secao: str) -> str:
    if any(p in indicador for p in ("ebitda", "lucro", "utilidad")):
        return "resultado"
    if secao.startswith("1 ") or "ingreso" in indicador:
        return "ingreso"
    terminos_gasto = (
        "gasto",
        "costo",
        "custo",
        "impuesto",
        "impuestas",
        "deduccion",
        "deducciones",
        "cancelacion",
        "cancelaciones",
        "descarte",
        "reentrega",
        "multa",
        "provision",
        "irpj",
        "csll",
    )
    if secao.startswith(("2 ", "3 ", "4 ")) or any(
        p in indicador for p in terminos_gasto
    ):
        return "gasto"
    return "no clasificado"


def _encontrar_columna(datos: pd.DataFrame, prefijo_norm: str) -> str | None:
    coincidencias = [
        col
        for col in datos.columns
        if _normalizar_texto(str(col)).startswith(prefijo_norm)
    ]
    if len(coincidencias) > 1:
        raise ValueError(f"Más de una columna coincide con '{prefijo_norm}'.")
    return coincidencias[0] if coincidencias else None


def _normalizar_texto(texto: str) -> str:
    sin_acentos = unicodedata.normalize("NFKD", texto)
    sin_acentos = "".join(
        c for c in sin_acentos if not unicodedata.combining(c)
    )
    sin_puntuacion = re.sub(r"[^a-zA-Z0-9]+", " ", sin_acentos).lower()
    return re.sub(r"\s+", " ", sin_puntuacion).strip()


def _convertir_valor(valor: object, columna: str, indicador: str) -> float:
    return _convertir_a_numerico(
        pd.Series([valor]), f"{columna} ({indicador})"
    ).iloc[0]


def _convertir_a_numerico(serie: pd.Series, nombre: str) -> pd.Series:
    numerica = pd.to_numeric(serie, errors="coerce")
    invalido = serie.notna() & numerica.isna()
    if invalido.any():
        raise ValueError(f"El campo '{nombre}' contiene valores no numéricos.")
    return numerica
