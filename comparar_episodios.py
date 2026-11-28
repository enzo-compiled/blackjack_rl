import argparse
import json
import random
import time
from pathlib import Path
from statistics import mean

from blackjack.enviroment import BlackjackEnv
from blackjack.evaluation import comparar_politicas, evaluar_politica, resumir_visitas
from blackjack.mc import BlackjackMC
from blackjack.pd import BlackjackDP
from main import entero_positivo


def entrenar(episodios, semilla):
    random.seed(semilla)
    inicio = time.perf_counter()
    agente = BlackjackMC(BlackjackEnv())
    agente.entrenar(episodios=episodios)
    return agente, time.perf_counter() - inicio


def ejecutar_experimento(episodios, repeticiones, partidas, semilla, pd):
    resultados = []
    politicas = {}
    for cantidad in episodios:
        for numero in range(1, repeticiones + 1):
            semilla_entrenamiento = semilla + numero - 1
            semilla_evaluacion = semilla + repeticiones + numero - 1
            agente, tiempo_mc = entrenar(cantidad, semilla_entrenamiento)
            resultados.append({
                "episodios": cantidad,
                "repeticion": numero,
                "semilla_entrenamiento": semilla_entrenamiento,
                "semilla_evaluacion": semilla_evaluacion,
                "tiempo_segundos": tiempo_mc,
                "evaluacion": evaluar_politica(
                    agente.politica, partidas, semilla_evaluacion
                ),
                "comparacion": comparar_politicas(pd.policy, agente.politica, pd),
                "visitas": resumir_visitas(agente.visitas),
            })
            if numero == repeticiones:
                politicas[cantidad] = agente.politica
            print(f"MC: {cantidad} episodios, repetición {numero}/{repeticiones}", flush=True)
    return resultados, politicas


def recuperar_politicas(resultados, pd):
    politicas = {}
    cantidades = sorted({resultado["episodios"] for resultado in resultados})
    for cantidad in cantidades:
        grupo = [resultado for resultado in resultados
                 if resultado["episodios"] == cantidad]
        ultima = max(grupo, key=lambda resultado: resultado["repeticion"])
        agente, _ = entrenar(cantidad, ultima["semilla_entrenamiento"])
        comparacion = comparar_politicas(pd.policy, agente.politica, pd)
        evaluacion = evaluar_politica(
            agente.politica, ultima["evaluacion"]["partidas"],
            ultima["semilla_evaluacion"],
        )
        if comparacion != ultima["comparacion"] or evaluacion != ultima["evaluacion"]:
            raise ValueError(
                f"No se pudo reproducir la última política de {cantidad} episodios"
            )
        politicas[cantidad] = agente.politica
    return politicas


def evaluar_pd(resultados, politica):
    configuraciones = {}
    for resultado in resultados:
        cantidad = resultado["episodios"]
        configuraciones.setdefault(cantidad, []).append((
            resultado["repeticion"],
            resultado["semilla_evaluacion"],
            resultado["evaluacion"]["partidas"],
        ))
    grupos = [sorted(grupo) for grupo in configuraciones.values()]
    if not grupos or any(grupo != grupos[0] for grupo in grupos[1:]):
        raise ValueError("Las configuraciones deben compartir evaluaciones y repeticiones")
    if len({numero for numero, _, _ in grupos[0]}) != len(grupos[0]):
        raise ValueError("Hay números de repetición duplicados")
    evaluaciones = []
    for numero, semilla, partidas in grupos[0]:
        evaluacion = evaluar_politica(politica, partidas, semilla)
        evaluacion["repeticion"] = numero
        evaluacion["semilla"] = semilla
        evaluaciones.append(evaluacion)
    return evaluaciones


def main():
    parser = argparse.ArgumentParser(
        description="Compara cantidades de episodios de Monte Carlo con PD."
    )
    parser.add_argument("--episodios", nargs="+", type=entero_positivo,
                        default=[100000, 1000000])
    parser.add_argument("--repeticiones", type=entero_positivo, default=50)
    parser.add_argument("--partidas", type=entero_positivo, default=10000)
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--datos", type=Path,
                        help="reutilizar resultados JSON de una ejecución anterior")
    parser.add_argument("--salida", type=Path, default=Path("graficos/comparacion_episodios"))
    args = parser.parse_args()
    if len(set(args.episodios)) != len(args.episodios):
        parser.error("las cantidades de episodios no deben repetirse")

    inicio = time.perf_counter()
    pd = BlackjackDP()
    pd.solve()
    tiempo_pd = time.perf_counter() - inicio
    if args.datos:
        with args.datos.open(encoding="utf-8") as archivo:
            datos = json.load(archivo)
        resultados = datos["resultados"]
        tiempo_pd = datos["tiempo_pd"]
        politicas = recuperar_politicas(resultados, pd)
    else:
        resultados, politicas = ejecutar_experimento(
            args.episodios, args.repeticiones, args.partidas, args.semilla, pd
        )

    evaluaciones_pd = evaluar_pd(resultados, pd.policy)
    from blackjack.graficos import (
        graficar_politicas_comparadas,
        graficar_resumen_mc,
        graficar_resumen_pd,
        guardar_figura,
    )

    args.salida.mkdir(parents=True, exist_ok=True)
    ultima_repeticion = max(resultado["repeticion"] for resultado in resultados)
    guardar_figura(
        graficar_politicas_comparadas(pd.policy, politicas, ultima_repeticion),
        args.salida / "politicas_comparadas.png",
    )
    guardar_figura(graficar_resumen_mc(resultados), args.salida / "resumen_mc.png")
    guardar_figura(
        graficar_resumen_pd(evaluaciones_pd, tiempo_pd), args.salida / "resumen_pd.png"
    )
    with (args.salida / "resultados.json").open("w", encoding="utf-8") as archivo:
        json.dump({"tiempo_pd": tiempo_pd, "resultados": resultados,
                   "evaluaciones_pd": evaluaciones_pd}, archivo, indent=2)

    print(f"PD: recompensa media {mean(r['recompensa_media'] for r in evaluaciones_pd):.4f}")
    for cantidad in sorted(politicas):
        grupo = [r for r in resultados if r["episodios"] == cantidad]
        print(
            f"MC {cantidad}: recompensa media "
            f"{mean(r['evaluacion']['recompensa_media'] for r in grupo):.4f}; "
            f"coincidencia {mean(r['comparacion']['porcentaje_coincidencia'] for r in grupo):.2f}%"
        )
    print(f"Resultados guardados en: {args.salida}")


if __name__ == "__main__":
    main()
