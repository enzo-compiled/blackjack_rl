import random
import subprocess
import sys
import unittest
from unittest.mock import patch

from blackjack.evaluation import (
    comparar_politicas,
    evaluar_politica,
    politica_umbral,
    resumir_visitas,
)
from blackjack.mc import PEDIR, PLANTARSE
from blackjack.pd import BlackjackDP


class TestEvaluacion(unittest.TestCase):
    def test_politica_umbral(self):
        estados = [(16, 10, False), (17, 10, False)]
        politica = politica_umbral(estados)
        self.assertEqual(politica[estados[0]], PEDIR)
        self.assertEqual(politica[estados[1]], PLANTARSE)

    def test_resultados_y_no_modifica_politica_ni_azar(self):
        estado = (17, 10, False)
        politica = {estado: PLANTARSE}
        azar_antes = random.getstate()
        with patch("blackjack.evaluation.BlackjackEnv") as clase_entorno:
            entorno = clase_entorno.return_value
            entorno.inicio_partida.return_value = estado
            entorno.plantarse_jugador.side_effect = [
                (None, 1, True), (None, 0, True), (None, -1, True)
            ]
            resultados = evaluar_politica(politica, 3, 42)

        self.assertEqual(resultados["victorias"], 1)
        self.assertEqual(resultados["empates"], 1)
        self.assertEqual(resultados["derrotas"], 1)
        self.assertEqual(resultados["recompensa_media"], 0)
        self.assertEqual(politica, {estado: PLANTARSE})
        self.assertEqual(random.getstate(), azar_antes)

    def test_rechaza_accion_invalida(self):
        estado = (17, 10, False)
        with patch("blackjack.evaluation.BlackjackEnv") as clase_entorno:
            clase_entorno.return_value.inicio_partida.return_value = estado
            with self.assertRaises(ValueError):
                evaluar_politica({estado: "otra"}, 1, 42)

    def test_pedir_y_luego_plantarse(self):
        estado_inicial = (15, 10, False)
        estado_siguiente = (18, 10, False)
        politica = {estado_inicial: PEDIR, estado_siguiente: PLANTARSE}
        with patch("blackjack.evaluation.BlackjackEnv") as clase_entorno:
            entorno = clase_entorno.return_value
            entorno.inicio_partida.return_value = estado_inicial
            entorno.pedir_carta_jugador.return_value = (estado_siguiente, 0, False)
            entorno.plantarse_jugador.return_value = (None, 1, True)
            resultados = evaluar_politica(politica, 1, 42)

        self.assertEqual(resultados["victorias"], 1)
        self.assertEqual(resultados["recompensa_media"], 1)
        entorno.pedir_carta_jugador.assert_called_once()
        entorno.plantarse_jugador.assert_called_once()

    def test_evaluacion_reproducible_y_cantidad_invalida(self):
        pd = BlackjackDP()
        politica = politica_umbral(pd.values)
        self.assertEqual(
            evaluar_politica(politica, 100, 42),
            evaluar_politica(politica, 100, 42),
        )
        with self.assertRaises(ValueError):
            evaluar_politica(politica, 0, 42)

    def test_comparar_politicas_y_visitas(self):
        pd = BlackjackDP()
        politica = pd.solve()
        comparacion = comparar_politicas(politica, politica.copy(), pd)
        self.assertEqual(comparacion["coincidencias"], 200)
        self.assertEqual(comparacion["porcentaje_coincidencia"], 100)
        self.assertAlmostEqual(comparacion["perdida_media_valor"], 0)
        visitas = {(17, 10, False): {PEDIR: 0, PLANTARSE: 3}}
        self.assertEqual(resumir_visitas(visitas), {"pares": 2, "sin_visitas": 1})

    def test_main_ejecuta_comparacion(self):
        resultado = subprocess.run(
            [
                sys.executable, "main.py", "--episodios", "20",
                "--partidas", "10", "--semilla", "42", "--tablas",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("Programación dinámica", resultado.stdout)
        self.assertIn("Monte Carlo", resultado.stdout)
        self.assertIn("Referencia: plantarse desde 17", resultado.stdout)
        self.assertIn("Coincidencia MC con PD", resultado.stdout)
        self.assertIn("P = pedir; S = plantarse", resultado.stdout)

    def test_main_rechaza_cantidad_invalida(self):
        resultado = subprocess.run(
            [sys.executable, "main.py", "--partidas", "0"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("debe ser mayor que cero", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
