import unittest

from blackjack.pd import (
    CARD_PROB,
    PEDIR,
    PLANTARSE,
    BlackjackDP,
)


class TestBlackjackDP(unittest.TestCase):
    def test_probabilidades_de_cartas(self):
        self.assertAlmostEqual(sum(CARD_PROB.values()), 1.0)
        self.assertEqual(CARD_PROB[10], 4 / 13)
        for valor in (2, 3, 4, 5, 6, 7, 8, 9, 11):
            self.assertEqual(CARD_PROB[valor], 1 / 13)

    def test_transicion_al_pedir(self):
        self.assertEqual(
            BlackjackDP.transicion((15, 10, False), 6),
            (21, 10, False),
        )
        self.assertIsNone(BlackjackDP.transicion((18, 10, False), 6))
        self.assertEqual(
            BlackjackDP.transicion((12, 10, True), 10),
            (12, 10, False),
        )
        self.assertEqual(
            BlackjackDP.transicion((17, 10, True), 10),
            (17, 10, False),
        )

    def test_distribucion_final_del_crupier(self):
        dp = BlackjackDP()
        for upcard in range(2, 12):
            distribution = dp.crupier_distribution(upcard)
            self.assertAlmostEqual(sum(distribution.values()), 1.0)
            self.assertTrue(all(probability >= 0 for probability in distribution.values()))

        #Con 10 visible, un as oculto da 21; también puede llegar al 21
        #después de pedir con otras cartas ocultas.
        self.assertGreaterEqual(dp.crupier_distribution(10)[21], 1 / 13)

    def test_valores_de_accion(self):
        dp = BlackjackDP()
        values = dp.action_values((20, 10, False))
        self.assertEqual(set(values), {PEDIR, PLANTARSE})
        self.assertLess(values[PEDIR], 0)
        self.assertGreater(values[PLANTARSE], 0)

    def test_resolver_devuelve_politica_completa(self):
        dp = BlackjackDP()
        policy = dp.solve()

        self.assertEqual(len(policy), 200)
        self.assertEqual(set(policy.values()), {PEDIR, PLANTARSE})
        self.assertEqual(policy[(20, 10, False)], PLANTARSE)
        self.assertTrue(all(-1 <= value <= 1 for value in dp.values.values()))

    def test_rechaza_estado_invalido(self):
        dp = BlackjackDP()
        with self.assertRaises(ValueError):
            dp.action_values((11, 10, False))


if __name__ == "__main__":
    unittest.main()