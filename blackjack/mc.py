import random

PEDIR = "pedir"
PLANTARSE = "plantarse"


class BlackjackMC:
    def __init__(self, entorno):
        self.entorno = entorno
        self.valores = {}
        self.visitas = {}
        self.politica = {}

        # Inicializamos los valores de las dos acciones en cada estado.
        for suma_jugador in range(12, 22):
            for carta_crupier in range(2, 12):
                for as_usable in (False, True):
                    estado = (suma_jugador, carta_crupier, as_usable)
                    self.valores[estado] = {
                        PEDIR: 0.0,
                        PLANTARSE: 0.0,
                    }
                    self.visitas[estado] = {
                        PEDIR: 0,
                        PLANTARSE: 0,
                    }

    def elegir_accion(self, estado, epsilon):
        """Elige una acción explorando con epsilon o usando los valores."""
        if epsilon < 0 or epsilon > 1:
            raise ValueError("epsilon debe estar entre 0 y 1")
        if estado not in self.valores:
            raise ValueError("Estado inválido: " + str(estado))

        if random.random() < epsilon:
            if random.random() < 0.5:
                return PEDIR
            return PLANTARSE

        valor_pedir = self.valores[estado][PEDIR]
        valor_plantarse = self.valores[estado][PLANTARSE]

        # En caso de empate, seguimos la misma convención que PD.
        if valor_plantarse >= valor_pedir:
            return PLANTARSE
        return PEDIR

    def actualizar_episodio(self, trayectoria, recompensa):
        """Actualiza el promedio de retorno por primera visita del episodio."""
        estados_acciones_visitados = []

        for estado, accion in trayectoria:
            par = (estado, accion)

            if par in estados_acciones_visitados:
                continue
            estados_acciones_visitados.append(par)

            visitas_anteriores = self.visitas[estado][accion]
            nuevas_visitas = visitas_anteriores + 1
            valor_anterior = self.valores[estado][accion]

            nuevo_valor = valor_anterior + (
                recompensa - valor_anterior
            ) / nuevas_visitas

            self.visitas[estado][accion] = nuevas_visitas
            self.valores[estado][accion] = nuevo_valor

    def jugar_episodio(self, epsilon):
        """Juega una partida con la política epsilon-greedy y actualiza Q."""
        estado = self.entorno.inicio_partida()
        trayectoria = []
        terminado = False
        recompensa_final = 0

        while terminado is False:
            accion = self.elegir_accion(estado, epsilon)
            trayectoria.append((estado, accion))

            if accion == PEDIR:
                estado_siguiente, recompensa, terminado = (
                    self.entorno.pedir_carta_jugador()
                )
            else:
                estado_siguiente, recompensa, terminado = (
                    self.entorno.plantarse_jugador()
                )

            if terminado:
                recompensa_final = recompensa
            else:
                estado = estado_siguiente

        self.actualizar_episodio(trayectoria, recompensa_final)
        return recompensa_final

    def entrenar(
        self,
        episodios=100000,
        epsilon_inicial=1.0,
        epsilon_minimo=0.05,
        reduccion_epsilon=0.99995,
    ):
        """Entrena el agente y devuelve la recompensa de cada episodio."""
        if episodios < 1:
            raise ValueError("Debe entrenarse al menos un episodio")
        if epsilon_inicial < 0 or epsilon_inicial > 1:
            raise ValueError("epsilon_inicial debe estar entre 0 y 1")
        if epsilon_minimo < 0 or epsilon_minimo > epsilon_inicial:
            raise ValueError(
                "epsilon_minimo debe estar entre 0 y epsilon_inicial"
            )
        if reduccion_epsilon <= 0 or reduccion_epsilon > 1:
            raise ValueError(
                "reduccion_epsilon debe ser mayor que 0 y menor o igual a 1"
            )

        recompensas = []
        epsilon = epsilon_inicial

        for _ in range(episodios):
            recompensa = self.jugar_episodio(epsilon)
            recompensas.append(recompensa)

            epsilon *= reduccion_epsilon
            if epsilon < epsilon_minimo:
                epsilon = epsilon_minimo

        self.crear_politica()
        return recompensas

    def crear_politica(self):
        """Guarda la acción de mayor valor para cada estado."""
        self.politica = {}

        for estado in self.valores:
            valor_pedir = self.valores[estado][PEDIR]
            valor_plantarse = self.valores[estado][PLANTARSE]

            if valor_plantarse >= valor_pedir:
                self.politica[estado] = PLANTARSE
            else:
                self.politica[estado] = PEDIR

        return self.politica