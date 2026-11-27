import argparse
import random
import tempfile
import time
from pathlib import Path

from blackjack.enviroment import BlackjackEnv
from blackjack.evaluation import (
    comparar_politicas,
    evaluar_politica,
    politica_umbral,
    resumir_visitas,
)
from blackjack.mc import BlackjackMC, PEDIR
from blackjack.pd import BlackjackDP


def entero_positivo(valor):
    try:
        numero = int(valor)
    except ValueError:
        raise argparse.ArgumentTypeError("debe ser un número entero")
    if numero < 1:
        raise argparse.ArgumentTypeError("debe ser mayor que cero")
    return numero


def mostrar_resultados(nombre, resultados):
    partidas = resultados["partidas"]
    print("\n" + nombre)
    for nombre_resultado in ("victorias", "empates", "derrotas"):
        cantidad = resultados[nombre_resultado]
        print(
            f"  {nombre_resultado.capitalize()}: {cantidad} "
            f"({100 * cantidad / partidas:.2f}%)"
        )
    print(f"  Recompensa media: {resultados['recompensa_media']:.4f}")


def mostrar_tabla(nombre, politica, as_usable):
    print(f"\n{nombre} - as usable: {as_usable}")
    print("Suma | " + " ".join(f"{carta:>2}" for carta in range(2, 12)))
    for suma in range(12, 22):
        fila = []
        for carta in range(2, 12):
            accion = politica[(suma, carta, as_usable)]
            fila.append(" P" if accion == PEDIR else " S")
        print(f"{suma:>4} | " + " ".join(fila))


def main():
    parser = argparse.ArgumentParser(
        description="Compara Blackjack con programación dinámica y Monte Carlo."
    )
    parser.add_argument("--episodios", type=entero_positivo, default=100000)
    parser.add_argument("--partidas", type=entero_positivo, default=10000)
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--repeticiones", type=entero_positivo, default=1)
    parser.add_argument(
        "--tablas", action="store_true", help="mostrar las políticas de PD y MC"
    )
    parser.add_argument(
        "--graficos", action="store_true", help="guardar gráficos PNG sin abrir ventanas"
    )
    parser.add_argument(
        "--directorio-graficos", default="graficos",
        help="carpeta donde crear una subcarpeta para los gráficos (por defecto: graficos)",
    )
    args = parser.parse_args()

    repeticiones = []
    directorio_salida = None
    if args.graficos:
        from blackjack.graficos import (
            graficar_politicas, graficar_resumen, guardar_figura,
        )

        directorio = Path(args.directorio_graficos)
        directorio.mkdir(parents=True, exist_ok=True)
        directorio_salida = Path(tempfile.mkdtemp(prefix="ejecucion_", dir=directorio))

    inicio = time.perf_counter()
    pd = BlackjackDP()
    politica_pd = pd.solve()
    tiempo_pd = time.perf_counter() - inicio
    politica_17 = politica_umbral(politica_pd)

    print(f"PD: construcción del modelo y cálculo: {tiempo_pd:.3f} s")
    print(f"Entrenamiento MC: {args.episodios} episodios por repetición")
    print(f"Evaluación: {args.partidas} partidas por política")

    for repeticion in range(args.repeticiones):
        semilla_entrenamiento = args.semilla + repeticion
        semilla_evaluacion = args.semilla + args.repeticiones + repeticion

        random.seed(semilla_entrenamiento)
        inicio = time.perf_counter()
        mc = BlackjackMC(BlackjackEnv())
        mc.entrenar(episodios=args.episodios)
        tiempo_mc = time.perf_counter() - inicio

        print(
            f"\n=== Repetición {repeticion + 1}: "
            f"semillas entrenamiento={semilla_entrenamiento}, "
            f"evaluación={semilla_evaluacion} ==="
        )
        print(f"MC: inicialización y entrenamiento: {tiempo_mc:.3f} s")

        resultados_metodos = {}
        for nombre, politica in (
            ("Programación dinámica", politica_pd),
            ("Monte Carlo", mc.politica),
            ("Referencia: plantarse desde 17", politica_17),
        ):
            resultados = evaluar_politica(politica, args.partidas, semilla_evaluacion)
            resultados_metodos[nombre] = resultados
            mostrar_resultados(nombre, resultados)

        comparacion = comparar_politicas(politica_pd, mc.politica, pd)
        visitas = resumir_visitas(mc.visitas)
        print(
            "\nCoincidencia MC con PD: "
            f"{comparacion['coincidencias']}/{comparacion['estados']} "
            f"({comparacion['porcentaje_coincidencia']:.2f}%)"
        )
        print(
            "Pérdida media de valor por estado según PD: "
            f"{comparacion['perdida_media_valor']:.4f}"
        )
        print(
            f"Pares estado-acción sin visitas en MC: "
            f"{visitas['sin_visitas']}/{visitas['pares']}"
        )

        if args.tablas:
            print("\nP = pedir; S = plantarse. La carta 11 representa un as.")
            for as_usable in (False, True):
                mostrar_tabla("PD", politica_pd, as_usable)
                mostrar_tabla("MC", mc.politica, as_usable)

        if args.graficos:
            numero = repeticion + 1
            repeticiones.append({
                "numero": numero,
                "resultados": resultados_metodos,
                "tiempo_mc": tiempo_mc,
                "comparacion": comparacion,
            })
            figura = graficar_politicas(politica_pd, mc.politica, numero)
            guardar_figura(
                figura, directorio_salida / f"politicas_{numero:03d}.png"
            )

    if args.graficos:
        figura = graficar_resumen(repeticiones, tiempo_pd)
        guardar_figura(figura, directorio_salida / "resumen.png")
        print(f"\nGráficos guardados en: {directorio_salida}")


if __name__ == "__main__":
    main()