import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from blackjack.graficos import (
    graficar_politicas,
    graficar_politicas_comparadas,
    graficar_resumen,
    graficar_resumen_mc,
    graficar_resumen_pd,
    guardar_figura,
)
from comparar_episodios import evaluar_pd
from blackjack.mc import PLANTARSE
from blackjack.pd import BlackjackDP


class TestGraficos(unittest.TestCase):
    def setUp(self):
        self.politica = BlackjackDP().solve()
        self.resultados = {
            "PD": {
                "victorias": 4,
                "empates": 1,
                "derrotas": 5,
                "partidas": 10,
                "recompensa_media": -0.1,
            },
            "MC": {
                "victorias": 2,
                "empates": 2,
                "derrotas": 6,
                "partidas": 10,
                "recompensa_media": -0.4,
            },
        }

    def tearDown(self):
        plt.close("all")

    def test_politicas_incluyen_cada_estado_y_accion(self):
        politica_mc = self.politica.copy()
        politica_mc[(12, 2, False)] = PLANTARSE
        figura = graficar_politicas(self.politica, politica_mc, 2)

        self.assertEqual(len(figura.axes), 4)
        for eje in figura.axes:
            self.assertEqual(len(eje.texts), 100)
        self.assertEqual(figura.axes[1].texts[0].get_text(), "S")
        for eje in figura.axes:
            for texto in eje.texts:
                self.assertIn(texto.get_text(), ("P", "S"))

    def test_resumen_usa_resultados_de_todas_las_repeticiones(self):
        segunda = {
            "PD": dict(self.resultados["PD"], recompensa_media=0.2),
            "MC": dict(self.resultados["MC"], recompensa_media=-0.2),
        }
        repeticiones = [
            {"numero": 1, "resultados": self.resultados, "tiempo_mc": 1.0,
             "comparacion": {"porcentaje_coincidencia": 60}},
            {"numero": 2, "resultados": segunda, "tiempo_mc": 2.0,
             "comparacion": {"porcentaje_coincidencia": 70}},
        ]
        figura = graficar_resumen(repeticiones, tiempo_pd=0.25)
        lineas = figura.axes[0].lines
        self.assertEqual(list(lineas[0].get_ydata()), [-0.1, 0.2])
        self.assertEqual(list(lineas[1].get_ydata()), [-0.4, -0.2])
        self.assertEqual(list(figura.axes[2].lines[0].get_ydata()), [1, 2])
        self.assertEqual(list(figura.axes[3].lines[0].get_ydata()), [60, 70])

    def test_guardar_cierra_figura_y_escribe_png(self):
        figura = graficar_politicas(self.politica, self.politica, 1)
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "politicas.png"
            guardar_figura(figura, ruta)
            self.assertEqual(ruta.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(plt.get_fignums(), [])

    def test_politicas_comparadas_muestran_tres_politicas_y_dos_tipos_de_as(self):
        politica_mc = self.politica.copy()
        politica_mc[(12, 2, False)] = PLANTARSE
        figura = graficar_politicas_comparadas(
            self.politica, {100000: politica_mc, 1000000: self.politica}, 50
        )
        self.assertEqual(len(figura.axes), 6)
        self.assertTrue(all(len(eje.texts) == 100 for eje in figura.axes))
        self.assertEqual(figura.axes[1].texts[0].get_text(), "S")
        self.assertIn("50", figura._suptitle.get_text())

    def test_resumenes_muestran_resultados_por_metodo(self):
        resultados = [
            {"episodios": episodios, "evaluacion": self.resultados["MC"],
             "comparacion": {"porcentaje_coincidencia": 60},
             "tiempo_segundos": 1.0}
            for episodios in (100000, 1000000)
        ]
        figura_mc = graficar_resumen_mc(resultados)
        figura_pd = graficar_resumen_pd([self.resultados["PD"]], 0.25)
        self.assertEqual(len(figura_mc.axes), 3)
        self.assertEqual(len(figura_pd.axes), 2)
        self.assertIn("una política", figura_pd._suptitle.get_text())

    def test_evaluacion_pd_rechaza_semillas_desiguales(self):
        resultados = [
            {"episodios": 10, "repeticion": 1, "semilla_evaluacion": 5,
             "evaluacion": {"partidas": 10}},
            {"episodios": 20, "repeticion": 1, "semilla_evaluacion": 6,
             "evaluacion": {"partidas": 10}},
        ]
        with self.assertRaises(ValueError):
            evaluar_pd(resultados, self.politica)

    def test_cli_comparacion_reutiliza_resultados_y_solo_genera_ultimo_mapa(self):
        with tempfile.TemporaryDirectory() as directorio:
            primera = Path(directorio) / "primera"
            segunda = Path(directorio) / "segunda"
            comando = [
                sys.executable, "comparar_episodios.py",
                "--episodios", "20", "30", "--partidas", "10",
                "--repeticiones", "2", "--salida", str(primera),
            ]
            subprocess.run(comando, capture_output=True, text=True, check=True)
            subprocess.run(
                [sys.executable, "comparar_episodios.py", "--datos",
                 str(primera / "resultados.json"), "--salida", str(segunda)],
                capture_output=True, text=True, check=True,
            )
            for salida in (primera, segunda):
                self.assertEqual(
                    {ruta.name for ruta in salida.iterdir()},
                    {"politicas_comparadas.png", "resumen_mc.png",
                     "resumen_pd.png", "resultados.json"},
                )
                for ruta in salida.glob("*.png"):
                    self.assertEqual(ruta.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            datos = json.loads((primera / "resultados.json").read_text())
            recuperados = json.loads((segunda / "resultados.json").read_text())
            self.assertEqual(len(datos["resultados"]), 4)
            self.assertEqual(len(datos["evaluaciones_pd"]), 2)
            self.assertEqual(datos, recuperados)

    def test_cli_con_graficos(self):
        entorno = os.environ.copy()
        entorno["MPLBACKEND"] = "Agg"
        with tempfile.TemporaryDirectory() as directorio:
            comando = [
                sys.executable, "main.py", "--episodios", "20",
                "--partidas", "10", "--repeticiones", "2", "--graficos",
                "--directorio-graficos", directorio,
            ]
            for _ in range(2):
                resultado = subprocess.run(
                    comando, env=entorno, capture_output=True,
                    text=True, check=True,
                )
                self.assertIn("Repetición 1", resultado.stdout)
                self.assertIn("Repetición 2", resultado.stdout)
                self.assertIn("Gráficos guardados en:", resultado.stdout)
            ejecuciones = list(Path(directorio).iterdir())
            self.assertEqual(len(ejecuciones), 2)
            for ejecucion in ejecuciones:
                self.assertEqual(
                    {ruta.name for ruta in ejecucion.iterdir()},
                    {"politicas_001.png", "politicas_002.png", "resumen.png"},
                )
                for ruta in ejecucion.iterdir():
                    self.assertEqual(ruta.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
