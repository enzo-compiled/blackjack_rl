import unittest
from unittest.mock import patch

from blackjack.enviroment import BlackjackEnv
from blackjack.mc import BlackjackMC, PEDIR, PLANTARSE


class TestBlackjackMC(unittest.TestCase):
    def test_elegir_accion_greedy(self):
        agente = BlackjackMC(BlackjackEnv())
        estado = (16, 10, False)
        agente.valores[estado][PEDIR] = 0.2
        agente.valores[estado][PLANTARSE] = -0.3

        with patch("blackjack.mc.random.random", return_value=0.9):
            accion = agente.elegir_accion(estado, epsilon=0.1)

        self.assertEqual(accion, PEDIR)

    def test_elegir_accion_explora(self):
        agente = BlackjackMC(BlackjackEnv())
        estado = (16, 10, False)

        with patch("blackjack.mc.random.random", side_effect=[0.0, 0.0]):
            accion = agente.elegir_accion(estado, epsilon=1.0)

        self.assertEqual(accion, PEDIR)

    def test_elegir_accion_desempata_plantandose(self):
        agente = BlackjackMC(BlackjackEnv())
        estado = (16, 10, False)

        with patch("blackjack.mc.random.random", return_value=0.9):
            accion = agente.elegir_accion(estado, epsilon=0.1)

        self.assertEqual(accion, PLANTARSE)

    def test_actualizar_primera_visita(self):
        agente = BlackjackMC(BlackjackEnv())
        estado = (15, 10, False)
        trayectoria = [
            (estado, PEDIR),
            (estado, PEDIR),
            (estado, PLANTARSE),
        ]

        agente.actualizar_episodio(trayectoria, recompensa=1)

        self.assertEqual(agente.visitas[estado][PEDIR], 1)
        self.assertEqual(agente.valores[estado][PEDIR], 1)
        self.assertEqual(agente.visitas[estado][PLANTARSE], 1)
        self.assertEqual(agente.valores[estado][PLANTARSE], 1)

    def test_actualizar_promedio_de_recompensas(self):
        agente = BlackjackMC(BlackjackEnv())
        estado = (15, 10, False)
        trayectoria = [(estado, PEDIR)]

        agente.actualizar_episodio(trayectoria, recompensa=1)
        agente.actualizar_episodio(trayectoria, recompensa=-1)

        self.assertEqual(agente.visitas[estado][PEDIR], 2)
        self.assertEqual(agente.valores[estado][PEDIR], 0)

    def test_jugar_episodio_actualiza_q(self):
        entorno = BlackjackEnv()
        estado = (15, 10, False)
        entorno.inicio_partida = lambda: estado
        entorno.pedir_carta_jugador = lambda: (None, -1, True)
        agente = BlackjackMC(entorno)

        with patch.object(agente, "elegir_accion", return_value=PEDIR):
            recompensa = agente.jugar_episodio(epsilon=0)

        self.assertEqual(recompensa, -1)
        self.assertEqual(agente.valores[estado][PEDIR], -1)
        self.assertEqual(agente.visitas[estado][PEDIR], 1)

    def test_entrenar_devuelve_recompensas_y_politica(self):
        agente = BlackjackMC(BlackjackEnv())

        recompensas = agente.entrenar(
            episodios=20,
            epsilon_inicial=0.5,
            epsilon_minimo=0.1,
            reduccion_epsilon=0.9,
        )

        self.assertEqual(len(recompensas), 20)
        self.assertTrue(all(r in (-1, 0, 1) for r in recompensas))
        self.assertEqual(len(agente.politica), 200)


if __name__ == "__main__":
    unittest.main()