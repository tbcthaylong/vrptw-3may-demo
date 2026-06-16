from __future__ import annotations
from typing import List
from common import Instance, route_schedule, solution_cost


def greedy_nearest(inst: Instance) -> List[List[int]]:
    """Tham lam: mỗi tuyến chọn khách hàng khả thi gần nhất từ vị trí hiện tại."""
    unserved = set(range(1, len(inst.customers)))
    routes: List[List[int]] = []
    while unserved:
        route: List[int] = []
        while True:
            prev = route[-1] if route else 0
            candidates = []
            for j in unserved:
                trial = route + [j]
                ok, _, _ = route_schedule(inst, trial)
                if ok:
                    candidates.append((inst.dist[prev][j], inst.customers[j].due, j))
            if not candidates:
                break
            _, _, chosen = min(candidates)
            route.append(chosen)
            unserved.remove(chosen)
        if not route:
            # Trường hợp xấu: mở tuyến riêng cho khách hàng có due nhỏ nhất còn lại.
            chosen = min(unserved, key=lambda j: inst.customers[j].due)
            route = [chosen]
            unserved.remove(chosen)
        routes.append(route)
    return routes


def best_insertion_heuristic(inst: Instance) -> List[List[int]]:
    """BIH đơn giản: chèn khách hàng vào vị trí làm tăng khoảng cách ít nhất; nếu không chèn được thì mở tuyến mới."""
    unserved = set(range(1, len(inst.customers)))
    routes: List[List[int]] = []
    while unserved:
        if not routes:
            first = min(unserved, key=lambda j: inst.customers[j].due)
            routes.append([first])
            unserved.remove(first)
            continue
        best = None  # (delta, customer, route_idx, pos)
        for j in unserved:
            for r_idx, route in enumerate(routes):
                old_ok, old_dist, _ = route_schedule(inst, route)
                if not old_ok:
                    continue
                for pos in range(len(route) + 1):
                    trial = route[:pos] + [j] + route[pos:]
                    ok, new_dist, _ = route_schedule(inst, trial)
                    if ok:
                        delta = new_dist - old_dist
                        key = (delta, inst.customers[j].due, j, r_idx, pos)
                        if best is None or key < best:
                            best = key
        if best is None:
            # Không chèn được vào tuyến cũ: mở tuyến mới bằng khách hàng due sớm nhất.
            j = min(unserved, key=lambda x: inst.customers[x].due)
            routes.append([j])
            unserved.remove(j)
        else:
            _, _, j, r_idx, pos = best
            routes[r_idx] = routes[r_idx][:pos] + [j] + routes[r_idx][pos:]
            unserved.remove(j)
    return routes


def ortools_vrptw(inst: Instance, time_limit_sec: int = 10) -> List[List[int]]:
    """OR-Tools RoutingModel. Cần cài: pip install ortools."""
    try:
        from ortools.constraint_solver import pywrapcp, routing_enums_pb2
    except Exception as e:
        raise RuntimeError('Chưa cài OR-Tools. Hãy chạy: pip install ortools') from e

    n = len(inst.customers)
    max_vehicles = n - 1
    manager = pywrapcp.RoutingIndexManager(n, max_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    scale = 1000
    def dist_cb(from_index, to_index):
        i = manager.IndexToNode(from_index)
        j = manager.IndexToNode(to_index)
        return int(round(inst.dist[i][j] * scale))
    transit_idx = routing.RegisterTransitCallback(dist_cb)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

    def demand_cb(from_index):
        i = manager.IndexToNode(from_index)
        return int(inst.customers[i].demand)
    demand_idx = routing.RegisterUnaryTransitCallback(demand_cb)
    routing.AddDimensionWithVehicleCapacity(demand_idx, 0, [inst.capacity]*max_vehicles, True, 'Capacity')

    def time_cb(from_index, to_index):
        i = manager.IndexToNode(from_index)
        j = manager.IndexToNode(to_index)
        return int(round(inst.dist[i][j] + inst.customers[i].service))
    time_idx = routing.RegisterTransitCallback(time_cb)
    horizon = int(inst.customers[0].due)
    routing.AddDimension(time_idx, horizon, horizon, False, 'Time')
    time_dim = routing.GetDimensionOrDie('Time')
    for node, c in enumerate(inst.customers):
        idx = manager.NodeToIndex(node)
        time_dim.CumulVar(idx).SetRange(int(c.ready), int(c.due))

    search = pywrapcp.DefaultRoutingSearchParameters()
    search.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
    search.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    search.time_limit.seconds = int(time_limit_sec)
    solution = routing.SolveWithParameters(search)
    if solution is None:
        raise RuntimeError('OR-Tools không tìm được nghiệm trong thời gian cho phép.')

    routes: List[List[int]] = []
    for v in range(max_vehicles):
        index = routing.Start(v)
        route = []
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            if node != 0:
                route.append(node)
            index = solution.Value(routing.NextVar(index))
        if route:
            routes.append(route)
    return routes
