from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import csv, json, math, time
from typing import List, Dict, Tuple

@dataclass
class Customer:
    idx: int
    x: float
    y: float
    demand: int
    ready: float
    due: float
    service: float

@dataclass
class Instance:
    name: str
    capacity: int
    customers: List[Customer]  # includes depot at index 0
    dist: List[List[float]]


def euclid(a: Customer, b: Customer) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def read_solomon(path: str | Path) -> Instance:
    path = Path(path)
    lines = path.read_text(encoding='utf-8', errors='ignore').splitlines()
    name = lines[0].strip()
    capacity = None
    rows: List[Customer] = []
    for i, line in enumerate(lines):
        parts = line.split()
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit() and capacity is None:
            capacity = int(parts[1])
        if len(parts) == 7 and parts[0].isdigit():
            rows.append(Customer(
                idx=int(parts[0]), x=float(parts[1]), y=float(parts[2]), demand=int(parts[3]),
                ready=float(parts[4]), due=float(parts[5]), service=float(parts[6])
            ))
    if capacity is None or not rows or rows[0].idx != 0:
        raise ValueError(f'Không đọc được file Solomon: {path}')
    n = len(rows)
    dist = [[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            dist[i][j] = euclid(rows[i], rows[j])
    return Instance(name=name, capacity=capacity, customers=rows, dist=dist)


def route_schedule(inst: Instance, route: List[int]) -> Tuple[bool, float, float]:
    """Return feasible, distance, end_time. route excludes depot, e.g. [3,5,7]."""
    load = sum(inst.customers[i].demand for i in route)
    if load > inst.capacity:
        return False, float('inf'), float('inf')
    time_now = 0.0
    distance = 0.0
    prev = 0
    for node in route:
        c = inst.customers[node]
        distance += inst.dist[prev][node]
        arrival = time_now + inst.dist[prev][node]
        start = max(arrival, c.ready)
        if start > c.due + 1e-9:
            return False, float('inf'), float('inf')
        time_now = start + c.service
        prev = node
    distance += inst.dist[prev][0]
    depot_due = inst.customers[0].due
    if time_now + inst.dist[prev][0] > depot_due + 1e-9:
        return False, float('inf'), float('inf')
    return True, distance, time_now + inst.dist[prev][0]


def solution_cost(inst: Instance, routes: List[List[int]]) -> Dict[str, float]:
    total_distance = 0.0
    feasible = True
    for r in routes:
        ok, d, _ = route_schedule(inst, r)
        feasible = feasible and ok
        total_distance += d
    return {
        'vehicles': len([r for r in routes if r]),
        'distance': round(total_distance, 4),
        'feasible': feasible,
    }


def write_result(out_dir: str | Path, inst: Instance, algo: str, routes: List[List[int]], runtime: float) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cost = solution_cost(inst, routes)
    payload = {
        'instance': inst.name,
        'algorithm': algo,
        'vehicles': cost['vehicles'],
        'distance': cost['distance'],
        'feasible': cost['feasible'],
        'runtime_sec': round(runtime, 4),
        'routes': routes,
    }
    (out_dir / f'{inst.name}_{algo}.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    csv_path = out_dir / 'summary.csv'
    exists = csv_path.exists()
    with csv_path.open('a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['instance','algorithm','vehicles','distance','feasible','runtime_sec'])
        if not exists:
            w.writeheader()
        w.writerow({k: payload[k] for k in ['instance','algorithm','vehicles','distance','feasible','runtime_sec']})


def list_instances(data_dir: str | Path, limit: int | None = None) -> List[Path]:
    paths = sorted(Path(data_dir).glob('*.txt'))
    return paths[:limit] if limit else paths
