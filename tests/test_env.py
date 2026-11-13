from blackjack.enviroment import BlackjackEnv
import unittest
from unittest.mock import patch

class TestBlackjack(unittest.TestCase):
    def test_calcular_valor_mano(self):
        juego = BlackjackEnv()
        self.assertEqual(juego.calcular_valor_mano([2, 3, 4]), 9)
        self.assertEqual(juego.calcular_valor_mano([10, 11]), 21)
        self.assertEqual(juego.calcular_valor_mano([11, 6]), 17)
        #as se ajustan a 1 si el valor total supera 21, para evitar pasarse de 21
        self.assertEqual(juego.calcular_valor_mano([11, 11, 11]), 13)
        self.assertEqual(juego.calcular_valor_mano([10, 5, 11]), 16)
        self.assertEqual(juego.calcular_valor_mano([11, 6, 10]), 17)
        self.assertEqual(juego.calcular_valor_mano([11, 11, 9]), 21)

        #nos pasamos de 21, el valor total refleja que la mano está perdida
        self.assertEqual(juego.calcular_valor_mano([10, 10, 5]), 25)

    def test_repartir_carta(self):
        juego = BlackjackEnv()
        mano = []
        carta = juego.repartir_carta(mano)
        self.assertIn(carta, juego.mazo)
        self.assertIn(carta, mano)
        self.assertEqual(mano, [carta])

    def test_repartir_carta_multiple(self):
        juego = BlackjackEnv()
        mano = []
        for _ in range(5):
            carta = juego.repartir_carta(mano)
            self.assertIn(carta, juego.mazo)
        self.assertEqual(len(mano), 5)

    def test_as_usable(self):
        juego = BlackjackEnv()
        self.assertTrue(juego.as_usable([11, 6]))
        self.assertTrue(juego.as_usable([11, 11, 11]))
        self.assertFalse(juego.as_usable([10, 5, 11]))
        self.assertFalse(juego.as_usable([11, 6, 10]))
        self.assertTrue(juego.as_usable([11, 11, 9])) 
        self.assertFalse(juego.as_usable([11, 11, 10]))
        self.assertFalse(juego.as_usable([10, 7]))

    def test_inicio_partida(self):
        juego = BlackjackEnv()

        with patch("blackjack.enviroment.random.choice", side_effect=[2, 3, 4, 5, 6, 7]):
            estado = juego.inicio_partida()
        
        self.assertEqual(estado, (12, 3, False))
        self.assertEqual(juego.mano_jugador, [2, 4, 6])
        self.assertEqual(juego.mano_crupier, [3, 5])

    def test_pedir_carta_jugador(self):
        juego = BlackjackEnv()
        juego.mano_jugador = [10, 5]
        juego.mano_crupier = [10, 6]

        with patch("blackjack.enviroment.random.choice", return_value=6): #jugador recibe 6
            estado, recompensa, terminal = juego.pedir_carta_jugador()

        self.assertEqual(estado, (21, 10, False))
        self.assertEqual(recompensa, 0)
        self.assertFalse(terminal)

    def test_pedir_carta_jugador_se_pasa(self):
        juego = BlackjackEnv()
        juego.mano_jugador = [10, 8]
        juego.mano_crupier = [10, 6]

        with patch("blackjack.enviroment.random.choice", return_value=6):
            estado, recompensa, terminal = juego.pedir_carta_jugador()

        self.assertIsNone(estado)
        self.assertEqual(recompensa, -1)
        self.assertTrue(terminal)

    def test_plantarse_jugador_gana(self):
        juego = BlackjackEnv()
        juego.mano_jugador = [10, 7]
        juego.mano_crupier = [10, 6]

        with patch("blackjack.enviroment.random.choice", return_value=10):
            estado, recompensa, terminal = juego.plantarse_jugador()

        self.assertIsNone(estado)
        self.assertEqual(recompensa, 1) #cuprier = 26, perdió
        self.assertTrue(terminal)

    def test_plantarse_jugador_empata(self):
        juego = BlackjackEnv()
        juego.mano_jugador = [10, 7]
        juego.mano_crupier = [10, 7]

        estado, recompensa, terminal = juego.plantarse_jugador()

        self.assertIsNone(estado)
        self.assertEqual(recompensa, 0)
        self.assertTrue(terminal)

    def test_plantarse_jugador_pierde(self):
        juego = BlackjackEnv()
        juego.mano_jugador = [10, 7]
        juego.mano_crupier = [10, 8]

        estado, recompensa, terminal = juego.plantarse_jugador()

        self.assertIsNone(estado)
        self.assertEqual(recompensa, -1)
        self.assertTrue(terminal)

    def test_cuprier_se_planta(self):
        juego = BlackjackEnv()
        juego.mano_jugador = [10, 7]
        juego.mano_crupier = [11, 6] #17 con as usable

        with patch("blackjack.enviroment.random.choice") as carta:
            estado, recompensa, terminal = juego.plantarse_jugador()

        carta.assert_not_called()
        self.assertEqual(juego.mano_crupier, [11, 6])
        self.assertIsNone(estado)
        self.assertEqual(recompensa, 0) # jugador = cuprier
        self.assertTrue(terminal)

if __name__ == "__main__":
    unittest.main()