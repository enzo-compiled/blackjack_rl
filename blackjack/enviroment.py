import random

class Blackjack:
    def __init__(self):
        self.mazo = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11]
        self.mano_jugador = []
        self.mano_crupier = []

    def repartir_carta(self, mano):
        carta = random.choice(self.mazo)
        mano.append(carta)
        return carta

    def calcular_valor_mano(self, mano):
        valor = sum(mano)
        ases = mano.count(11)
        while valor > 21 and ases:
            valor -= 10
            ases -= 1
        return valor
