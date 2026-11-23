import random

from blackjack.enviroment import BlackjackEnv
from blackjack.mc import PEDIR, PLANTARSE


def politica_umbral(estados):
    """Crea una política que pide por debajo de 17."""
    politica = {}
    for estado in estados:
        if estado[0] < 17:
            politica[estado] = PEDIR
        else:
            politica[estado] = PLANTARSE
    return politica


def evaluar_politica(politica, partidas, semilla):
    """Evalúa una política sin modificarla ni entrenar al agente."""
    if partidas < 1:
        raise ValueError("El número de partidas debe ser mayor que cero")

    resultados = {"victorias": 0, "empates": 0, "derrotas": 0}
    estado_aleatorio = random.getstate()

    try:
        random.seed(semilla)
        entorno = BlackjackEnv()

        for _ in range(partidas):
            estado = entorno.inicio_partida()
            terminado = False

            while not terminado:
                accion = politica[estado]

                if accion == PEDIR:
                    estado, recompensa, terminado = entorno.pedir_carta_jugador()
                elif accion == PLANTARSE:
                    estado, recompensa, terminado = entorno.plantarse_jugador()
                else:
                    raise ValueError("Acción inválida: " + str(accion))

            if recompensa == 1:
                resultados["victorias"] += 1
            elif recompensa == 0:
                resultados["empates"] += 1
            elif recompensa == -1:
                resultados["derrotas"] += 1
            else:
                raise ValueError("Recompensa inválida: " + str(recompensa))
    finally:
        random.setstate(estado_aleatorio)

    resultados["partidas"] = partidas
    resultados["recompensa_media"] = (
        resultados["victorias"] - resultados["derrotas"]
    ) / partidas
    return resultados


def comparar_politicas(politica_pd, politica_mc, pd):
    """Compara acciones y pérdida media de valor por estado según PD."""
    if not politica_pd or politica_pd.keys() != politica_mc.keys():
        raise ValueError("Las políticas deben contener los mismos estados")

    coincidencias = 0
    perdida_total = 0.0
    for estado in politica_pd:
        accion_pd = politica_pd[estado]
        accion_mc = politica_mc[estado]
        if accion_pd == accion_mc:
            coincidencias += 1

        valores = pd.action_values(estado)
        perdida_total += max(valores.values()) - valores[accion_mc]

    cantidad = len(politica_pd)
    return {
        "estados": cantidad,
        "coincidencias": coincidencias,
        "porcentaje_coincidencia": 100 * coincidencias / cantidad,
        "perdida_media_valor": perdida_total / cantidad,
    }


def resumir_visitas(visitas):
    """Cuenta los pares estado-acción observados por Monte Carlo."""
    total = 0
    sin_visitas = 0
    for estado in visitas:
        for accion in visitas[estado]:
            total += 1
            if visitas[estado][accion] == 0:
                sin_visitas += 1

    return {"pares": total, "sin_visitas": sin_visitas}