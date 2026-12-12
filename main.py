"""
Punto de entrada del proyecto.

  python main.py experiments                      # todos los experimentos + figuras
  python main.py solve --algo geo --instance data/inst_n15.json
  python main.py solve --algo bb  --instance data/inst_n10.json --time-limit 60
  python main.py solve --algo mosa --instance data/mi_ciudad.json --seed 3 --plot ruta.png
  python main.py generate 30 7 data/inst_n30.json

Algoritmos: bb (exact_bb/), geo (geo_heuristic/), mosa (metaheuristic/).
"""
import argparse
import glob
import os
import time

ROOT = os.path.dirname(os.path.abspath(__file__))


def cmd_solve(args):
    from common.model import Instance
    inst = Instance.load(args.instance)
    t = time.perf_counter()
    if args.algo == "bb":
        from exact_bb.bb import solve
        archive, info = solve(inst, time_limit=args.time_limit)
    elif args.algo == "geo":
        from geo_heuristic.geo import solve
        archive, info = solve(inst)
    else:
        from metaheuristic.mosa import solve
        archive, info = solve(inst, seed=args.seed)
    elapsed = time.perf_counter() - t

    print(f"Instancia {inst.name}: N={inst.N}, {len(inst.nofly)} zonas no-fly, {inst.S} estaciones")
    print(f"Algoritmo {args.algo}: {elapsed:.3f} s  {info}")
    print(f"Frente de Pareto aproximado ({len(archive)} soluciones):")
    print(f"  {'distancia':>10s} {'riesgo':>8s} {'recargas':>8s}   ruta")
    items = sorted(archive.items)
    for obj, order in items:
        print(f"  {obj[0]:10.2f} {obj[1]:8.3f} {obj[2]:8d}   {order}")

    if args.plot and items:
        from experiments.plots import plot_map
        plot_map(args.instance, items[0][1], args.plot)
        print("Mapa guardado en", args.plot)


def cmd_experiments(args):
    from experiments.run_experiments import run
    from experiments.plots import make_all, plot_map

    files = args.instances or sorted(glob.glob(os.path.join(ROOT, "data", "inst_n*.json")),
                                     key=lambda p: int(os.path.basename(p)[6:-5]))
    run(files, reps=args.reps, bb_limit=args.bb_limit)
    make_all(bb_limit=args.bb_limit)

    # mapa de la instancia N=15 con la ruta más corta encontrada
    from common.model import Instance
    from common.pareto import ParetoArchive
    from geo_heuristic.geo import solve as geo_solve
    from metaheuristic.mosa import solve as mosa_solve
    p15 = [f for f in files if f.endswith("inst_n15.json")]
    if p15:
        inst = Instance.load(p15[0])
        best = ParetoArchive()
        for a, _ in (geo_solve(inst), mosa_solve(inst, seed=1000)):
            for o, s in a.items:
                best.add(o, s)
        order = sorted(best.items)[0][1]
        plot_map(p15[0], order, os.path.join(ROOT, "results", "figures", "mapa_n15.png"))


def cmd_generate(args):
    from instances.generate import generate
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(generate(args.N, args.seed), f, indent=1)
    print("Instancia guardada en", args.out)


def main():
    p = argparse.ArgumentParser(description="Planificación multiobjetivo de rutas de drones")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("solve", help="resuelve una instancia .json")
    s.add_argument("--algo", choices=["bb", "geo", "mosa"], required=True)
    s.add_argument("--instance", required=True)
    s.add_argument("--time-limit", type=float, default=30.0, help="límite del B&B en segundos")
    s.add_argument("--seed", type=int, default=0, help="semilla de MOSA")
    s.add_argument("--plot", default=None, help="guardar mapa con la ruta de menor distancia")
    s.set_defaults(func=cmd_solve)

    e = sub.add_parser("experiments", help="lanza la batería de experimentos")
    e.add_argument("--reps", type=int, default=5)
    e.add_argument("--bb-limit", type=float, default=30.0)
    e.add_argument("--instances", nargs="*")
    e.set_defaults(func=cmd_experiments)

    g = sub.add_parser("generate", help="genera una instancia aleatoria")
    g.add_argument("N", type=int)
    g.add_argument("seed", type=int)
    g.add_argument("out")
    g.set_defaults(func=cmd_generate)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
