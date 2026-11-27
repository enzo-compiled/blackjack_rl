import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from blackjack.mc import PEDIR, PLANTARSE


def nombre_corto(nombre):
    if nombre == "Programación dinámica":
        return "PD"
    if nombre == "Monte Carlo":
        return "MC"
    if nombre == "Referencia: plantarse desde 17":
        return "Referencia\n(plantarse desde 17)"
    return nombre


def graficar_politicas(politica_pd, politica_mc, repeticion):
    """Muestra las acciones por suma, carta visible y as usable."""
    figura, ejes = plt.subplots(2, 2, figsize=(13, 10))
    colores = ListedColormap(["#4c78a8", "#f58518"])

    for fila, as_usable in enumerate((False, True)):
        for columna, (nombre, politica) in enumerate((
            ("Programación dinámica", politica_pd),
            ("Monte Carlo", politica_mc),
        )):
            valores = []
            etiquetas = []
            for suma in range(12, 22):
                valores_fila = []
                etiquetas_fila = []
                for carta in range(2, 12):
                    accion = politica[(suma, carta, as_usable)]
                    if accion == PEDIR:
                        valores_fila.append(0)
                        etiquetas_fila.append("P")
                    elif accion == PLANTARSE:
                        valores_fila.append(1)
                        etiquetas_fila.append("S")
                    else:
                        raise ValueError("Acción inválida: " + str(accion))
                valores.append(valores_fila)
                etiquetas.append(etiquetas_fila)

            eje = ejes[fila][columna]
            sns.heatmap(
                valores,
                annot=etiquetas,
                fmt="",
                cmap=colores,
                vmin=0,
                vmax=1,
                cbar=False,
                xticklabels=list(range(2, 12)),
                yticklabels=list(range(12, 22)),
                ax=eje,
            )
            eje.set_title(f"{nombre} - as usable: {as_usable}")
            eje.set_xlabel("Carta visible del crupier (11 = as)")
            eje.set_ylabel("Suma del jugador")

    figura.legend(
        handles=[
            Patch(facecolor="#4c78a8", label="P: pedir"),
            Patch(facecolor="#f58518", label="S: plantarse"),
        ],
        loc="lower center",
        ncol=2,
    )
    figura.suptitle(f"Políticas aprendidas - repetición {repeticion}")
    figura.tight_layout(rect=(0, 0.04, 1, 0.96))
    return figura


def graficar_resumen(repeticiones, tiempo_pd):
    """Compara los resultados observados en todas las repeticiones."""
    if not repeticiones:
        raise ValueError("Se necesita al menos una repetición")

    recompensas = {"Repetición": [], "Método": [], "Recompensa media": []}
    resultados = {"Método": [], "Resultado": [], "Porcentaje": []}
    tiempos = {"Repetición": [], "Segundos": []}
    coincidencias = {"Repetición": [], "Porcentaje": []}

    for repeticion in repeticiones:
        numero = repeticion["numero"]
        for metodo, resultado in repeticion["resultados"].items():
            nombre = nombre_corto(metodo)
            recompensas["Repetición"].append(numero)
            recompensas["Método"].append(nombre)
            recompensas["Recompensa media"].append(resultado["recompensa_media"])
            for categoria in ("victorias", "empates", "derrotas"):
                resultados["Método"].append(nombre)
                resultados["Resultado"].append(categoria.capitalize())
                resultados["Porcentaje"].append(
                    100 * resultado[categoria] / resultado["partidas"]
                )
        tiempos["Repetición"].append(numero)
        tiempos["Segundos"].append(repeticion["tiempo_mc"])
        coincidencias["Repetición"].append(numero)
        coincidencias["Porcentaje"].append(
            repeticion["comparacion"]["porcentaje_coincidencia"]
        )

    figura, ejes = plt.subplots(2, 2, figsize=(15, 10))
    sns.lineplot(
        data=recompensas, x="Repetición", y="Recompensa media",
        hue="Método", marker="o", ax=ejes[0][0],
    )
    ejes[0][0].axhline(0, color="black", linewidth=0.8)
    ejes[0][0].set_title("Recompensa media de evaluación por repetición")

    sns.stripplot(
        data=resultados, x="Resultado", y="Porcentaje", hue="Método",
        dodge=True, jitter=False, ax=ejes[0][1],
    )
    ejes[0][1].set_ylim(0, 100)
    ejes[0][1].set_title("Resultados de evaluación (un punto por repetición)")
    ejes[0][1].set_ylabel("Partidas (%)")

    sns.lineplot(data=tiempos, x="Repetición", y="Segundos", marker="o", ax=ejes[1][0])
    ejes[1][0].axhline(
        tiempo_pd, color="darkorange", linestyle="--", label="PD (medido una vez)"
    )
    ejes[1][0].plot([], [], color="C0", marker="o", label="MC")
    ejes[1][0].legend()
    ejes[1][0].set_title("Tiempo de cálculo de PD y entrenamiento de MC")
    ejes[1][0].set_ylabel("Tiempo (segundos)")
    ejes[1][0].set_ylim(bottom=0)

    sns.lineplot(
        data=coincidencias, x="Repetición", y="Porcentaje", marker="o", ax=ejes[1][1]
    )
    ejes[1][1].set_ylim(0, 100)
    ejes[1][1].set_title("Coincidencia de acciones MC con PD")
    ejes[1][1].set_ylabel("Estados coincidentes (%)")

    for eje in (ejes[0][0], ejes[1][0], ejes[1][1]):
        eje.set_xticks([repeticion["numero"] for repeticion in repeticiones])
    figura.suptitle("Resumen de las repeticiones")
    figura.tight_layout()
    return figura


def guardar_figura(figura, ruta):
    try:
        figura.savefig(ruta, dpi=150, bbox_inches="tight")
    finally:
        plt.close(figura)
