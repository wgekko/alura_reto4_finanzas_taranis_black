import unittest

import pandas as pd

from src.visualizaciones import (
    grafico_evolucion,
    grafico_mayores_desvios,
    grafico_presupuestado_real,
)


class VisualizacionesTests(unittest.TestCase):
    def setUp(self):
        self.datos = pd.DataFrame(
            [
                ["Ingresos", "ingreso", "T1", 100.0, 90.0, -10.0, -10.0, "Desfavorable"],
                ["Ingresos", "ingreso", "T2", 120.0, 130.0, 10.0, 8.33, "Favorable"],
                ["Fletes", "gasto", "T1", -20.0, -25.0, -5.0, 25.0, "Desfavorable"],
                ["Ingresos", "ingreso", "Anual", 220.0, 220.0, 0.0, 0.0, "Neutro"],
            ],
            columns=[
                "Indicador",
                "Categoría",
                "Período",
                "Presupuestado (USD)",
                "Real (USD)",
                "Desvío absoluto (USD)",
                "Desvío porcentual (%)",
                "Clasificación",
            ],
        )

    def test_barras_comparan_presupuestado_y_real_sin_agregar(self):
        figura = grafico_presupuestado_real(self.datos)

        self.assertIsNotNone(figura)
        self.assertEqual(len(figura.data), 2)
        self.assertEqual(len(figura.data[0].x), len(self.datos))
        self.assertIn("T1", figura.data[0].x[0])
        self.assertEqual(figura.data[0].y[0], 100.0)
        self.assertEqual(figura.data[1].y[0], 90.0)

    def test_evolucion_temporal_omite_total_anual(self):
        figura = grafico_evolucion(self.datos)

        self.assertIsNotNone(figura)
        self.assertEqual(list(figura.data[0].x), ["T1", "T2"])

    def test_mayores_desvios_excluyen_favorables(self):
        figura = grafico_mayores_desvios(self.datos)

        self.assertIsNotNone(figura)
        self.assertEqual(len(figura.data[0].x), 2)
        self.assertEqual(max(figura.data[0].x), 10.0)

    def test_graficos_no_se_crean_sin_datos(self):
        vacios = self.datos.iloc[0:0]

        self.assertIsNone(grafico_presupuestado_real(vacios))
        self.assertIsNone(grafico_evolucion(vacios))
        self.assertIsNone(grafico_mayores_desvios(vacios))


if __name__ == "__main__":
    unittest.main()