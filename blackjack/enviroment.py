import random

class BlackjackEnv:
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
        #un as puede valer 11 o 1, dependiendo del valor total de la mano.
        ases = mano.count(11)
        while valor > 21 and ases:
            valor -= 10
            ases -= 1
        return valor

    def as_usable(self, mano):
        ases = mano.count(11)
        ases_es_1 = sum(mano) - 10 * ases
        return ases > 0 and ases_es_1 + 10 <= 21

    def inicio_partida(self):
        #vaciar manos
        self.mano_jugador = []
        self.mano_crupier = []
        #repartir dos cartas a cada jugador y al crupier
        for i in range(2):
            self.repartir_carta(self.mano_jugador)
            self.repartir_carta(self.mano_crupier)

        #repartir cartas al jugador hasta que tenga al menos 12 puntos
        while self.calcular_valor_mano(self.mano_jugador) < 12:
            self.repartir_carta(self.mano_jugador)

        #primera carta cuprier es incluida en la observación del estado
        return (self.calcular_valor_mano(self.mano_jugador), 
                self.mano_crupier[0], self.as_usable(self.mano_jugador))

    def obtener_estado(self):
        return (
            self.calcular_valor_mano(self.mano_jugador),
            self.mano_crupier[0],
            self.as_usable(self.mano_jugador)
        )
    
    def pedir_carta_jugador(self):
        self.repartir_carta(self.mano_jugador)
        if self.calcular_valor_mano(self.mano_jugador) > 21: 
            #(estado siguiente, recompensa, estado terminal)
            return None, -1, True

        estado = self.obtener_estado()  
        return estado, 0, False

    def plantarse_jugador(self):
        #jugador decide plantarse, ahora es el turno del crupier
        while self.calcular_valor_mano(self.mano_crupier) < 17:
            self.repartir_carta(self.mano_crupier)

        valor_jugador = self.calcular_valor_mano(self.mano_jugador)
        valor_crupier = self.calcular_valor_mano(self.mano_crupier)

        if valor_crupier > 21 or valor_jugador > valor_crupier:
            recompensa = 1
        elif valor_jugador == valor_crupier:
            recompensa = 0
        else:
            recompensa = -1

        return None, recompensa, True