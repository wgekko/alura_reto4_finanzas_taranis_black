"""Desarrollo estructurado del reto Challenge ONE G11 — Ruta 4 (Taranis Black)."""

import pandas as pd
from fpdf import FPDF

from src.formato import formatear_moneda, formatear_porcentaje
from src.reporte_financiero import limpiar_texto_pdf

PROMPTS_UTILIZADOS = {
    "Prompt 01 – Instrucciones maestras (ChatGPT)": (
        "Configuración de rol consultor senior, contexto Taranis Black (USD 48M, 280 "
        "colaboradores, >35% crecimiento), marco normativo Argentina (Ley 25.326, "
        "Decreto 1558/2001, AAIP) y contraparte crítica sin inventar datos."
    ),
    "Prompt 02 – Diagnóstico integral (ChatGPT)": (
        "Revisión de Mock Kit, catálogo/márgenes, proceso AS-IS, Presupuesto vs. Real, "
        "desvíos absolutos y porcentuales, inconsistencias y datos faltantes."
    ),
    "Prompt 03 – AI Canvas y selección de casos de uso (ChatGPT)": (
        "Evaluación de Conciliación financiera inteligente, Asistente inteligente de "
        "crédito y cobranzas, y Control inteligente de pedidos, facturación y logística, "
        "diferenciando IA generativa, ML, OCR, RPA y reglas de negocio."
    ),
    "Prompt 04 – Matriz Esfuerzo × Impacto (ChatGPT)": (
        "Ponderación 1–5 en Impacto y Esfuerzo, orden de implementación, análisis "
        "económico con valores documentados (USD 180.000; USD 1.250.000; USD 960.000; "
        "USD 390.000) en escenarios 10%/20%/30%, horas liberadas (180–220 pedidos/mes, "
        "40 min/pedido, 50%/70%/90%) y umbrales de ROI sin inventar costos."
    ),
    "Prompt 05 – Métricas de éxito y gestión del cambio (ChatGPT)": (
        "KPIs (definición, fórmula, línea base documentada, meta, frecuencia, "
        "responsable, fuente) y plan de gestión del cambio por área."
    ),
    "Prompt 06 – Política corporativa de IA responsable (ChatGPT)": (
        "Política (usos permitidos/prohibidos, datos personales, HITL, trazabilidad), "
        "matriz de riesgos y comité multidisciplinario con auditorías trimestrales."
    ),
    "Prompt 07 – Análisis SIPOC e Ishikawa (ChatGPT)": (
        "SIPOC completo, flujo AS-IS, cuellos de botella, Ishikawa 6M, causas raíz "
        "comprobadas vs. hipótesis, priorización y mejoras con IA/automatización."
    ),
    "Prompt 08 – Limpieza y análisis financiero (Claude)": (
        "Validación de hojas, columnas, períodos y monedas en USD, detección de "
        "errores comprobados vs. posibles anomalías y comparativos Presupuesto vs. Real."
    ),
    "Prompt 09 – Dashboard financiero y detección de anomalías (Claude)": (
        "Panel ejecutivo en USD con KPIs, Presupuesto vs. Real, evolución trimestral, "
        "desvíos por categoría, líneas de producto, ranking, alertas, causas, impacto "
        "y validaciones."
    ),
    "Prompt 10 – Proyección del próximo trimestre (Claude)": (
        "Escenarios de planificación (Conservador, Base, Optimista) en USD para "
        "ingresos, costos operativos, gastos logísticos, margen bruto, EBITDA y "
        "resultado neto, con método, supuestos, variación vs. T4, riesgos, "
        "sensibilidad y conclusión ejecutiva."
    ),
    "Prompt 11 – Auditoría final de resultados (ChatGPT)": (
        "Control de calidad de coherencia, fórmulas, no duplicación de beneficios, "
        "gobernanza y hallazgos antes de modificar resultados."
    ),
}


def obtener_contexto_operativo() -> dict[str, str]:
    return {
        "Público destinatario": (
            "Analistas financieros, controllers, gerentes de operaciones y analistas de procesos."
        ),
        "Problema por resolver": (
            "Toda la conciliación financiera se realiza copiando datos manualmente entre "
            "3 hojas de cálculo y un ERP antiguo. Esto provoca un retraso de 5 días en el "
            "cierre mensual (7 días vs. meta de 2), errores de cobro y pedidos pendientes "
            "de aprobación (ciclo promedio >5 días hábiles vs. meta de <=24h)."
        ),
    }


def obtener_resumen_ceo() -> str:
    return (
        "Estimada CEO de Taranis Black:\n\n"
        "Aunque los ingresos brutos reales alcanzaron USD 48,50M (frente a USD 48,60M "
        "presupuestados), el EBITDA cayó un -41,41% respecto al presupuesto (USD 5,77M reales "
        "vs. USD 9,85M presupuestados; -USD 4,08M de brecha, con 82% concentrado en T3–T4), "
        "afectado por sobrecostos logísticos, cancelaciones e incobrabilidad en el canal B2B "
        "(70% de los ingresos) y un retraso de 5 días en el cierre contable.\n\n"
        "Proponemos 3 iniciativas de IA y automatización escalonadas: (1) captura inteligente "
        "de propuestas PDF + motor de reglas/scoring crediticio con Human-in-the-Loop en "
        "excepciones; (2) conciliación automatizada de facturación, precios y fletes CIF/FOB; "
        "y (3) analítica predictiva de cobranza B2B y proyección financiera. En el escenario "
        "Base de planificación para T+1, el EBITDA proyectado es de USD 1.075.100 (+7,29% vs. "
        "T4 real de USD 1.002.000), mientras que contener fletes, cancelaciones, PDD y materia "
        "prima es clave para acercarse al escenario Optimista (USD 2.061.500)."
    )


def obtener_ai_canvas() -> list[dict[str, str]]:
    return [
        {
            "Iniciativa": "1. Extracción de propuestas PDF y validación de órdenes/precios",
            "Tipo de IA": "IA Generativa + Reglas determinísticas",
            "Justificación": "Estructura datos de propuestas PDF y cruza códigos, precios y reglas CIF/FOB antes de facturar.",
            "Supervisión humana (HITL)": "Obligatoria en discrepancias de precio/SKU, clientes nuevos o condiciones especiales.",
        },
        {
            "Iniciativa": "2. Evaluación crediticia B2B y alerta temprana de mora / desvíos",
            "Tipo de IA": "IA Predictiva / Scoring",
            "Justificación": "Estima propensión a atraso/PDD y proyecta desvíos de margen/EBITDA sobre datos históricos.",
            "Supervisión humana (HITL)": "Obligatoria en créditos sobre matriz de alzada automática o reestructuraciones.",
        },
        {
            "Iniciativa": "3. Conciliación financiera y despacho asistido",
            "Tipo de IA": "Automatización Tradicional (RPA / Reglas)",
            "Justificación": "Elimina copiado manual entre ERP legado y planillas locales; acelera cierre y órdenes al CD.",
            "Supervisión humana (HITL)": "Obligatoria en asientos de cierre contable, ajustes fiscales y excepciones de despacho.",
        },
    ]


def obtener_priorizacion_y_cambio() -> dict[str, object]:
    matriz = pd.DataFrame(
        [
            {
                "Orden": 1,
                "Iniciativa": "Motor de reglas crediticias + estandarización de entrada de pedidos",
                "Impacto": "Muy alto",
                "Esfuerzo": "Medio",
                "Métricas y adopción": "Reduce espera de aprobación de ~48h a <=4h; recorta 40 min/pedido (180–220 pedidos/mes); meta >=85% adopción.",
            },
            {
                "Orden": 2,
                "Iniciativa": "Validación previa CIF/FOB y conciliación automática de facturación",
                "Impacto": "Alto",
                "Esfuerzo": "Medio",
                "Métricas y adopción": "Ataca fletes (+57,1% anual) y reentregas (+245,2% anual); acelera cierre de 7 a <=2 días hábiles.",
            },
            {
                "Orden": 3,
                "Iniciativa": "Scoring predictivo de cobranza (PDD) y tablero de SLAs en tiempo real",
                "Impacto": "Alto",
                "Esfuerzo": "Alto",
                "Métricas y adopción": "Contiene PDD (+152,3% vs. ppto) y cancelaciones (+120,5%); seguimiento continuo de SLAs.",
            },
        ]
    )
    gestion_cambio = [
        "Capacitación práctica por rol en Finanzas, Crédito, Cobranzas, Ventas, Administración y Logística.",
        "Human-in-the-Loop claro en decisiones críticas y cierre contable para reducir resistencia al cambio.",
        "Seguimiento de adopción y SLAs con enfoque de mejora continua, sin métricas punitivas.",
    ]
    return {"matriz": matriz, "gestion_cambio": gestion_cambio}


def obtener_gobernanza_ia() -> dict[str, object]:
    return {
        "permitido": (
            "Análisis de datos agregados, extracción asistida de propuestas con revisión "
            "humana, borradores de reportes y escenarios de planificación."
        ),
        "prohibido": (
            "Subir datos personales sensibles o confidenciales sin anonimización ni base "
            "legal; aprobar créditos fuera de política o cerrar estados contables sin "
            "validación humana responsable."
        ),
        "riesgos_datos": (
            "Sesgos crediticios históricos y cumplimiento de Ley 25.326, Decreto 1558/2001 "
            "y guías de la AAIP (incluyendo transferencias internacionales de datos). "
            "Mitigación: minimización, anonimización, control de accesos y trazabilidad."
        ),
        "comite_auditoria": (
            "Comité integrado por CEO, Finanzas, Tecnología y Seguridad, Legal/Compliance, "
            "Operaciones, Crédito y Cobranzas, y Ventas; auditorías trimestrales."
        ),
    }


def obtener_matriz_sipoc() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Proveedores (S)": "Consultores de Ventas B2B y SDRs",
                "Entradas (I)": "Propuesta comercial firmada en PDF",
                "Proceso (P)": "1. Recepción y selección de propuestas",
                "Salidas (O)": "Orden de venta registrada y priorizada",
                "Clientes (C)": "Asistentes financieros (Crédito)",
            },
            {
                "Proveedores (S)": "Clientes Corporativos (Compradores B2B)",
                "Entradas (I)": "Datos fiscales/registrales, dirección y condición de pago",
                "Proceso (P)": "2. Consulta a buró de crédito e historial",
                "Salidas (O)": "Dictamen crediticio y límite evaluado",
                "Clientes (C)": "Gerente Financiero (Aprobador)",
            },
            {
                "Proveedores (S)": "Buró de crédito (Serasa Experian) y ERP legado",
                "Entradas (I)": "Score, protestos/deudas, compras previas y planilla de límites",
                "Proceso (P)": "3. Submisión y aprobación de límite de crédito",
                "Salidas (O)": "Autorización formal de facturación a plazo",
                "Clientes (C)": "Facturación / Contabilidad",
            },
            {
                "Proveedores (S)": "Gerente Financiero / Reglas comerciales",
                "Entradas (I)": "Aprobación, catálogo de productos/precios y plazos",
                "Proceso (P)": "4. Emisión de comprobante fiscal y condiciones de cobro",
                "Salidas (O)": "Factura / comprobante fiscal y cronograma de cobro",
                "Clientes (C)": "Cliente comprador y Contabilidad",
            },
            {
                "Proveedores (S)": "Centro de distribución (SC) y Transportadoras",
                "Entradas (I)": "Tabla de fletes homologados, reglas CIF/FOB y rutas",
                "Proceso (P)": "5. Transmisión de orden de expedición y despacho",
                "Salidas (O)": "Orden de picking, minuta de embarque y despacho",
                "Clientes (C)": "Equipo de CD y Transportadora / Cliente",
            },
        ]
    )


def obtener_ishikawa_6m() -> dict[str, str]:
    return {
        "Método (Procesos y Procedimientos)": "Sin POP estandarizado; dependencia de correos manuales; sin matriz de alzada automática; reglas CIF/FOB sin verificar antes del cierre.",
        "Máquina (Sistemas y Tecnología)": "ERP legado sin API de integración; ausencia de OCR/IA para PDF; 3 planillas locales sin sincronizar (crédito, precios, fletes).",
        "Mano de Obra (Personas y Competencias)": "Analistas sobrecargados digitando y copiando datos (40 min/pedido); desgaste en cierres; aprobación gerencial centralizada (hasta 48h).",
        "Material (Insumos y Documentos)": "Propuestas con campos incompletos; divergencia de códigos de producto entre PDF y ERP; falta de validación previa de dirección.",
        "Medición (Indicadores y Metas)": "Sin SLA por etapa en tiempo real; visibilidad tardía de retrasos al cierre mensual; sin control del pipeline represado por área.",
        "Medio Ambiente (Cultura y Comunicación)": "Fricción entre ventas, finanzas y CD; cultura reactiva de 'apagar incendios' en vez de atacar causas raíz.",
    }


def obtener_tres_causas_principales() -> list[str]:
    return [
        "Aprobación manual centralizada sin matriz de alzada automática (retención de hasta 24–48h hábiles incluso en pedidos recurrentes de bajo monto).",
        "Fragmentación operativa entre ERP legado sin API y planillas locales manuales (40 min por pedido y retraso de 5 días en el cierre contable).",
        "Falta de validación previa de datos, códigos/precios y reglas logísticas CIF/FOB (fletes urgentes, reentregas, cancelaciones y demoras en CD).",
    ]


def obtener_intervencion_prioritaria() -> str:
    return (
        "Estandarizar la captura de propuestas y automatizar la pre-evaluación crediticia "
        "mediante una matriz de alzada por monto, score y comportamiento histórico (con "
        "Human-in-the-Loop en excepciones), destrabando demoras de 24–48h y reduciendo "
        "cancelaciones B2B."
    )


def obtener_anomalias_detectadas() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Tipo": "Error comprobado",
                "Anomalía": "Ingresos brutos no concilian entre hojas: P&L USD 48,50M vs. Productos USD 47,40M real (ppto USD 48,60M vs. USD 48,00M).",
                "Posibles causas": "La hoja de productos podría estar neta de cancelaciones u otra base/corte, aunque tampoco cierra exacto.",
                "Impacto financiero": "Diferencia de USD 1,10M en real / USD 0,60M en ppto; la variación de ingresos pasa de -USD 0,10M (P&L) a -USD 0,60M (Productos).",
                "A validar": "Definir fuente oficial de ingresos y conciliar con facturación / ERP.",
            },
            {
                "Tipo": "Error comprobado",
                "Anomalía": "Participación y margen por producto no recalculan: ErgoPro 48,5% declarado vs. 50,3% real; margen total 43,8% vs. 45,0% ponderado.",
                "Posibles causas": "Porcentajes cargados como texto fijo y base de cálculo del margen no definida.",
                "Impacto financiero": "Lucro bruto implícito por producto de USD 21,33M vs. USD 18,43M en P&L (brecha de USD 2,90M).",
                "A validar": "Confirmar definición de 'Margen Bruta Media' y presupuesto por línea.",
            },
            {
                "Tipo": "Desvío crítico",
                "Anomalía": "EBITDA real de USD 5,77M vs. ppto de USD 9,85M (-41,41%); el 82% de la brecha se concentra en T3–T4.",
                "Posibles causas": "Logística, cancelaciones e incobrabilidad crecen más rápido que los ingresos (+23,5% T1->T4).",
                "Impacto financiero": "-USD 4,08M en EBITDA y -USD 2,86M en lucro líquido anual.",
                "A validar": "Ejecutar plan de contención con responsables y fechas por frente.",
            },
            {
                "Tipo": "Desvío crítico",
                "Anomalía": "Fletes y logística +57,14% vs. ppto (7,7% de ingresos vs. 4,9% ppto); reentregas y multas +245,24%.",
                "Posibles causas": "Fletes exprés y duplicados por captura manual de la propuesta a la orden de expedición.",
                "Impacto financiero": "Impacto desfavorable combinado de -USD 1,88M (-USD 1,36M fletes y -USD 0,52M reentregas/multas).",
                "A validar": "Desglosar por tipo de flete y conciliar con la cifra anual reportada en cuellos de botella.",
            },
            {
                "Tipo": "Desvío crítico",
                "Anomalía": "Cancelaciones y descartes +120,54% vs. ppto (1,8% -> 3,1% de ingresos brutos de T1 a T4).",
                "Posibles causas": "Demoras en homologación crediticia B2B (~48h) y fricciones logísticas/de despacho.",
                "Impacto financiero": "-USD 0,68M vs. presupuesto (USD 1,235M real anual).",
                "A validar": "Clasificar cancelaciones por motivo comercial, crediticio o logístico.",
            },
            {
                "Tipo": "Desvío crítico",
                "Anomalía": "Provisión de deudores dudosos (PDD) +152,27% vs. ppto (+212% en T4).",
                "Posibles causas": "Cobranza manual y mora B2B declarada superior a la meta.",
                "Impacto financiero": "-USD 0,67M vs. presupuesto.",
                "A validar": "Revisar antigüedad de cartera (aging) y criterio de cálculo de mora/PDD.",
            },
            {
                "Tipo": "Posible anomalía",
                "Anomalía": "Impuesto equivalente al 34,0% de (EBITDA - financieros) en las 8 observaciones; sin línea explícita de D&A; financieros +30,9% vs. ppto.",
                "Posibles causas": "Cálculo mecánico en planilla que implica D&A = 0.",
                "Impacto financiero": "El lucro líquido cae -47,9% frente a -41,4% del EBITDA.",
                "A validar": "Confirmar estructura de D&A, base imponible real y tasa efectiva.",
            },
            {
                "Tipo": "Posible anomalía",
                "Anomalía": "Sin año calendario ni tipo de cambio documentado; conceptos fiscales/operativos sugieren origen en reales (BRL) presentados en USD.",
                "Posibles causas": "Conversión desde moneda local sin registrar tasa de cambio ni período fiscal.",
                "Impacto financiero": "No cuantificable sin tipo de cambio y criterio contable.",
                "A validar": "Documentar año fiscal, moneda funcional y tipo de cambio aplicado.",
            },
            {
                "Tipo": "Posible anomalía",
                "Anomalía": "Libro sin fórmulas dinámicas (valores fijos), idiomas mezclados y porcentajes como texto; cierre contable de 7 días vs. meta de 2.",
                "Posibles causas": "Consolidación manual de planillas y falta de automatización contable.",
                "Impacto financiero": "Riesgo operativo y de error de transcripción en cierres.",
                "A validar": "Estandarizar controles de integridad y tiempos de cierre.",
            },
        ]
    )


def obtener_proyeccion_escenarios_usd() -> pd.DataFrame:
    t4_usd = {
        "Ingresos brutos": 13_400_000.0,
        "Costos operativos (CMV)": -5_830_000.0,
        "Gastos logísticos (fletes + reentregas)": -1_480_000.0,
        "Ingresos netos": 10_702_000.0,
        "Margen bruto (lucro bruto)": 4_872_000.0,
        "EBITDA": 1_002_000.0,
        "Resultado neto": 450_120.0,
    }
    escenarios_k = {
        "Conservador": {
            "Ingresos brutos": 13_888_600.0,
            "Costos operativos (CMV)": -6_128_200.0,
            "Gastos logísticos (fletes + reentregas)": -1_708_200.0,
            "Ingresos netos": 11_030_300.0,
            "Margen bruto (lucro bruto)": 4_902_200.0,
            "EBITDA": 624_300.0,
            "Resultado neto": 176_600.0,
        },
        "Base": {
            "Ingresos brutos": 14_377_200.0,
            "Costos operativos (CMV)": -6_255_200.0,
            "Gastos logísticos (fletes + reentregas)": -1_587_900.0,
            "Ingresos netos": 11_482_500.0,
            "Margen bruto (lucro bruto)": 5_227_300.0,
            "EBITDA": 1_075_100.0,
            "Resultado neto": 498_300.0,
        },
        "Optimista": {
            "Ingresos brutos": 14_511_500.0,
            "Costos operativos (CMV)": -6_127_500.0,
            "Gastos logísticos (fletes + reentregas)": -1_190_500.0,
            "Ingresos netos": 11_733_000.0,
            "Margen bruto (lucro bruto)": 5_605_600.0,
            "EBITDA": 2_061_500.0,
            "Resultado neto": 1_149_400.0,
        },
    }

    filas = []
    for concepto, base_t4 in t4_usd.items():
        fila = {"Concepto (USD)": concepto, "T4 Real": formatear_moneda(base_t4)}
        for nombre_esc, vals in escenarios_k.items():
            v_proy = vals[concepto]
            var_pct = ((v_proy - base_t4) / abs(base_t4)) * 100
            fila[nombre_esc] = f"{formatear_moneda(v_proy)} ({var_pct:+.1f}%)"
        filas.append(fila)

    for etiqueta, k_num in [
        ("Margen bruto % (s/ netos)", "Margen bruto (lucro bruto)"),
        ("Margen EBITDA % (s/ netos)", "EBITDA"),
    ]:
        m_t4 = (t4_usd[k_num] / t4_usd["Ingresos netos"]) * 100
        fila = {"Concepto (USD)": etiqueta, "T4 Real": formatear_porcentaje(m_t4)}
        for nombre_esc, vals in escenarios_k.items():
            m_p = (vals[k_num] / vals["Ingresos netos"]) * 100
            fila[nombre_esc] = formatear_porcentaje(m_p)
        filas.append(fila)

    return pd.DataFrame(filas)


def obtener_detalle_escenarios() -> list[dict[str, str]]:
    return [
        {
            "Escenario": "Conservador (+3,65% ingresos QoQ)",
            "Método": "Run-rate T4; ingresos crecen al 50% del promedio QoQ histórico; cada ratio de costo prolonga su deriva trimestral T1->T4 solo si empeora.",
            "Supuestos": "Cancelaciones 3,58%, fletes 10,05%, materia prima 36,05% e incobrables 3,39% sobre ingresos brutos; financieros +USD 36.700; impuesto 34%.",
            "Riesgos": "Continúa el deterioro operativo trimestral; EBITDA cae -37,7% vs. T4 real (USD 624.300) y resultado neto -60,8% (USD 176.600).",
        },
        {
            "Escenario": "Base (+7,29% ingresos QoQ)",
            "Método": "Run-rate T4: ratios de costo del T4 real y crecimiento igual al promedio de los tres saltos QoQ observados (8,3%, 6,4%, 7,2%).",
            "Supuestos": "Cancelaciones 3,13%, fletes 9,10%, reentregas 1,94% y materia prima 35,45% iguales a T4; financieros USD 320.000; impuesto 34%.",
            "Riesgos": "Asume continuidad del crecimiento sin estacionalidad medible (solo 1 año de datos); en T3 y T4 los ingresos cerraron bajo presupuesto.",
        },
        {
            "Escenario": "Optimista (+8,29% ingresos QoQ)",
            "Método": "Crecimiento igual al máximo salto trimestral observado; cierra el 50% de la brecha vs. presupuesto T4 en cada ratio con desvío.",
            "Supuestos": "Cancelaciones 2,15%, fletes 7,02%, reentregas 1,19%, incobrables 1,91% y materia prima 34,39%; financieros USD 320.000; impuesto 34%.",
            "Riesgos": "Exige ejecución rápida en crédito, fletes y cobranza; requiere planes formales de mitigación no documentados aún en la planilla.",
        },
    ]


def obtener_sensibilidad_base_usd() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Choque (escenario Base)": "+1 p.p. crecimiento de ingresos",
                "Impacto EBITDA (USD)": formatear_moneda(10_000.0),
                "Impacto Resultado Neto (USD)": formatear_moneda(6_600.0),
            },
            {
                "Choque (escenario Base)": "+1 p.p. fletes y logística",
                "Impacto EBITDA (USD)": formatear_moneda(-143_800.0),
                "Impacto Resultado Neto (USD)": formatear_moneda(-94_900.0),
            },
            {
                "Choque (escenario Base)": "+0,5 p.p. cancelaciones",
                "Impacto EBITDA (USD)": formatear_moneda(-71_900.0),
                "Impacto Resultado Neto (USD)": formatear_moneda(-47_400.0),
            },
            {
                "Choque (escenario Base)": "+1 p.p. materia prima",
                "Impacto EBITDA (USD)": formatear_moneda(-143_800.0),
                "Impacto Resultado Neto (USD)": formatear_moneda(-94_900.0),
            },
            {
                "Choque (escenario Base)": "+1 p.p. incobrables",
                "Impacto EBITDA (USD)": formatear_moneda(-143_800.0),
                "Impacto Resultado Neto (USD)": formatear_moneda(-94_900.0),
            },
        ]
    )


def obtener_conclusion_proyeccion() -> str:
    return (
        "Aviso de rigor: solo existen 4 trimestres históricos (un único año, sin "
        "estacionalidad estimable) y no hay presupuesto cargado para el próximo trimestre; "
        "por ello se presentan escenarios de planificación con reglas explícitas y no un "
        "modelo predictivo entrenado.\n\n"
        "Conclusión ejecutiva: el escenario Base replica la capacidad del T4 con un EBITDA "
        "de USD 1.075.100 (margen 9,4% sobre ingresos netos), lejos de los USD 2.889.000 "
        "presupuestados para el T4. El rango entre Conservador (USD 624.300) y Optimista "
        "(USD 2.061.500) depende principalmente de contener los ratios de costos (fletes, "
        "cancelaciones, incobrables y materia prima) más que de acelerar el volumen."
    )


def exportar_plantilla_ruta4_markdown(
    nombre: str, correo: str, cohorte: str
) -> str:
    ctx = obtener_contexto_operativo()
    sipoc_md = obtener_matriz_sipoc().to_markdown(index=False)
    ishikawa_md = "\n".join(
        f"- **{k}:** {v}" for k, v in obtener_ishikawa_6m().items()
    )
    causas_md = "\n".join(f"- {c}" for c in obtener_tres_causas_principales())
    anomalias_md = obtener_anomalias_detectadas().to_markdown(index=False)
    proy_md = obtener_proyeccion_escenarios_usd().to_markdown(index=False)
    sens_md = obtener_sensibilidad_base_usd().to_markdown(index=False)

    return (
        f"# CHALLENGE ONE G11 — AI FOR BUSINESS · RUTA 4 (FINANZAS Y OPERACIONES)\n\n"
        f"**Nombre:** {nombre or 'No especificado'} | **Correo:** {correo or 'No especificado'} | **Cohorte:** {cohorte or 'G11'}\n\n"
        f"## Contexto en Taranis Black\n"
        f"- **Público destinatario:** {ctx['Público destinatario']}\n"
        f"- **Problema por resolver:** {ctx['Problema por resolver']}\n\n"
        f"## Resumen Ejecutivo (Dirigido a la CEO de Taranis Black)\n\n{obtener_resumen_ceo()}\n\n"
        f"## Parte 1 — Ruta 0 (Base Estratégica)\n"
        f"### Etapa 1: AI Canvas e Identificación de Oportunidades\n"
        + "\n".join(
            f"- **{item['Iniciativa']}** ({item['Tipo de IA']}): {item['Justificación']} *HITL:* {item['Supervisión humana (HITL)']}"
            for item in obtener_ai_canvas()
        )
        + "\n\n### Etapa 2: Priorización, Métricas y Gestión del Cambio\n"
        + obtener_priorizacion_y_cambio()["matriz"].to_markdown(index=False)
        + "\n"
        + "\n".join(f"- {g}" for g in obtener_priorizacion_y_cambio()["gestion_cambio"])
        + "\n\n### Etapa 3: Gobernanza, Ética y Cumplimiento\n"
        + f"- **Permitido:** {obtener_gobernanza_ia()['permitido']}\n"
        + f"- **Prohibido:** {obtener_gobernanza_ia()['prohibido']}\n"
        + f"- **Riesgos y datos:** {obtener_gobernanza_ia()['riesgos_datos']}\n"
        + f"- **Comité y auditoría:** {obtener_gobernanza_ia()['comite_auditoria']}\n\n"
        f"## Parte 2 — Ruta 4 (Finanzas y Operaciones)\n"
        f"### Etapa 1: Matriz SIPOC e Ishikawa (6M)\n\n{sipoc_md}\n\n{ishikawa_md}\n\n"
        f"**3 causas principales:**\n{causas_md}\n\n"
        f"**Intervención prioritaria:** {obtener_intervencion_prioritaria()}\n\n"
        f"### Etapa 2: Anomalías y Proyección Trimestral (USD)\n\n{anomalias_md}\n\n"
        f"### Proyección T+1 por Escenarios (USD)\n\n{proy_md}\n\n"
        f"### Sensibilidad (Escenario Base)\n\n{sens_md}\n\n"
        f"**Conclusión:** {obtener_conclusion_proyeccion()}\n"
    )


def exportar_plantilla_ruta4_pdf(
    nombre: str, correo: str, cohorte: str
) -> bytes:
    """Genera en PDF el desarrollo completo de la Plantilla Ruta 4."""
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_fill_color(24, 59, 91)
    pdf.rect(0, 0, 210, 24, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_xy(12, 6)
    pdf.cell(
        0,
        6,
        limpiar_texto_pdf("CHALLENGE ONE G11 - RUTA 4: IA PARA FINANZAS Y OPERACIONES"),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_font("Helvetica", "", 9)
    pdf.set_x(12)
    pdf.cell(
        0,
        5,
        limpiar_texto_pdf(
            f"Taranis Black | {nombre or 'N/D'} | {correo or 'N/D'} | Cohorte: {cohorte or 'G11'}"
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.set_y(29)
    pdf.set_text_color(35, 48, 68)

    secciones = [
        ("Resumen Ejecutivo para la CEO", obtener_resumen_ceo()),
        (
            "Parte 1 - Ruta 0 (AI Canvas, Priorización y Gobernanza)",
            "Casos de uso: (1) IA Generativa + reglas para propuestas PDF y validación de órdenes; "
            "(2) IA Predictiva para riesgo crediticio B2B, mora y proyección; (3) Automatización "
            "tradicional para conciliación y despacho, con Human-in-the-Loop en excepciones y cierres.\n"
            "Prioridad 1: motor de reglas crediticias y estandarización de entrada (meta <=4h).\n"
            "Gobernanza: datos anonimizados/protegidos (Ley 25.326 / Decreto 1558/2001 / AAIP), "
            "sin aprobaciones autónomas sobre umbral y con comité de auditoría trimestral.",
        ),
        (
            "Parte 2 - Etapa 1: Ishikawa (6M), 3 Causas y Prioridad",
            "\n".join(f"* {k}: {v}" for k, v in obtener_ishikawa_6m().items())
            + "\n\n3 causas principales:\n"
            + "\n".join(f"- {c}" for c in obtener_tres_causas_principales())
            + "\n\nIntervención prioritaria: "
            + obtener_intervencion_prioritaria(),
        ),
        (
            "Parte 2 - Etapa 2: Anomalías y Escenarios T+1 (USD)",
            obtener_conclusion_proyeccion(),
        ),
    ]

    for titulo, cuerpo in secciones:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(36, 76, 112)
        pdf.cell(0, 7, limpiar_texto_pdf(titulo), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(35, 48, 68)
        pdf.multi_cell(0, 5, limpiar_texto_pdf(cuerpo))
        pdf.ln(3)

    return bytes(pdf.output())
