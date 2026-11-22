CARD_PROB = {
    2: 1 / 13,
    3: 1 / 13,
    4: 1 / 13,
    5: 1 / 13,
    6: 1 / 13,
    7: 1 / 13,
    8: 1 / 13,
    9: 1 / 13,
    10: 4 / 13,
    11: 1 / 13,
}

PEDIR = "pedir"
PLANTARSE = "plantarse"

#función aux del módulo
def _add_card(total, as_usable, carta):
    if carta == 11:
        #Primero contamos el as como 1.
        total += 1

        #Si cabe, lo contamos como 11.
        if as_usable is False and total + 10 <= 21:
            total += 10
            as_usable = True
    else:
        total += carta

    #Si nos pasamos, cambiamos un as usable de 11 a 1.
    if total > 21 and as_usable:
        total -= 10
        as_usable = False

    return total, as_usable


class BlackjackDP:
    def __init__(self):
        self.values = {}
        self.policy = {}
        self.distribuciones_crupier = {}

        #Hay 10 sumas del jugador, 10 cartas visibles del crupier
        #y dos posibilidades para el as usable.
        for suma_jugador in range(12, 22):
            for carta_crupier in range(2, 12):
                for as_usable in (False, True):
                    estado = (suma_jugador, carta_crupier, as_usable)
                    self.values[estado] = 0.0

    @staticmethod
    def transicion(state, carta):
        suma_jugador, carta_crupier, as_usable = state

        if suma_jugador < 12 or suma_jugador > 21:
            raise ValueError("La suma del jugador debe estar entre 12 y 21")
        if carta_crupier < 2 or carta_crupier > 11:
            raise ValueError("La carta del crupier debe estar entre 2 y 11")
        if carta not in CARD_PROB:
            raise ValueError("La carta debe tener un valor entre 2 y 11")

        nueva_suma, nuevo_as_usable = _add_card(
            suma_jugador, as_usable, carta
        )

        if nueva_suma > 21:
            return None

        return nueva_suma, carta_crupier, nuevo_as_usable

    def crupier_distribution(self, upcard):
        """Devuelve la probabilidad de cada resultado final del crupier.

        La suma 22 representa que el crupier se pasó de 21.
        """
        if upcard < 2 or upcard > 11:
            raise ValueError("La carta visible debe estar entre 2 y 11")

        if upcard in self.distribuciones_crupier:
            return self.distribuciones_crupier[upcard]

        estados_crupier = {}
        resultados = {}

        # Repartimos la carta oculta y preparamos el estado inicial.
        for carta_oculta in CARD_PROB:
            probabilidad = CARD_PROB[carta_oculta]

            if upcard == 11:
                suma = 11
                as_usable = True
            else:
                suma = upcard
                as_usable = False

            suma, as_usable = _add_card(suma, as_usable, carta_oculta)
            estado = (suma, as_usable)

            if estado in estados_crupier:
                estados_crupier[estado] += probabilidad
            else:
                estados_crupier[estado] = probabilidad

        # Seguimos repartiendo mientras el crupier tenga menos de 17.
        while len(estados_crupier) > 0:
            estados_siguientes = {}

            for estado in estados_crupier:
                suma, as_usable = estado
                probabilidad_estado = estados_crupier[estado]

                if suma > 21:
                    if 22 in resultados:
                        resultados[22] += probabilidad_estado
                    else:
                        resultados[22] = probabilidad_estado

                elif suma >= 17:
                    if suma in resultados:
                        resultados[suma] += probabilidad_estado
                    else:
                        resultados[suma] = probabilidad_estado

                else:
                    for carta in CARD_PROB:
                        probabilidad_carta = CARD_PROB[carta]
                        nueva_suma, nuevo_as_usable = _add_card(
                            suma, as_usable, carta
                        )
                        nuevo_estado = (nueva_suma, nuevo_as_usable)
                        nueva_probabilidad = (
                            probabilidad_estado * probabilidad_carta
                        )

                        if nuevo_estado in estados_siguientes:
                            estados_siguientes[nuevo_estado] += nueva_probabilidad
                        else:
                            estados_siguientes[nuevo_estado] = nueva_probabilidad

            estados_crupier = estados_siguientes

        self.distribuciones_crupier[upcard] = resultados
        return resultados

    def action_values(self, state):
        """Calcula el valor esperado de pedir y de plantarse."""
        suma_jugador, carta_crupier, as_usable = state

        if state not in self.values:
            raise ValueError("Estado inválido: " + str(state))

        valor_pedir = 0.0

        # Valor esperado de pedir: perder si se pasa, o continuar en otro estado.
        for carta in CARD_PROB:
            probabilidad = CARD_PROB[carta]
            estado_siguiente = self.transicion(state, carta)

            if estado_siguiente is None:
                valor_pedir += probabilidad * -1
            else:
                valor_pedir += probabilidad * self.values[estado_siguiente]

        valor_plantarse = 0.0
        resultados_crupier = self.crupier_distribution(carta_crupier)

        # Valor esperado de plantarse, comparando con cada resultado del crupier.
        for suma_crupier in resultados_crupier:
            probabilidad = resultados_crupier[suma_crupier]

            if suma_crupier == 22 or suma_jugador > suma_crupier:
                recompensa = 1
            elif suma_jugador == suma_crupier:
                recompensa = 0
            else:
                recompensa = -1

            valor_plantarse += probabilidad * recompensa

        return {
            PEDIR: valor_pedir,
            PLANTARSE: valor_plantarse,
        }

    def solve(self, tolerance=1e-12, max_iterations=1000):
        """Calcula los valores y la mejor acción para cada estado."""
        if tolerance <= 0:
            raise ValueError("La tolerancia debe ser mayor que cero")
        if max_iterations < 1:
            raise ValueError("Debe permitirse al menos una iteración")

        convergio = False

        for iteracion in range(max_iterations):
            nuevos_valores = {}
            mayor_cambio = 0.0

            for estado in self.values:
                valores_acciones = self.action_values(estado)
                nuevo_valor = max(
                    valores_acciones[PEDIR],
                    valores_acciones[PLANTARSE],
                )
                nuevos_valores[estado] = nuevo_valor

                cambio = abs(nuevo_valor - self.values[estado])
                if cambio > mayor_cambio:
                    mayor_cambio = cambio

            self.values = nuevos_valores

            if mayor_cambio < tolerance:
                convergio = True
                break

        if convergio is False:
            raise RuntimeError(
                "La programación dinámica no convergió dentro del límite"
            )

        self.policy = {}

        for estado in self.values:
            valores_acciones = self.action_values(estado)

            # Si ambas acciones valen lo mismo, elige plantarse.
            if valores_acciones[PLANTARSE] >= valores_acciones[PEDIR]:
                self.policy[estado] = PLANTARSE
            else:
                self.policy[estado] = PEDIR

        return self.policy
