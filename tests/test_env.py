from blackjack.enviroment import Blackjack
import unittest

class TestBlackjack(unittest.TestCase):
    def test_calcular_valor_mano(self):
        juego = Blackjack()
        self.assertEqual(juego.calcular_valor_mano([2, 3, 4]), 9)
        self.assertEqual(juego.calcular_valor_mano([10, 11]), 21)
        self.assertEqual(juego.calcular_valor_mano([11, 11, 11]), 13)
        self.assertEqual(juego.calcular_valor_mano([10, 5, 11]), 16)

if __name__ == "__main__":
    unittest.main()