# Planificación multiobjetivo de rutas de drones en entornos urbanos

Actividad 2 de *Diseño Avanzado de Algoritmos*. Código, instancias y resultados de los experimentos. La explicación completa (modelado, algoritmos y discusión) está en la memoria en PDF; aquí solo está lo necesario para ejecutar y entender el repositorio.

## Qué hace

Dada una ciudad con destinos de entrega, estaciones de recarga, zonas *no-fly* y zonas sensibles, calcula rutas que salen del hub, visitan cada destino una vez y vuelven, minimizando a la vez **distancia**, **riesgo** y **número de recargas**. Se comparan tres enfoques:

| Carpeta | Enfoque |
|---|---|
| `exact_bb/` | Branch & Bound multiobjetivo con poda por cotas y límite de tiempo |
| `geo_heuristic/` | Heurística geométrica: barrido angular + vecino más próximo + desenredado de cruces |
| `metaheuristic/` | Recocido simulado multiobjetivo (MOSA) con archivo de Pareto recortado por *crowding* |

`common/` tiene lo compartido: geometría (intersección de segmentos, punto en polígono, envolvente convexa), construcción del grafo con un grafo de visibilidad + Dijkstra, evaluación de rutas, Pareto y métricas.

## Requisitos

Python 3.10 o superior y:

```
pip install -r requirements.txt
```

## Ejecución

Todo de una vez (4 instancias, 3 algoritmos, 5 réplicas, figuras):

```
make run
```

Si no tienes `make` (Windows), es lo mismo que:

```
python main.py experiments
```

Tarda unos 10-12 minutos, casi todo es el B&B llegando a su límite de 30 s en las instancias grandes. Se puede cambiar con `--bb-limit` y `--reps`.

Resolver una instancia suelta:

```
python main.py solve --algo bb   --instance data/inst_n10.json
python main.py solve --algo geo  --instance data/inst_n20.json --plot ruta.png
python main.py solve --algo mosa --instance data/inst_n25.json --seed 4
make solve ALGO=mosa INSTANCE=data/inst_n15.json
```

Generar una instancia nueva (N destinos, semilla, fichero):

```
python main.py generate 30 7 data/inst_n30.json
```

## Formato de las instancias (.json)

```json
{
  "name": "city_n10_s101",
  "hub": [5.0, 5.0],
  "destinations": [[x, y], ...],
  "stations": [[x, y], ...],
  "nofly": [[[x, y], [x, y], ...], ...],
  "risk_zones": [{"center": [x, y], "radius": 1.2, "weight": 0.9}, ...],
  "wind": [wx, wy],
  "battery": {"capacity": 11.04, "alpha": 0.25}
}
```

Coordenadas en km sobre un plano de 10 x 10. Los polígonos *no-fly* son convexos. `alpha` controla cuánto afecta el viento al consumo (por eso el grafo es dirigido).

## Dataset

En `data/` están las cuatro instancias usadas en la memoria:

| Fichero | N | Zonas no-fly | Estaciones |
|---|---|---|---|
| `inst_n10.json` | 10 | 4 | 3 |
| `inst_n15.json` | 15 | 4 | 3 |
| `inst_n20.json` | 20 | 5 | 4 |
| `inst_n25.json` | 25 | 5 | 4 |

Se regeneran igual con `make instances` (semillas fijas).

## Resultados

Tras ejecutar los experimentos, en `results/`:

- `results.csv`: tiempo, tamaño del frente, hipervolumen y diversidad por réplica.
- `memory.csv`: memoria pico (tracemalloc) por algoritmo e instancia.
- `fronts.json`: frentes obtenidos y frente de referencia de cada instancia.
- `figures/`: tiempo vs N, hipervolumen y diversidad, frentes y mapa de una ruta.

## Estructura

```
├── main.py
├── Makefile
├── requirements.txt
├── common/            geometría, modelo, Pareto y métricas
├── exact_bb/          Branch & Bound
├── geo_heuristic/     heurística geométrica
├── metaheuristic/     MOSA
├── instances/         generador de instancias
├── experiments/       batería de experimentos y gráficas
├── data/              instancias .json
└── results/           salidas
```
