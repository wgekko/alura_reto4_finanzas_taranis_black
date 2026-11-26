"""Replicación nativa en Streamlit y despliegue del Dashboard Ejecutivo HTML de Taranis Black."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

PERIODOS_HTML = ["Anual", "T1", "T2", "T3", "T4"]

NOMBRES_CONCEPTOS: dict[str, str] = {
    "tot": "Ingresos brutos",
    "net": "Ingresos netos",
    "gp": "Lucro bruto",
    "eb": "EBITDA",
    "ni": "Lucro líquido",
    "b2b": "Ingreso B2B",
    "d2c": "Ingreso D2C",
    "imp": "Impuestos s/ ventas",
    "can": "Cancelaciones y descartes",
    "mp": "Materia prima",
    "mo": "Mano de obra directa",
    "com": "Comerciales y ventas",
    "fle": "Fletes y logística CD",
    "ree": "Reentregas y multas",
    "adm": "Administrativos y sistemas",
    "pdd": "Provisión deudores dudosos",
    "mkt": "Marketing",
    "fin": "Gastos financieros",
}

# Series en miles de USD: [P1, R1, P2, R2, P3, R3, P4, R4]
DATOS_TRIMESTRALES_K: dict[str, list[float]] = {
    "b2b": [7500.0, 7750.0, 8000.0, 8200.0, 8900.0, 8600.0, 9600.0, 9050.0],
    "d2c": [3200.0, 3100.0, 3400.0, 3550.0, 3800.0, 3900.0, 4200.0, 4350.0],
    "tot": [10700.0, 10850.0, 11400.0, 11750.0, 12700.0, 12500.0, 13800.0, 13400.0],
    "imp": [-1819.0, -1844.5, -1938.0, -1997.5, -2159.0, -2125.0, -2346.0, -2278.0],
    "can": [-120.0, -195.0, -130.0, -240.0, -150.0, -380.0, -160.0, -420.0],
    "net": [8761.0, 8810.5, 9332.0, 9512.5, 10391.0, 9995.0, 11294.0, 10702.0],
    "mp": [-3600.0, -3650.0, -3850.0, -3920.0, -4250.0, -4380.0, -4600.0, -4750.0],
    "mo": [-850.0, -870.0, -900.0, -920.0, -980.0, -1020.0, -1050.0, -1080.0],
    "gp": [4311.0, 4290.5, 4582.0, 4672.5, 5161.0, 4595.0, 5644.0, 4872.0],
    "com": [-680.0, -690.0, -720.0, -735.0, -800.0, -790.0, -860.0, -850.0],
    "fle": [-520.0, -680.0, -560.0, -790.0, -620.0, -1050.0, -680.0, -1220.0],
    "ree": [-45.0, -110.0, -50.0, -145.0, -55.0, -210.0, -60.0, -260.0],
    "adm": [-410.0, -430.0, -420.0, -460.0, -450.0, -540.0, -480.0, -590.0],
    "pdd": [-95.0, -160.0, -105.0, -220.0, -115.0, -340.0, -125.0, -390.0],
    "mkt": [-450.0, -440.0, -480.0, -490.0, -520.0, -510.0, -550.0, -560.0],
    "eb": [2111.0, 1780.5, 2247.0, 1832.5, 2601.0, 1155.0, 2889.0, 1002.0],
    "fin": [-180.0, -210.0, -190.0, -240.0, -210.0, -290.0, -230.0, -320.0],
    "ni": [1274.46, 1036.53, 1357.62, 1051.05, 1578.06, 570.9, 1754.94, 450.12],
}

# [Línea, Ppto (k USD), Real (k USD), Margen bruto medio, Observación]
PRODUCTOS_ANUAL_K: list[tuple[str, float, float, float, str]] = [
    ("ErgoPro (Sillas)", 23500.0, 23850.0, 0.442, "Margen comprimido por fletes de emergencia y descartes"),
    ("SmartDesk (Mesas)", 13200.0, 12650.0, 0.385, "Homologación de crédito B2B en 48 h"),
    ("Silence (Cabinas)", 8600.0, 8100.0, 0.520, "Ciclo de venta de 90 días y logística con montaje"),
    ("Accesorios", 2700.0, 2800.0, 0.610, "Alto volumen, ticket bajo; conciliación manual"),
]

T4_REAL_K: dict[str, float] = {
    "rev": 13400.0,
    "cogs": -5830.0,
    "log": -1480.0,
    "gp": 4872.0,
    "net": 10702.0,
    "eb": 1002.0,
    "ni": 450.12,
}

ESCENARIOS_T1_K: list[dict[str, Any]] = [
    {
        "n": "Conservador",
        "g": "+3,65%",
        "rev": 13888.6,
        "cogs": -6128.2,
        "log": -1708.2,
        "gp": 4902.2,
        "net": 11030.3,
        "eb": 624.3,
        "ni": 176.6,
        "m": "Run-rate T4; ingresos crecen al 50% del promedio histórico QoQ; cada ratio de costo prolonga su deriva trimestral T1→T4 (solo si empeora).",
        "a": "Cancelaciones 3,58%, fletes 10,05%, materia prima 36,05%, incobrables 3,39% de ingresos brutos; intereses +36,7 k; impuesto 34%.",
        "r": "Continúa el deterioro operativo observado en cada trimestre; EBITDA cae vs. T4.",
    },
    {
        "n": "Base",
        "g": "+7,29%",
        "rev": 14377.2,
        "cogs": -6255.2,
        "log": -1587.9,
        "gp": 5227.3,
        "net": 11482.5,
        "eb": 1075.1,
        "ni": 498.3,
        "m": "Run-rate T4: ratios de costo del T4 real; crecimiento igual al promedio de los tres saltos QoQ observados (8,3%, 6,4%, 7,2%).",
        "a": "Cancelaciones 3,13%, fletes 9,10%, reentregas 1,94%, materia prima 35,45% (iguales a T4); financieros 320 k; impuesto 34%.",
        "r": "Supone que el crecimiento continúa y sin estacionalidad (no medible con un año); en T3 y T4 los ingresos cerraron bajo presupuesto.",
    },
    {
        "n": "Optimista",
        "g": "+8,29%",
        "rev": 14511.5,
        "cogs": -6127.5,
        "log": -1190.5,
        "gp": 5605.6,
        "net": 11733.0,
        "eb": 2061.5,
        "ni": 1149.4,
        "m": "Crecimiento igual al máximo salto observado; cierra el 50% de la brecha vs. presupuesto T4 en cada ratio con desvío.",
        "a": "Cancelaciones 2,15%, fletes 7,02%, reentregas 1,19%, incobrables 1,91%, materia prima 34,39%; financieros 320 k; impuesto 34%.",
        "r": "Exige ejecución inmediata (crédito, fletes, cobranza); el archivo no documenta ningún plan de mejora.",
    },
]

ANOMALIAS_HTML: list[dict[str, str]] = [
    {
        "Tipo": "Error comprobado",
        "Anomalía": "Ingresos brutos no concilian entre hojas: P&L 48,50 M vs. Productos 47,40 M real (ppto 48,60 M vs. 48,00 M)",
        "Posibles causas": "Productos podría estar neto de cancelaciones (48,50 − 1,235 = 47,27 M; no cierra exacto) u otra base o corte",
        "Impacto financiero": "Diferencia 1,10 M real / 0,60 M ppto; la variación de ingresos pasa de −0,10 M (P&L) a −0,60 M (Productos)",
        "A validar": "Fuente oficial de ingresos; conciliar con facturación/ERP",
    },
    {
        "Tipo": "Error comprobado",
        "Anomalía": "Participación y margen por producto no recalculan: ErgoPro 48,5% declarado vs. 50,3% real; margen total 43,8% vs. 45,0% ponderado",
        "Posibles causas": "Porcentajes cargados como texto; base del margen no definida",
        "Impacto financiero": "Lucro bruto implícito por producto 21,33 M vs. 18,43 M en P&L (Δ 2,90 M)",
        "A validar": "Definición de “Margen Bruta Media” y presupuesto por línea",
    },
    {
        "Tipo": "Desvío crítico",
        "Anomalía": "EBITDA real 5,77 M vs. ppto 9,85 M (−41,4%); 82% de la brecha nace en T3–T4",
        "Posibles causas": "Logística, cancelaciones e incobrables crecen más rápido que ingresos (+23,5% T1→T4)",
        "Impacto financiero": "−4,08 M EBITDA; −2,86 M lucro líquido",
        "A validar": "Plan de contención con responsables y fechas",
    },
    {
        "Tipo": "Desvío crítico",
        "Anomalía": "Fletes y logística +57,1% (7,7% de ingresos vs. 4,9% ppto); reentregas y multas +245,2%",
        "Posibles causas": "Fletes expresos y duplicados por transposición manual de la propuesta a la orden de expedición (hoja de cuellos)",
        "Impacto financiero": "−1,36 M y −0,52 M (total −1,88 M)",
        "A validar": "Desglose por tipo de flete; la hoja de cuellos declara 0,96 M/año y no concilia",
    },
    {
        "Tipo": "Desvío crítico",
        "Anomalía": "Cancelaciones y descartes +120,5% (1,8% → 3,1% de ingresos brutos T1→T4)",
        "Posibles causas": "Homologación de crédito B2B en 48 h vs. meta de 4 h; retrasos logísticos",
        "Impacto financiero": "−0,68 M vs. ppto (1,235 M real)",
        "A validar": "Cancelaciones por causa; 1,25 M en hoja de cuellos vs. 1,235 M en P&L",
    },
    {
        "Tipo": "Desvío crítico",
        "Anomalía": "Provisión de incobrables +152,3% vs. ppto (T4: +212%)",
        "Posibles causas": "Cobranza manual; mora B2B declarada 3,4% vs. meta 1,2%",
        "Impacto financiero": "−0,67 M",
        "A validar": "Antigüedad de cartera; 3,4% no recalcula (PDD = 2,3% de ingresos)",
    },
    {
        "Tipo": "Posible anomalía",
        "Anomalía": "Impuesto de renta exactamente 34,0% de (EBITDA − financieros) en las 8 observaciones; no hay línea de D&A; financieros +30,9% vs. ppto",
        "Posibles causas": "Cálculo mecánico; implica D&A = 0",
        "Impacto financiero": "El lucro líquido cae 47,9% vs. EBITDA −41,4%",
        "A validar": "Estructura de D&A, base imponible real y tasa efectiva",
    },
    {
        "Tipo": "Posible anomalía",
        "Anomalía": "Sin año calendario ni tipo de cambio; ICMS, PIS, COFINS, IRPJ, Serasa y NF-e sugieren origen brasileño presentado en USD",
        "Posibles causas": "Conversión desde otra moneda sin documentar",
        "Impacto financiero": "No cuantificable",
        "A validar": "Año fiscal, moneda funcional y TC usado",
    },
    {
        "Tipo": "Posible anomalía",
        "Anomalía": "Libro sin fórmulas (todo valores fijos), con idiomas mezclados y porcentajes como texto",
        "Posibles causas": "Carga manual; riesgo de error",
        "Impacto financiero": "No cuantificable",
        "A validar": "Cierre contable: 7 días vs. meta de 2 (180 k/año según hoja de cuellos)",
    },
]

SENSIBILIDAD_K: list[tuple[str, float, float]] = [
    ("+1 p.p. crecimiento de ingresos", 10.0, 6.6),
    ("+1 p.p. fletes y logística", -143.8, -94.9),
    ("+0,5 p.p. cancelaciones", -71.9, -47.4),
    ("+1 p.p. materia prima", -143.8, -94.9),
    ("+1 p.p. incobrables", -143.8, -94.9),
]


def fmt_k(valor_k: float) -> str:
    """Formatea miles de USD en M (millones) o k (miles) al estilo del dashboard HTML."""
    abs_val = abs(valor_k)
    signo = "−" if valor_k < 0 else ""
    if abs_val >= 1000.0:
        millones = f"{abs_val / 1000.0:.2f}".replace(".", ",")
        return f"{signo}{millones} M"
    miles = f"{round(abs_val):,}".replace(",", ".")
    return f"{signo}{miles} k"


def fmt_pct_literal(ratio: float) -> str:
    return f"{ratio * 100:.1f}".replace(".", ",") + "%"


def fmt_pct_var(ratio: float) -> str:
    signo = "−" if ratio < 0 else "+"
    return f"{signo}{abs(ratio) * 100:.1f}".replace(".", ",") + "%"


def fmt_pp(ratio: float) -> str:
    signo = "−" if ratio < 0 else "+"
    return f"{signo}{abs(ratio) * 100:.1f}".replace(".", ",") + " p.p."


def obtener_valor_k(clave: str, periodo: str, lado: int) -> float:
    """Devuelve presupuesto (lado=0) o real (lado=1) en miles de USD para 'Anual' o 'T1'..'T4'."""
    serie = DATOS_TRIMESTRALES_K[clave]
    if periodo == "Anual":
        return float(sum(serie[2 * q + lado] for q in range(4)))
    idx_q = {"T1": 0, "T2": 1, "T3": 2, "T4": 3}[periodo]
    return float(serie[2 * idx_q + lado])


def construir_comparativo_periodo(periodo: str) -> pd.DataFrame:
    """Construye la tabla comparativa de resultados clave y márgenes para el período elegido."""
    filas: list[dict[str, Any]] = []
    for clave in ["tot", "net", "gp", "eb", "ni"]:
        p = obtener_valor_k(clave, periodo, 0)
        r = obtener_valor_k(clave, periodo, 1)
        v = r - p
        vp = v / abs(p) if p != 0 else 0.0
        filas.append(
            {
                "Concepto": NOMBRES_CONCEPTOS[clave],
                "Presupuesto": fmt_k(p),
                "Real": fmt_k(r),
                "Var USD": fmt_k(v),
                "Var %": fmt_pct_var(vp),
                "_var_num": v,
            }
        )

    net_p = obtener_valor_k("net", periodo, 0)
    net_r = obtener_valor_k("net", periodo, 1)
    for etiqueta, clave in [("Margen bruto %", "gp"), ("Margen EBITDA %", "eb")]:
        m_p = obtener_valor_k(clave, periodo, 0) / net_p if net_p else 0.0
        m_r = obtener_valor_k(clave, periodo, 1) / net_r if net_r else 0.0
        diff = m_r - m_p
        filas.append(
            {
                "Concepto": etiqueta,
                "Presupuesto": fmt_pct_literal(m_p),
                "Real": fmt_pct_literal(m_r),
                "Var USD": fmt_pp(diff),
                "Var %": "",
                "_var_num": diff,
            }
        )
    return pd.DataFrame(filas)


def construir_ranking_desviaciones(periodo: str) -> pd.DataFrame:
    """Ordena los conceptos operativos y de ingresos de menor a mayor variación en USD."""
    claves = ["b2b", "d2c", "imp", "can", "mp", "mo", "com", "fle", "ree", "adm", "pdd", "mkt", "fin"]
    brecha_ebitda = obtener_valor_k("eb", periodo, 1) - obtener_valor_k("eb", periodo, 0)
    ordenados = sorted(
        claves,
        key=lambda k: obtener_valor_k(k, periodo, 1) - obtener_valor_k(k, periodo, 0),
    )

    filas: list[dict[str, Any]] = []
    for pos, clave in enumerate(ordenados, start=1):
        p = obtener_valor_k(clave, periodo, 0)
        r = obtener_valor_k(clave, periodo, 1)
        v = r - p
        vp = v / abs(p) if p != 0 else 0.0
        if clave == "fin" or brecha_ebitda == 0:
            aporte = "—"
        else:
            aporte = f"{round((v / brecha_ebitda) * 100)}%"

        if vp <= -0.25:
            alerta = "CRÍTICO"
        elif vp <= -0.05:
            alerta = "ATENCIÓN"
        else:
            alerta = "OK"

        filas.append(
            {
                "#": pos,
                "Concepto": NOMBRES_CONCEPTOS[clave],
                "Var USD": fmt_k(v),
                "Var %": fmt_pct_var(vp),
                "Aporte": aporte,
                "Alerta": alerta,
            }
        )
    return pd.DataFrame(filas)


def construir_tabla_productos() -> pd.DataFrame:
    filas: list[dict[str, Any]] = []
    tot_p = 0.0
    tot_r = 0.0
    for linea, p, r, margen, obs in PRODUCTOS_ANUAL_K:
        tot_p += p
        tot_r += r
        v = r - p
        vp = v / p if p else 0.0
        if vp <= -0.25:
            alerta = "CRÍTICO"
        elif vp <= -0.05:
            alerta = "ATENCIÓN"
        else:
            alerta = "OK"
        filas.append(
            {
                "Línea": linea,
                "Ppto": fmt_k(p),
                "Real": fmt_k(r),
                "Var USD": fmt_k(v),
                "Var %": fmt_pct_var(vp),
                "Margen": fmt_pct_literal(margen),
                "Alerta": alerta,
                "Observación": obs,
            }
        )
    v_tot = tot_r - tot_p
    vp_tot = v_tot / tot_p if tot_p else 0.0
    filas.append(
        {
            "Línea": "Total productos",
            "Ppto": fmt_k(tot_p),
            "Real": fmt_k(tot_r),
            "Var USD": fmt_k(v_tot),
            "Var %": fmt_pct_var(vp_tot),
            "Margen": "43,8% decl.",
            "Alerta": "",
            "Observación": "Total declarado 43,8% ≠ promedio ponderado 45,0%; ingresos productos (47,40 M) ≠ P&L (48,50 M).",
        }
    )
    return pd.DataFrame(filas)


def construir_tabla_escenarios_t1() -> pd.DataFrame:
    conceptos = [
        ("Ingresos brutos", "rev"),
        ("Costos operativos (CMV)", "cogs"),
        ("Gastos logísticos (fletes + reentregas)", "log"),
        ("Margen bruto (lucro bruto)", "gp"),
        ("EBITDA", "eb"),
        ("Resultado neto", "ni"),
    ]
    filas: list[dict[str, str]] = []
    for etiqueta, clave in conceptos:
        base_t4 = T4_REAL_K[clave]
        fila: dict[str, str] = {"USD": etiqueta, "T4 real": fmt_k(base_t4)}
        for esc in ESCENARIOS_T1_K:
            val = float(esc[clave])
            var = (val - base_t4) / abs(base_t4)
            fila[esc["n"]] = f"{fmt_k(val)} ({fmt_pct_var(var)})"
        filas.append(fila)

    for etiqueta, clave in [("Margen bruto % (s/ netos)", "gp"), ("Margen EBITDA % (s/ netos)", "eb")]:
        m_t4 = T4_REAL_K[clave] / T4_REAL_K["net"]
        fila = {"USD": etiqueta, "T4 real": fmt_pct_literal(m_t4)}
        for esc in ESCENARIOS_T1_K:
            m_esc = float(esc[clave]) / float(esc["net"])
            fila[esc["n"]] = fmt_pct_literal(m_esc)
        filas.append(fila)

    return pd.DataFrame(filas)


def construir_tabla_sensibilidad() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Choque": choque,
                "Δ EBITDA": fmt_k(d_eb),
                "Δ Neto": fmt_k(d_ni),
            }
            for choque, d_eb, d_ni in SENSIBILIDAD_K
        ]
    )


def _graf_barras_periodo(periodo: str) -> go.Figure:
    claves = ["net", "gp", "eb", "ni"]
    etiquetas = [NOMBRES_CONCEPTOS[k] for k in claves]
    ppto = [obtener_valor_k(k, periodo, 0) for k in claves]
    real = [obtener_valor_k(k, periodo, 1) for k in claves]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Presupuesto", x=etiquetas, y=ppto, marker_color="#9fb3c8"))
    fig.add_trace(go.Bar(name="Real", x=etiquetas, y=real, marker_color="#1f4e79"))
    fig.update_layout(
        barmode="group",
        height=310,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis_title="Miles de USD (k)",
    )
    return fig


def _graf_evolucion_trimestral(metrica: str) -> go.Figure:
    trimestres = ["T1", "T2", "T3", "T4"]
    if metrica == "mg":
        y_ppto = [
            obtener_valor_k("eb", q, 0) / obtener_valor_k("net", q, 0) * 100.0
            for q in trimestres
        ]
        y_real = [
            obtener_valor_k("eb", q, 1) / obtener_valor_k("net", q, 1) * 100.0
            for q in trimestres
        ]
        y_titulo = "Margen EBITDA (%)"
    else:
        y_ppto = [obtener_valor_k(metrica, q, 0) for q in trimestres]
        y_real = [obtener_valor_k(metrica, q, 1) for q in trimestres]
        y_titulo = "Miles de USD (k)"

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            name="Presupuesto",
            x=trimestres,
            y=y_ppto,
            mode="lines+markers",
            line=dict(color="#9fb3c8", dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            name="Real",
            x=trimestres,
            y=y_real,
            mode="lines+markers",
            line=dict(color="#1f4e79", width=2.5),
        )
    )
    fig.update_layout(
        height=310,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis_title=y_titulo,
    )
    return fig


def _graf_desvios_categoria(periodo: str) -> go.Figure:
    claves = ["mp", "mo", "can", "com", "fle", "ree", "adm", "pdd", "mkt", "fin", "b2b", "d2c"]
    valores = [obtener_valor_k(k, periodo, 1) - obtener_valor_k(k, periodo, 0) for k in claves]
    orden = sorted(zip(claves, valores), key=lambda item: item[1])
    etiquetas = [NOMBRES_CONCEPTOS[k] for k, _ in orden]
    vals_ord = [v for _, v in orden]
    colores = ["#c0392b" if v < 0 else "#1e8449" for v in vals_ord]

    fig = go.Figure(
        go.Bar(
            x=vals_ord,
            y=etiquetas,
            orientation="h",
            marker_color=colores,
            name="Desvío (Real − Ppto)",
        )
    )
    fig.update_layout(
        height=370,
        margin=dict(l=10, r=10, t=25, b=10),
        xaxis_title="Variación (k USD)",
    )
    return fig


def _graf_productos() -> go.Figure:
    lineas = [p[0] for p in PRODUCTOS_ANUAL_K]
    ppto = [p[1] for p in PRODUCTOS_ANUAL_K]
    real = [p[2] for p in PRODUCTOS_ANUAL_K]
    margenes = [p[3] * 100.0 for p in PRODUCTOS_ANUAL_K]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Presupuesto", x=lineas, y=ppto, marker_color="#9fb3c8"))
    fig.add_trace(go.Bar(name="Real", x=lineas, y=real, marker_color="#1f4e79"))
    fig.add_trace(
        go.Scatter(
            name="Margen bruto medio (%)",
            x=lineas,
            y=margenes,
            mode="lines+markers",
            yaxis="y2",
            line=dict(color="#a96a00", width=2.5),
        )
    )
    fig.update_layout(
        barmode="group",
        height=340,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis=dict(title="Ingresos (k USD)"),
        yaxis2=dict(
            title="Margen bruto (%)",
            overlaying="y",
            side="right",
            range=[0, 80],
            showgrid=False,
        ),
    )
    return fig


def _graf_escenarios_t1() -> go.Figure:
    etiquetas = ["T4 real"] + [esc["n"] for esc in ESCENARIOS_T1_K]
    ebitda_vals = [T4_REAL_K["eb"]] + [float(esc["eb"]) for esc in ESCENARIOS_T1_K]
    neto_vals = [T4_REAL_K["ni"]] + [float(esc["ni"]) for esc in ESCENARIOS_T1_K]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="EBITDA", x=etiquetas, y=ebitda_vals, marker_color="#1f4e79"))
    fig.add_trace(go.Bar(name="Resultado neto", x=etiquetas, y=neto_vals, marker_color="#9fb3c8"))
    fig.update_layout(
        barmode="group",
        height=310,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis_title="Miles de USD (k)",
    )
    return fig


def render_pestana_dashboard_ejecutivo(ruta_html: Path | None = None) -> None:
    """Renderiza una pestaña con selector de modo: réplica nativa con filtros Anual/T1..T4 o HTML original."""
    st.header("3. Dashboard Ejecutivo Financiero (Réplica HTML / Anual y Trimestres)")
    st.caption(
        "Cifras en USD (k = miles, M = millones) · Costos con signo negativo · "
        "Variación = Real − Presupuesto (negativo = desfavorable)."
    )

    modo = st.radio(
        "Modo de despliegue",
        options=[
            "Réplica nativa interactiva (Selector Anual / T1–T4)",
            "Despliegue exacto del Dashboard HTML original",
        ],
        horizontal=True,
        key="modo_despliegue_html",
    )

    # Busca el HTML en la carpeta data/ (junto al excel) o en la raíz del proyecto
    DATA_DIR = Path(__file__).resolve().parent.parent / "data"

    if modo == "Despliegue exacto del Dashboard HTML original":
        html_objetivo = ruta_html or DATA_DIR / "Taranis Black · Dashboard Ejecutivo.html"
        if not html_objetivo.exists():
            # Fallback a la raíz del proyecto
            html_objetivo = Path(__file__).resolve().parent.parent / "Taranis Black · Dashboard Ejecutivo.html"
        if html_objetivo.exists():
            contenido_html = html_objetivo.read_text(encoding="utf-8")
            components.html(contenido_html, height=1650, scrolling=True)
        else:
            st.warning(
                "No se encontró `Taranis Black · Dashboard Ejecutivo.html` en la carpeta `data/` "
                "ni en la raíz del proyecto. Usa el modo de réplica nativa interactiva."
            )
        return

    periodo = st.segmented_control(
        "Período",
        options=PERIODOS_HTML,
        default="Anual",
        key="periodo_dashboard_html",
    ) or "Anual"

    # Chips de alertas principales para el período activo
    chips: list[str] = []
    eb_var_pct = (
        (obtener_valor_k("eb", periodo, 1) - obtener_valor_k("eb", periodo, 0))
        / abs(obtener_valor_k("eb", periodo, 0))
    )
    eb_var_k = obtener_valor_k("eb", periodo, 1) - obtener_valor_k("eb", periodo, 0)
    if eb_var_pct <= -0.10:
        chips.append(f"▲ CRÍTICO · EBITDA {fmt_pct_var(eb_var_pct)} vs. ppto ({fmt_k(eb_var_k)})")

    for clave in ["b2b", "d2c", "imp", "can", "mp", "mo", "com", "fle", "ree", "adm", "pdd", "mkt"]:
        p = obtener_valor_k(clave, periodo, 0)
        r = obtener_valor_k(clave, periodo, 1)
        vp = (r - p) / abs(p) if p else 0.0
        if vp <= -0.25:
            chips.append(f"▲ CRÍTICO · {NOMBRES_CONCEPTOS[clave]} {fmt_pct_var(vp)} vs. ppto")

    chips.append("● ATENCIÓN · Datos: ingresos P&L 48,50 M ≠ Productos 47,40 M (Δ 1,10 M)")
    st.markdown("  ".join(f"`{c}`" for c in chips[:6]))

    # Tarjetas KPI
    kpis_def = [
        ("Ingresos brutos", "tot"),
        ("Lucro bruto", "gp"),
        ("EBITDA", "eb"),
        ("Margen EBITDA", None),
        ("Lucro líquido", "ni"),
    ]
    cols_kpi = st.columns(5)
    for col, (titulo, clave) in zip(cols_kpi, kpis_def):
        if clave is not None:
            p = obtener_valor_k(clave, periodo, 0)
            r = obtener_valor_k(clave, periodo, 1)
            v = r - p
            vp = v / abs(p) if p else 0.0
            col.metric(
                label=titulo,
                value=fmt_k(r),
                delta=f"{fmt_k(v)} ({fmt_pct_var(vp)}) vs. Ppto {fmt_k(p)}",
            )
        else:
            net_p = obtener_valor_k("net", periodo, 0)
            net_r = obtener_valor_k("net", periodo, 1)
            mg_p = obtener_valor_k("eb", periodo, 0) / net_p if net_p else 0.0
            mg_r = obtener_valor_k("eb", periodo, 1) / net_r if net_r else 0.0
            col.metric(
                label=titulo,
                value=fmt_pct_literal(mg_r),
                delta=f"{fmt_pp(mg_r - mg_p)} vs. Ppto {fmt_pct_literal(mg_p)} · s/ netos",
            )

    # Gráficos superiores
    g1, g2 = st.columns(2)
    with g1:
        st.markdown(f"**Presupuesto vs. Real ({periodo})**")
        st.plotly_chart(_graf_barras_periodo(periodo), width='stretch')
    with g2:
        metrica_sel = st.selectbox(
            "Evolución trimestral (no depende del filtro de período)",
            options=[
                ("eb", "EBITDA"),
                ("tot", "Ingresos brutos"),
                ("gp", "Lucro bruto"),
                ("ni", "Lucro líquido"),
                ("mg", "Margen EBITDA %"),
            ],
            format_func=lambda item: item[1],
            key="metrica_evolucion_html",
        )
        st.plotly_chart(_graf_evolucion_trimestral(metrica_sel[0]), width='stretch')

    # Tabla comparativa del período
    st.subheader(f"Tabla comparativa Presupuesto vs. Real ({periodo})")
    tabla_comp = construir_comparativo_periodo(periodo).drop(columns=["_var_num"])
    st.dataframe(tabla_comp, width='stretch', hide_index=True)
    st.caption(
        "Márgenes sobre ingresos operativos netos. Margen bruto = Lucro bruto / Netos; "
        "Margen EBITDA = EBITDA / Netos."
    )

    # Categorías de gasto y ranking
    st.subheader(f"Desvíos por categoría de gasto y ranking de desviaciones ({periodo})")
    c_izq, c_der = st.columns(2)
    with c_izq:
        st.markdown("**Desvío Real − Ppto por categoría (USD)**")
        st.plotly_chart(_graf_desvios_categoria(periodo), width='stretch')
    with c_der:
        st.markdown("**Ranking de principales desviaciones**")
        st.dataframe(construir_ranking_desviaciones(periodo), width='stretch', hide_index=True)
        st.caption(
            "Aporte = % de la brecha de EBITDA explicada por la línea (los gastos financieros quedan bajo EBITDA). "
            "Alerta: ≤ −25% crítico, ≤ −5% atención."
        )

    # Productos (anual)
    st.subheader("Ingresos y margen por línea de producto (anual)")
    p_izq, p_der = st.columns(2)
    with p_izq:
        st.plotly_chart(_graf_productos(), width='stretch')
    with p_der:
        st.dataframe(construir_tabla_productos(), width='stretch', hide_index=True)

    # Anomalías detectadas
    st.subheader("Anomalías detectadas, causas, impacto y validaciones")
    st.dataframe(pd.DataFrame(ANOMALIAS_HTML), width='stretch', hide_index=True)
    st.caption(
        "Error comprobado = discrepancia aritmética verificada con los datos del archivo. "
        "Posible anomalía = requiere confirmación; la causa es hipótesis, no un hecho del archivo."
    )

    # Proyección T+1 por escenarios
    st.subheader("Proyección del próximo trimestre (T+1): escenarios de planificación")
    st.info(
        "**Aviso de rigor:** solo hay 4 trimestres de historia, un único año (sin estacionalidad estimable) "
        "y ningún presupuesto del período siguiente. Son escenarios de planificación con reglas explícitas, "
        "no un modelo predictivo. Base de partida: T4 real."
    )
    esc_nombre = st.segmented_control(
        "Escenario T+1",
        options=[esc["n"] for esc in ESCENARIOS_T1_K],
        default="Base",
        key="escenario_t1_html",
    ) or "Base"
    esc_actual = next(esc for esc in ESCENARIOS_T1_K if esc["n"] == esc_nombre)

    e_izq, e_der = st.columns(2)
    with e_izq:
        st.markdown(f"### {esc_actual['n']} · ingresos {esc_actual['g']} QoQ")
        st.markdown(f"- **Método:** {esc_actual['m']}")
        st.markdown(f"- **Supuestos:** {esc_actual['a']}")
        st.markdown(f"- **Riesgos:** {esc_actual['r']}")
        d_eb = float(esc_actual["eb"]) - T4_REAL_K["eb"]
        d_ni = float(esc_actual["ni"]) - T4_REAL_K["ni"]
        st.markdown(
            f"- **Vs. T4 real:** EBITDA {fmt_pct_var(d_eb / T4_REAL_K['eb'])} ({fmt_k(d_eb)}) · "
            f"Resultado neto {fmt_pct_var(d_ni / T4_REAL_K['ni'])} ({fmt_k(d_ni)})"
        )
    with e_der:
        st.markdown("**EBITDA y resultado neto: T4 real vs escenarios**")
        st.plotly_chart(_graf_escenarios_t1(), width='stretch')

    st.markdown("**Tabla comparativa (variación vs. T4 real entre paréntesis)**")
    st.dataframe(construir_tabla_escenarios_t1(), width='stretch', hide_index=True)

    s_izq, s_der = st.columns(2)
    with s_izq:
        st.markdown("**Sensibilidad (escenario Base)**")
        st.dataframe(construir_tabla_sensibilidad(), width='stretch', hide_index=True)
        st.caption("Cada p.p. de ratio de costo equivale a ~14 p.p. de crecimiento de ingresos en EBITDA.")
    with s_der:
        st.markdown("**Conclusión ejecutiva**")
        st.markdown(
            "El escenario Base replica la capacidad de generación del T4: EBITDA de **1,08 M** "
            "(margen **9,4%** s/ netos), muy lejos de los **2,89 M** presupuestados para el T4. "
            "El rango Conservador–Optimista (**0,62 M** a **2,06 M**) depende casi por completo de "
            "los ratios de costo (fletes, cancelaciones, incobrables, materia prima), no del volumen.\n\n"
            "**Prioridad:** contener los costos logísticos y de crédito antes que acelerar ventas. "
            "Son escenarios de planificación, no un pronóstico estadístico."
        )
