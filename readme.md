# Taranis Black — Tablero Financiero y Reto Ruta 4

Aplicación interactiva hecha con **Python y Streamlit** para analizar el presupuesto vs. real de **Taranis Black** (en USD) y desarrollar el reto de **Finanzas y Operaciones (Ruta 4 — Challenge ONE G11)**[cite: 24, 26].

## ¿Qué vas a encontrar en la app?

La aplicación se divide en **4 pestañas**[cite: 24]:

1. **Tablero Financiero (Excel USD):** permite leer el archivo Excel de `data/` (o subir otro `.xlsx`), filtrar por período, categoría e indicador, ver alertas de desvíos y descargar un informe ejecutivo en **PDF** o **HTML**[cite: 24, 26].
2. **Plantilla Ruta 4 (Desarrollo):** reúne el análisis estratégico, AI Canvas, matriz SIPOC, diagrama de Ishikawa (6M), anomalías, proyección trimestral (`T+1`) y exportación en **Markdown (`.md`)** y **PDF**[cite: 24].
3. **Dashboard Ejecutivo:** muestra una vista ejecutiva rápida de los indicadores, comparativos y escenarios.
4. **Análisis Avanzado & ROI:** incluye el cálculo de ROI de iniciativas de IA, gráfico *Waterfall* de EBITDA, mapa de calor (*Heatmap*) de KPIs y concentración de riesgo por línea de producto[cite: 25].

## Estructura del proyecto

* `app.py`: archivo principal que inicia la aplicación web en Streamlit[cite: 24, 26].
* `src/`: código con los cálculos financieros, gráficos, reportes y análisis[cite: 24, 25, 26].
* `data/`: planillas y documentos de ejemplo (`05_Finanzas_Presupuesto_vs_Real.xlsx` y `06_Descripcion_del_proceso_operativo_SIPOC.docx`)[cite: 24, 26].
* `tests/`: pruebas automáticas para verificar que las funciones y reportes funcionen bien[cite: 26].
* `requirements.txt`: lista de librerías de Python necesarias para ejecutar el proyecto[cite: 26].

## Paso a paso para instalar y ejecutar

 ## 1. Descargar o clonar el repositorio
Abre una terminal y ejecuta:

```bash
git clone https://github.com/wgekko/alura_reto4_finanzas_taranis_black.git
cd alura_reto4_finanzas_taranis_black
```

si desean cambiar los estilos de textos y background 
deben crear una carpeta .streamlit y dentro de ella un archivo config.toml 
con este codigo dentro 

"[theme]
base = "light"
primaryColor = "#1F4E79"
backgroundColor = "#F7F9FB"
secondaryBackgroundColor = "#FFFFFF"
textColor = "#1E293B"
font = "sans serif"
"

Con el entorno activado, instala todo lo que necesita el proyecto:

Bash
pip install -r requirements.txt

- Ejecutar la aplicación
Corre el siguiente comando en la terminal:

Bash
streamlit run app.py

Cómo correr las pruebas (opcional)
Si quieres comprobar que todo el código funciona sin errores, ejecuta en la terminal:

Bash
pytest -v

video demo 



https://github.com/user-attachments/assets/7ecd02a7-be32-4e70-911e-61f98da22ea3



