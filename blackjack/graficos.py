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


def dibujar_politica(eje, politica, as_usable, titulo):
    colores = ListedColormap(["#4c78a8", "#f58518"])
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

    sns.heatmap(
        valores, annot=etiquetas, fmt="", cmap=colores, vmin=0, vmax=1,
        cbar=False, xticklabels=list(range(2, 12)), yticklabels=list(range(12, 22)),
        ax=eje,
    )
    eje.set_title(titulo)
    eje.set_xlabel("Carta visible del crupier (11 = as)")
    eje.set_ylabel("Suma del jugador")


def graficar_politicas(politica_pd, politica_mc, repeticion):
    figura, ejes = plt.subplots(2, 2, figsize=(13, 10))

    for fila, as_usable in enumerate((False, True)):
        for columna, (nombre, politica) in enumerate((
            ("Programación dinámica", politica_pd),
            ("Monte Carlo", politica_mc),
        )):
            dibujar_politica(
                ejes[fila][columna], politica, as_usable,
                f"{nombre} - as usable: {as_usable}",
            )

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


def graficar_politicas_comparadas(politica_pd, politicas_mc, repeticion):
    if not politicas_mc:
        raise ValueError("Se necesita al menos una política de Monte Carlo")
    politicas = [("PD", politica_pd)]
    for episodios, politica in sorted(politicas_mc.items()):
        politicas.append((f"MC: {episodios:,} episodios", politica))

    figura, ejes = plt.subplots(2, len(politicas), figsize=(5 * len(politicas), 9))
    for fila, as_usable in enumerate((False, True)):
        for columna, (nombre, politica) in enumerate(politicas):
            dibujar_politica(
                ejes[fila][columna], politica, as_usable,
                f"{nombre} - as usable: {'sí' if as_usable else 'no'}",
            )
    figura.legend(
        handles=[
            Patch(facecolor="#4c78a8", label="P: pedir"),
            Patch(facecolor="#f58518", label="S: plantarse"),
        ],
        loc="lower center", ncol=2,
    )
    figura.suptitle(f"Políticas de MC en la repetición {repeticion} y referencia PD")
    figura.tight_layout(rect=(0, 0.05, 1, 0.95))
    return figura


def graficar_resumen_mc(resultados):
    if not resultados:
        raise ValueError("Se necesitan resultados de Monte Carlo")
    datos = {"Episodios": [], "Recompensa media": [], "Coincidencia (%)": [],
             "Tiempo (s)": []}
    for resultado in resultados:
        datos["Episodios"].append(f"{resultado['episodios']:,}")
        datos["Recompensa media"].append(resultado["evaluacion"]["recompensa_media"])
        datos["Coincidencia (%)"].append(
            resultado["comparacion"]["porcentaje_coincidencia"]
        )
        datos["Tiempo (s)"].append(resultado["tiempo_segundos"])

    figura, ejes = plt.subplots(1, 3, figsize=(14, 4.8))
    for eje, metrica in zip(
        ejes, ("Recompensa media", "Coincidencia (%)", "Tiempo (s)")
    ):
        sns.boxplot(data=datos, x="Episodios", y=metrica, ax=eje)
        sns.stripplot(
            data=datos, x="Episodios", y=metrica, ax=eje,
            color="black", alpha=0.4, jitter=False, size=3,
        )
        eje.set_title(metrica)
    figura.suptitle("Monte Carlo: entrenamientos independientes")
    figura.tight_layout()
    return figura


def graficar_resumen_pd(evaluaciones, tiempo_pd):
    if not evaluaciones:
        raise ValueError("Se necesitan evaluaciones de programación dinámica")
    datos = {"Resultado": [], "Partidas (%)": []}
    for evaluacion in evaluaciones:
        for nombre in ("victorias", "empates", "derrotas"):
            datos["Resultado"].append(nombre.capitalize())
            datos["Partidas (%)"].append(
                100 * evaluacion[nombre] / evaluacion["partidas"]
            )

    figura, ejes = plt.subplots(1, 2, figsize=(10, 4.8))
    sns.boxplot(data={"Recompensa media": [
        resultado["recompensa_media"] for resultado in evaluaciones
    ]}, y="Recompensa media", ax=ejes[0])
    sns.stripplot(data={"Recompensa media": [
        resultado["recompensa_media"] for resultado in evaluaciones
    ]}, y="Recompensa media", color="black", alpha=0.4, jitter=False, size=3,
        ax=ejes[0])
    ejes[0].set_title("Recompensa por evaluación")
    sns.boxplot(data=datos, x="Resultado", y="Partidas (%)", ax=ejes[1])
    sns.stripplot(
        data=datos, x="Resultado", y="Partidas (%)", color="black",
        alpha=0.4, jitter=False, size=3, ax=ejes[1],
    )
    ejes[1].set_ylim(0, 100)
    ejes[1].set_title("Resultados por evaluación")
    figura.suptitle(
        f"PD: una política, {len(evaluaciones)} evaluaciones "
        f"(cálculo: {tiempo_pd:.3f} s, una medición)"
    )
    figura.tight_layout()
    return figura


def graficar_resumen(repeticiones, tiempo_pd):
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
