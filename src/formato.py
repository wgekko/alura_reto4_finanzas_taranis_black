# """Formateadores compartidos para valores financieros en la interfaz."""

# import pandas as pd


# def formatar_moeda(valor: object) -> str:
#     """Formatea un valor numérico en dólares (USD), preservando signo y ausencias."""
#     if valor is None or pd.isna(valor):
#         return "—"
#     numero = float(valor)
#     formateado = (
#         f"{abs(numero):,.2f}"
#         .replace(",", "X")
#         .replace(".", ",")
#         .replace("X", ".")
#     )
#     signo = "-" if numero < 0 else ""
#     return f"{signo}USD {formateado}"


# def formatar_percentual(valor: object) -> str:
#     """Formatea un porcentaje o indica que no está disponible."""
#     if valor is None or pd.isna(valor):
#         return "—"
#     return f"{float(valor):.2f}%"

"""Formateadores compartidos para valores financieros en la interfaz."""

import pandas as pd


def formatear_moneda(valor: object) -> str:
    """Formatea un valor numérico en dólares (USD), preservando signo y ausencias."""
    if valor is None or pd.isna(valor):
        return "—"
    numero = float(valor)
    formateado = (
        f"{abs(numero):,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )
    signo = "-" if numero < 0 else ""
    return f"{signo}USD {formateado}"


def formatear_porcentaje(valor: object) -> str:
    """Formatea un porcentaje o indica que no está disponible."""
    if valor is None or pd.isna(valor):
        return "—"
    return f"{float(valor):.2f}%"