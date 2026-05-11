from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import random
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Any, Callable, Dict, List, Tuple


ROOT_DIR = Path(__file__).resolve().parents[1]
PART1_ALGORITHMS_DIR = ROOT_DIR / "Parte1" / "algoritmos"
PART2_DIR = ROOT_DIR / "Parte2"
OUTPUT_DIR = Path(__file__).resolve().parent / "salida"
SCENARIOS_DIR = OUTPUT_DIR / "escenarios"

ALGORITHMS = ("bfs", "dfs", "ucs", "astar")
Cell = Tuple[int, int]


def load_package_module(package_name: str, package_dir: Path, module_name: str) -> ModuleType:
    package_spec = importlib.util.spec_from_file_location(
        package_name,
        package_dir / "__init__.py",
        submodule_search_locations=[str(package_dir)],
    )
    if package_spec is None or package_spec.loader is None:
        raise ImportError(f"No se pudo cargar el paquete {package_name}")

    package = importlib.util.module_from_spec(package_spec)
    sys.modules[package_name] = package
    package_spec.loader.exec_module(package)

    module_path = package_dir / f"{module_name}.py"
    full_name = f"{package_name}.{module_name}"
    module_spec = importlib.util.spec_from_file_location(full_name, module_path)
    if module_spec is None or module_spec.loader is None:
        raise ImportError(f"No se pudo cargar el modulo {full_name}")

    module = importlib.util.module_from_spec(module_spec)
    sys.modules[full_name] = module
    module_spec.loader.exec_module(module)
    return module


def load_search_module() -> ModuleType:
    if str(PART2_DIR) not in sys.path:
        sys.path.insert(0, str(PART2_DIR))
    from algoritmos import search

    return search


kruskal_module = load_package_module("parte1_algoritmos", PART1_ALGORITHMS_DIR, "kruskal")
prim_module = load_package_module("parte1_algoritmos", PART1_ALGORITHMS_DIR, "prim")
search_module = load_search_module()

GENERATORS: Dict[str, Callable[[int, int, int | None], dict[str, Any]]] = {
    "kruskal": kruskal_module.generate_kruskal,
    "prim": prim_module.generate_prim,
}


def manhattan(a: Cell, b: Cell) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def choose_endpoints(rows: int, cols: int, rng: random.Random, min_distance: int) -> tuple[Cell, Cell]:
    if rows * cols < 2:
        raise ValueError("La grilla debe tener al menos dos celdas.")
    if rows + cols - 2 < min_distance:
        raise ValueError(
            f"La distancia minima {min_distance} no cabe en una grilla {rows} x {cols}."
        )

    for _ in range(10_000):
        start = (rng.randrange(rows), rng.randrange(cols))
        end = (rng.randrange(rows), rng.randrange(cols))
        if start != end and manhattan(start, end) >= min_distance:
            return start, end

    raise RuntimeError("No se pudieron elegir puntos validos para el escenario.")


def scenario_filename(index: int, generator_name: str) -> str:
    return f"escenario_{index:03d}_{generator_name}.json"


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def run_algorithm(
    maze: dict[str, Any],
    algorithm: str,
) -> dict[str, Any]:
    start = (int(maze["start"][0]), int(maze["start"][1]))
    end = (int(maze["end"][0]), int(maze["end"][1]))

    t0 = time.perf_counter()
    result = search_module.solve(
        maze["walls"],
        int(maze["rows"]),
        int(maze["cols"]),
        start,
        end,
        algorithm,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000

    return {
        "algorithm": algorithm,
        "found": bool(result.path),
        "nodes_explored": result.nodes_explored,
        "path_cells": result.path_cells,
        "path_steps": result.path_steps,
        "time_ms": round(elapsed_ms, 4),
    }


def rank_results(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ordered = sorted(
        results,
        key=lambda item: (
            not item["found"],
            item["path_steps"] if item["found"] else 10**18,
            item["nodes_explored"],
            item["time_ms"],
            item["algorithm"],
        ),
    )
    rank_by_algorithm = {item["algorithm"]: rank for rank, item in enumerate(ordered, start=1)}

    ranked: list[dict[str, Any]] = []
    for item in results:
        enriched = dict(item)
        enriched["rank"] = rank_by_algorithm[item["algorithm"]]
        ranked.append(enriched)
    return ranked


def build_scenarios(
    rows: int,
    cols: int,
    count: int,
    seed: int,
    generator_names: list[str],
    min_distance: int,
) -> list[dict[str, Any]]:
    scenarios: list[dict[str, Any]] = []
    rng = random.Random(seed)

    scenario_index = 1
    for generator_name in generator_names:
        generator = GENERATORS[generator_name]
        for local_index in range(1, count + 1):
            maze_seed = seed + scenario_index * 97 + (0 if generator_name == "prim" else 10_000)
            endpoint_rng = random.Random(seed + scenario_index * 193)
            start, end = choose_endpoints(rows, cols, endpoint_rng, min_distance)
            maze = generator(rows, cols, maze_seed)
            maze["start"] = [start[0], start[1]]
            maze["end"] = [end[0], end[1]]
            maze["scenario"] = scenario_index
            maze["scenario_index_for_generator"] = local_index
            maze["min_manhattan_distance"] = min_distance
            maze["actual_manhattan_distance"] = manhattan(start, end)

            path = SCENARIOS_DIR / scenario_filename(scenario_index, generator_name)
            write_json(path, maze)
            scenarios.append(
                {
                    "scenario": scenario_index,
                    "generator": generator_name,
                    "maze_seed": maze_seed,
                    "maze_file": str(path.relative_to(ROOT_DIR)),
                    "rows": rows,
                    "cols": cols,
                    "start": list(start),
                    "end": list(end),
                    "manhattan_distance": manhattan(start, end),
                    "maze": maze,
                }
            )
            scenario_index += 1

    rng.random()
    return scenarios


def summarize(all_scenarios: list[dict[str, Any]]) -> list[dict[str, Any]]:
    summary: list[dict[str, Any]] = []
    for algorithm in ALGORITHMS:
        rows = [
            result
            for scenario in all_scenarios
            for result in scenario["results"]
            if result["algorithm"] == algorithm
        ]
        total = len(rows)
        summary.append(
            {
                "algorithm": algorithm,
                "scenarios": total,
                "found": sum(1 for item in rows if item["found"]),
                "avg_rank": round(sum(item["rank"] for item in rows) / total, 4),
                "avg_nodes_explored": round(
                    sum(item["nodes_explored"] for item in rows) / total, 4
                ),
                "avg_path_steps": round(sum(item["path_steps"] for item in rows) / total, 4),
                "avg_time_ms": round(sum(item["time_ms"] for item in rows) / total, 4),
                "best_rank_count": sum(1 for item in rows if item["rank"] == 1),
            }
        )

    summary.sort(key=lambda item: (item["avg_rank"], item["avg_nodes_explored"], item["avg_time_ms"]))
    for index, item in enumerate(summary, start=1):
        item["overall_rank"] = index
    return summary


def write_csv_files(scenarios: list[dict[str, Any]], summary: list[dict[str, Any]]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    result_rows: list[dict[str, Any]] = []
    for scenario in scenarios:
        for result in sorted(scenario["results"], key=lambda item: item["rank"]):
            result_rows.append(
                {
                    "scenario": scenario["scenario"],
                    "generator": scenario["generator"],
                    "rows": scenario["rows"],
                    "cols": scenario["cols"],
                    "start": scenario["start"],
                    "end": scenario["end"],
                    "manhattan_distance": scenario["manhattan_distance"],
                    "algorithm": result["algorithm"],
                    "rank": result["rank"],
                    "found": result["found"],
                    "nodes_explored": result["nodes_explored"],
                    "path_steps": result["path_steps"],
                    "time_ms": result["time_ms"],
                }
            )

    resumen_path = OUTPUT_DIR / "resumen.csv"
    with resumen_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(result_rows[0].keys()))
        writer.writeheader()
        writer.writerows(result_rows)

    ranking_path = OUTPUT_DIR / "ranking_promedio.csv"
    with ranking_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(summary[0].keys()))
        writer.writeheader()
        writer.writerows(summary)


def write_markdown_report(scenarios: list[dict[str, Any]], summary: list[dict[str, Any]]) -> None:
    lines = [
        "# Resultados Parte 3",
        "",
        "## Ranking promedio",
        "",
        "| Ranking | Algoritmo | Rank promedio | Nodos promedio | Pasos promedio | Tiempo promedio (ms) | Veces en 1er lugar |",
        "| ------- | --------- | ------------- | -------------- | -------------- | -------------------- | ------------------ |",
    ]
    for item in summary:
        lines.append(
            "| {overall_rank} | {algorithm} | {avg_rank} | {avg_nodes_explored} | "
            "{avg_path_steps} | {avg_time_ms} | {best_rank_count} |".format(**item)
        )

    lines.extend(
        [
            "",
            "## Resultados por escenario",
            "",
            "| Escenario | Generador | Inicio | Fin | Dist. Manhattan | 1er | 2do | 3ro | 4to |",
            "| --------- | --------- | ------ | --- | --------------- | --- | --- | --- | --- |",
        ]
    )
    for scenario in scenarios:
        ranked = sorted(scenario["results"], key=lambda item: item["rank"])
        names = [item["algorithm"].upper() for item in ranked]
        lines.append(
            f"| {scenario['scenario']} | {scenario['generator']} | {scenario['start']} | "
            f"{scenario['end']} | {scenario['manhattan_distance']} | "
            f"{names[0]} | {names[1]} | {names[2]} | {names[3]} |"
        )

    (OUTPUT_DIR / "reporte.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_comparison(args: argparse.Namespace) -> dict[str, Any]:
    generator_names = ["prim", "kruskal"] if args.generator == "both" else [args.generator]
    scenarios = build_scenarios(
        rows=args.rows,
        cols=args.cols,
        count=args.mazes,
        seed=args.seed,
        generator_names=generator_names,
        min_distance=args.min_distance,
    )

    clean_scenarios: list[dict[str, Any]] = []
    for scenario in scenarios:
        results = [run_algorithm(scenario["maze"], algorithm) for algorithm in ALGORITHMS]
        ranked_results = rank_results(results)
        clean_scenario = {key: value for key, value in scenario.items() if key != "maze"}
        clean_scenario["results"] = ranked_results
        clean_scenarios.append(clean_scenario)

    summary = summarize(clean_scenarios)
    payload = {
        "config": {
            "rows": args.rows,
            "cols": args.cols,
            "mazes_per_generator": args.mazes,
            "total_scenarios": len(clean_scenarios),
            "seed": args.seed,
            "generator": args.generator,
            "min_distance": args.min_distance,
            "algorithms": list(ALGORITHMS),
            "ranking_criteria": [
                "solucion encontrada",
                "menor longitud de camino",
                "menos nodos explorados",
                "menor tiempo",
            ],
        },
        "summary": summary,
        "scenarios": clean_scenarios,
    }

    write_json(OUTPUT_DIR / "resultados.json", payload)
    write_csv_files(clean_scenarios, summary)
    write_markdown_report(clean_scenarios, summary)
    return payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compara BFS, DFS, UCS y A* en multiples laberintos aleatorios."
    )
    parser.add_argument("--rows", type=int, default=45, help="Filas de cada laberinto.")
    parser.add_argument("--cols", type=int, default=55, help="Columnas de cada laberinto.")
    parser.add_argument("--mazes", type=int, default=25, help="Escenarios por generador.")
    parser.add_argument("--seed", type=int, default=2026, help="Semilla base reproducible.")
    parser.add_argument(
        "--generator",
        choices=["prim", "kruskal", "both"],
        default="prim",
        help="Generador de laberintos para los escenarios.",
    )
    parser.add_argument(
        "--min-distance",
        type=int,
        default=10,
        help="Distancia Manhattan minima entre inicio y fin.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = run_comparison(args)

    print("Comparacion completada.")
    print(f"Escenarios generados: {payload['config']['total_scenarios']}")
    print(f"Resultados: {OUTPUT_DIR / 'resultados.json'}")
    print(f"CSV por escenario: {OUTPUT_DIR / 'resumen.csv'}")
    print(f"Ranking promedio: {OUTPUT_DIR / 'ranking_promedio.csv'}")
    print()
    print("Ranking promedio:")
    for item in payload["summary"]:
        print(
            f"{item['overall_rank']}. {item['algorithm'].upper()} "
            f"(rank promedio {item['avg_rank']}, nodos {item['avg_nodes_explored']}, "
            f"tiempo {item['avg_time_ms']} ms)"
        )


if __name__ == "__main__":
    main()
