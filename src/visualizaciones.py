# """Gráficos Plotly en español para comparativos financieros en USD."""

# import pandas as pd
# import plotly.express as px
# import plotly.graph_objects as go

# from src.formatacao import formatar_moeda

# ORDEM_PERIODOS = ["T1", "T2", "T3", "T4"]


# def grafico_orcado_realizado(datos: pd.DataFrame) -> go.Figure | None:
#     """Crea barras agrupadas comparando Presupuestado vs. Real sin agregar filas."""
#     validos = datos.dropna(subset=["Orçado (R$)", "Realizado (R$)"])
#     if validos.empty:
#         return None

#     fig = go.Figure()
#     rotulos = [
#         f"{linha.Indicador} — {linha.Período}"
#         for linha in validos.itertuples(index=False)
#     ]
#     for columna, nombre, color in (
#         ("Orçado (R$)", "Presupuestado", "#244c70"),
#         ("Realizado (R$)", "Real", "#ed9b40"),
#     ):
#         valores = validos[columna].tolist()
#         fig.add_trace(
#             go.Bar(
#                 name=nombre,
#                 x=rotulos,
#                 y=valores,
#                 text=[formatar_moeda(v) for v in valores],
#                 textposition="auto",
#                 marker_color=color,
#                 customdata=validos[["Indicador", "Período"]].to_numpy(),
#                 hovertemplate=(
#                     "%{customdata[0]}<br>Período: %{customdata[1]}"
#                     f"<br>{nombre}: USD %{{y:,.2f}}<extra></extra>"
#                 ),
#             )
#         )
#     fig.update_layout(
#         title="Presupuestado vs. Real (USD)",
#         barmode="group",
#         xaxis_title="Indicador y período",
#         yaxis_title="Monto (USD)",
#         yaxis_tickprefix="USD ",
#         yaxis_tickformat=",.0f",
#         legend_title="Serie",
#         template="plotly_white",
#     )
#     return fig


# def grafico_evolucao(datos: pd.DataFrame) -> go.Figure | None:
#     """Muestra la evolución trimestral (T1–T4); excluye el total anual."""
#     trimestrales = datos[datos["Período"].isin(ORDEM_PERIODOS)].copy()
#     if trimestrales.empty:
#         return None

#     largo = trimestrales.melt(
#         id_vars=["Indicador", "Categoria", "Período"],
#         value_vars=["Orçado (R$)", "Realizado (R$)"],
#         var_name="Serie",
#         value_name="Monto (USD)",
#     ).dropna(subset=["Monto (USD)"])
#     if largo.empty:
#         return None

#     fig = px.line(
#         largo,
#         x="Período",
#         y="Monto (USD)",
#         color="Indicador",
#         line_dash="Serie",
#         markers=True,
#         category_orders={"Período": ORDEM_PERIODOS},
#         hover_data=["Categoria"],
#         template="plotly_white",
#         title="Evolución trimestral (T1–T4)",
#     )
#     fig.update_layout(
#         xaxis_title="Período",
#         yaxis_title="Monto (USD)",
#         yaxis_tickprefix="USD ",
#         yaxis_tickformat=",.0f",
#         legend_title="Indicador / serie",
#     )
#     return fig


# def grafico_maiores_desvios(
#     datos: pd.DataFrame, limite: int = 10
# ) -> go.Figure | None:
#     """Ordena los mayores desvíos desfavorables por magnitud absoluta."""
#     desfavorables = datos[datos["Classificação"].eq("Desfavorable")].dropna(
#         subset=["Desvio absoluto (R$)"]
#     )
#     if desfavorables.empty:
#         return None

#     maiores = desfavorables.assign(
#         Magnitud=desfavorables["Desvio absoluto (R$)"].abs()
#     ).nlargest(limite, "Magnitud")
#     maiores = maiores.sort_values("Magnitud", ascending=True)
#     rotulos = [
#         f"{linha.Indicador} — {linha.Período}"
#         for linha in maiores.itertuples(index=False)
#     ]
#     fig = go.Figure(
#         go.Bar(
#             x=maiores["Magnitud"],
#             y=rotulos,
#             orientation="h",
#             marker_color="#c94c4c",
#             text=[formatar_moeda(v) for v in maiores["Magnitud"]],
#             textposition="auto",
#             customdata=maiores[
#                 ["Desvio absoluto (R$)", "Desvio percentual (%)", "Categoria"]
#             ].to_numpy(),
#             hovertemplate=(
#                 "%{y}<br>Magnitud: USD %{x:,.2f}"
#                 "<br>Desvío con signo: USD %{customdata[0]:,.2f}"
#                 "<br>Desvío porcentual: %{customdata[1]:.2f}%"
#                 "<br>Categoría: %{customdata[2]}<extra></extra>"
#             ),
#         )
#     )
#     fig.update_layout(
#         title="Mayores desvíos financieros desfavorables",
#         xaxis_title="Magnitud del desvío desfavorable (USD)",
#         yaxis_title="Indicador y período",
#         xaxis_tickprefix="USD ",
#         xaxis_tickformat=",.0f",
#         template="plotly_white",
#     )
#     return fig


"""Gráficos Plotly en español para comparativos financieros en USD."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.formato import formatear_moneda

ORDEN_PERIODOS = ["T1", "T2", "T3", "T4"]


def grafico_presupuestado_real(datos: pd.DataFrame) -> go.Figure | None:
    """Crea barras agrupadas comparando Presupuestado vs. Real sin agregar filas."""
    validos = datos.dropna(subset=["Presupuestado (USD)", "Real (USD)"])
    if validos.empty:
        return None

    fig = go.Figure()
    rotulos = [
        f"{fila.Indicador} — {fila.Período}"
        for fila in validos.itertuples(index=False)
    ]
    for columna, nombre, color in (
        ("Presupuestado (USD)", "Presupuestado", "#244c70"),
        ("Real (USD)", "Real", "#ed9b40"),
    ):
        valores = validos[columna].tolist()
        fig.add_trace(
            go.Bar(
                name=nombre,
                x=rotulos,
                y=valores,
                text=[formatear_moneda(v) for v in valores],
                textposition="auto",
                marker_color=color,
                customdata=validos[["Indicador", "Período"]].to_numpy(),
                hovertemplate=(
                    "%{customdata[0]}<br>Período: %{customdata[1]}"
                    f"<br>{nombre}: USD %{{y:,.2f}}<extra></extra>"
                ),
            )
        )
    fig.update_layout(
        title="Presupuestado vs. Real (USD)",
        barmode="group",
        xaxis_title="Indicador y período",
        yaxis_title="Monto (USD)",
        yaxis_tickprefix="USD ",
        yaxis_tickformat=",.0f",
        legend_title="Serie",
        template="plotly_white",
    )
    return fig


def grafico_evolucion(datos: pd.DataFrame) -> go.Figure | None:
    """Muestra la evolución trimestral (T1–T4); excluye el total anual."""
    trimestrales = datos[datos["Período"].isin(ORDEN_PERIODOS)].copy()
    if trimestrales.empty:
        return None

    largo = trimestrales.melt(
        id_vars=["Indicador", "Categoría", "Período"],
        value_vars=["Presupuestado (USD)", "Real (USD)"],
        var_name="Serie",
        value_name="Monto (USD)",
    ).dropna(subset=["Monto (USD)"])
    if largo.empty:
        return None

    fig = px.line(
        largo,
        x="Período",
        y="Monto (USD)",
        color="Indicador",
        line_dash="Serie",
        markers=True,
        category_orders={"Período": ORDEN_PERIODOS},
        hover_data=["Categoría"],
        template="plotly_white",
        title="Evolución trimestral (T1–T4)",
    )
    fig.update_layout(
        xaxis_title="Período",
        yaxis_title="Monto (USD)",
        yaxis_tickprefix="USD ",
        yaxis_tickformat=",.0f",
        legend_title="Indicador / serie",
    )
    return fig


def grafico_mayores_desvios(
    datos: pd.DataFrame, limite: int = 10
) -> go.Figure | None:
    """Ordena los mayores desvíos desfavorables por magnitud absoluta."""
    desfavorables = datos[datos["Clasificación"].eq("Desfavorable")].dropna(
        subset=["Desvío absoluto (USD)"]
    )
    if desfavorables.empty:
        return None

    mayores = desfavorables.assign(
        Magnitud=desfavorables["Desvío absoluto (USD)"].abs()
    ).nlargest(limite, "Magnitud")
    mayores = mayores.sort_values("Magnitud", ascending=True)
    rotulos = [
        f"{fila.Indicador} — {fila.Período}"
        for fila in mayores.itertuples(index=False)
    ]
    fig = go.Figure(
        go.Bar(
            x=mayores["Magnitud"],
            y=rotulos,
            orientation="h",
            marker_color="#c94c4c",
            text=[formatear_moneda(v) for v in mayores["Magnitud"]],
            textposition="auto",
            customdata=mayores[
                ["Desvío absoluto (USD)", "Desvío porcentual (%)", "Categoría"]
            ].to_numpy(),
            hovertemplate=(
                "%{y}<br>Magnitud: USD %{x:,.2f}"
                "<br>Desvío con signo: USD %{customdata[0]:,.2f}"
                "<br>Desvío porcentual: %{customdata[1]:.2f}%"
                "<br>Categoría: %{customdata[2]}<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title="Mayores desvíos financieros desfavorables",
        xaxis_title="Magnitud del desvío desfavorable (USD)",
        yaxis_title="Indicador y período",
        xaxis_tickprefix="USD ",
        xaxis_tickformat=",.0f",
        template="plotly_white",
    )
    return fig