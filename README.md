# Blackjack RL

Proyecto en Python para estudiar y comparar dos métodos que obtienen una
estrategia para jugar Blackjack contra el crupier:

- **Programación dinámica (PD):** usa un modelo conocido de las probabilidades
  de las cartas e iteración de valores para calcular una política.
- **Monte Carlo (MC):** aprende valores de acciones a partir de partidas completas,
  usando primera visita y exploración epsilon-greedy.

El objetivo es decidir cuándo pedir una carta y cuándo plantarse para maximizar
la recompensa esperada.

## Reglas y estado

- Se simula una baraja infinita: las extracciones son independientes. Los
  valores de 2 a 9 y el as aparecen con probabilidad `1/13` cada uno; el
  valor 10 aparece con probabilidad `4/13`.
- El as vale 11 si no hace que la mano supere 21; de lo contrario, vale 1.
  Es *usable* cuando cuenta como 11.
- El crupier pide mientras su suma sea menor que 17 y se planta con 17,
  incluso con un as usable.
- Las acciones son pedir o plantarse.
- Ganar entrega `+1`, perder `-1` y empatar `0`. Antes del final, la
  recompensa es `0`.
- Si el jugador empieza con menos de 12, recibe cartas automáticamente hasta
  alcanzar al menos 12, antes de tomar una decisión.

El estado de decisión es `(suma_jugador, carta_visible_crupier, as_usable)`.
Por ejemplo, `(18, 10, True)` significa que el jugador suma 18, ve un 10 del
crupier y tiene un as usable. El modelo considera 200 combinaciones de estado.

## Requisitos y pruebas

Se necesita Python 3. Para generar gráficos con Seaborn y Matplotlib, instala
las dependencias desde la raíz del proyecto:

```bash
python -m pip install -r requirements.txt
```

Para ejecutar las pruebas:

```bash
python -m unittest discover -s tests -v
```

## Ejecutar la comparación

Desde la raíz del proyecto:

```bash
python main.py
```

El programa calcula la política de PD, entrena MC y evalúa ambas en partidas
nuevas. También evalúa una estrategia de referencia que pide con menos de 17
y se planta desde 17. Las políticas se mantienen en memoria y no se guardan
en archivos.

Para cambiar los parámetros y mostrar las tablas de estrategia:

```bash
python main.py --episodios 100000 --partidas 10000 --repeticiones 3 --semilla 42 --tablas
```

| Opción | Función | Valor predeterminado |
|---|---|---:|
| `--episodios` | Partidas de entrenamiento de MC por repetición | 100000 |
| `--partidas` | Partidas de evaluación por política y repetición | 10000 |
| `--repeticiones` | Entrenamientos y evaluaciones con distintas semillas | 1 |
| `--semilla` | Semilla base para generar los experimentos | 42 |
| `--tablas` | Muestra las estrategias de PD y MC | Desactivada |
| `--graficos` | Guarda gráficos en formato PNG | Desactivada |
| `--directorio-graficos` | Carpeta base para los gráficos | `graficos` |

`--episodios`, `--partidas` y `--repeticiones` deben ser enteros positivos.
Para ver las opciones disponibles, ejecuta `python main.py --help`.

Ej para generar los gráficos:

```bash
python main.py --repeticiones 3 --graficos --directorio-graficos graficos
```

Cada ejecución crea una subcarpeta nueva en el directorio indicado, sin
sobrescribir ejecuciones anteriores. Su ruta se imprime al finalizar. Contiene:

- `politicas_001.png`, `politicas_002.png`, etc.: mapas de acciones de PD y MC
  con y sin as usable, uno por repetición.
- `resumen.png`: gráficos de líneas para recompensa media, tiempo y coincidencia
  entre políticas, y gráficos de puntos para victorias, empates y derrotas.

En cada repetición se crea y entrena un nuevo agente MC. Durante el entrenamiento,
epsilon disminuye desde `1.0` hasta un mínimo de `0.05`. La evaluación utiliza
la política resultante sin exploración ni actualización de valores. Si dos
acciones tienen el mismo valor, se elige plantarse.

### Comparar cantidades de episodios

Para repetir el experimento del informe con 50 entrenamientos independientes
de MC por configuración y 10.000 partidas de evaluación por política:

```bash
python comparar_episodios.py --episodios 100000 1000000 --repeticiones 50 --partidas 10000 --semilla 42
```

Los resultados se guardan en `graficos/comparacion_episodios/`: una figura de
las políticas de la última repetición, un resumen de MC, un resumen de PD y
un archivo `resultados.json` con los datos. El comando sobrescribe esos cuatro
archivos si ya existen; usa `--salida otra_carpeta` para conservarlos.

Para regenerar las figuras del informe con los datos guardados, sin repetir
todos los entrenamientos:

```bash
python comparar_episodios.py --datos "informe y ppt/figuras/resultados.json" --salida graficos/figuras_informe
```

Esta opción vuelve a entrenar la última repetición de cada configuración para
reconstruir y verificar sus políticas; los tiempos del resumen siguen siendo
los medidos en el experimento original. PD se calcula una sola vez: aumentar
los episodios de MC no cambia su política. Sus evaluaciones pueden variar por
las partidas aleatorias.


## Archivos principales

- `blackjack/enviroment.py`: reglas y simulación de partidas.
- `blackjack/pd.py`: modelo probabilístico e iteración de valores.
- `blackjack/mc.py`: control Monte Carlo.
- `blackjack/evaluation.py`: evaluación y comparación de políticas.
- `blackjack/graficos.py`: visualizaciones.
- `main.py`: ejecución del experimento desde la línea de comandos.
- `tests/`: pruebas del ambiente y de ambos métodos.

## Referencia

Sutton, R. S. y Barto, A. G. (2018). *Reinforcement Learning: An Introduction*,
2.ª edición. Capítulos 4 (programación dinámica) y 5 (Monte Carlo y Blackjack).
[Libro disponible en línea](http://incompleteideas.net/book/the-book-2nd.html).

## Autor

Enzo Vásquez C.
