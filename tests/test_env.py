from blackjack.enviroment import Blackjack
import unittest

class TestBlackjack(unittest.TestCase):
    def test_calcular_valor_mano(self):
        juego = Blackjack()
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
        juego = Blackjack()
        mano = []
        carta = juego.repartir_carta(mano)
        self.assertIn(carta, juego.mazo)
        self.assertIn(carta, mano)
        self.assertEqual(mano, [carta])

    def test_repartir_carta_multiple(self):
        juego = Blackjack()
        mano = []
        for _ in range(5):
            carta = juego.repartir_carta(mano)
            self.assertIn(carta, juego.mazo)
        self.assertEqual(len(mano), 5)

    def test_as_usable(self):
        juego = Blackjack()
        self.assertTrue(juego.as_usable([11, 6]))
        self.assertTrue(juego.as_usable([11, 11, 11]))
        self.assertFalse(juego.as_usable([10, 5, 11]))
        self.assertFalse(juego.as_usable([11, 6, 10]))


if __name__ == "__main__":
    unittest.main()