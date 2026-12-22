from ..reference import (
    select_min_edge,
    get_sorted_edges,
    merge_components,
    distances,
    build_residual_graph,
    find_augmenting_path,
    find_bottleneck,
    update_residual,
)


def bfs(graph, start):
    queue = [start]
    seen = {start}
    for u in queue:
        for v in sorted(graph[u]):
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return queue


def dfs(graph, start):
    stack = [start]
    order = []
    seen = set()
    while stack:
        u = stack.pop()
        if u not in seen:
            seen.add(u)
            order.append(u)
            stack.extend(sorted(graph[u], reverse=True))
    return order


def is_connected(graph):
    seen = set()
    stack = [next(iter(graph))]
    while stack:
        u = stack.pop()
        if u not in seen:
            seen.add(u)
            stack.extend(graph[u])
    return len(seen) == len(graph)


def classify_euler_graph(graph):
    active = [u for u in graph if graph[u]]
    if not active:
        return 2
    seen = set()
    stack = [active[0]]
    while stack:
        u = stack.pop()
        if u not in seen:
            seen.add(u)
            stack.extend(graph[u])
    if len(seen) != len(active):
        return 0
    odd = sum(len(graph[u]) % 2 for u in active)
    return {0: 2, 2: 1}.get(odd, 0)


def is_euler_path(graph, path):
    if not path or path[0] not in graph:
        return False
    used = set()
    for u, v in zip(path, path[1:]):
        edge = frozenset((u, v))
        if v not in graph[u] or edge in used:
            return False
        used.add(edge)
    return 2 * len(used) == sum(map(len, graph.values()))


def path_cost(graph, path):
    if not path or path[0] not in graph:
        return float("inf")
    total = 0
    for u, v in zip(path, path[1:]):
        if v not in graph[u]:
            return float("inf")
        total += graph[u][v]
    return total


def initialize_dijkstra(graph, start):
    distance = dict.fromkeys(graph, float("inf"))
    distance[start] = 0
    return distance, dict.fromkeys(graph, None), set()


def select_min_vertex(distance, visited):
    valid = (u for u in distance if u not in visited and distance[u] < float("inf"))
    return min(valid, key=lambda u: (distance[u], u), default=None)


def relax_edge(distance, parent, u, v, weight):
    candidate = distance[u] + weight
    if candidate >= distance[v]:
        return False
    distance[v] = candidate
    parent[v] = u
    return True


def relax_neighbors(graph, distance, parent, visited, u):
    count = 0
    for v, w in graph[u].items():
        if v not in visited and relax_edge(distance, parent, u, v, w):
            count += 1
    return count


def dijkstra_step(graph, distance, parent, visited):
    u = select_min_vertex(distance, visited)
    if u is not None:
        visited.add(u)
        relax_neighbors(graph, distance, parent, visited, u)
    return u


def reconstruct_path(parent, start, end):
    path = []
    while end is not None:
        path.append(end)
        if end == start:
            return path[::-1]
        end = parent[end]
    return []


def dijkstra(graph, start):
    distance, parent, visited = initialize_dijkstra(graph, start)
    while dijkstra_step(graph, distance, parent, visited) is not None:
        pass
    return distance, parent


def bfs_hamilton(graph, start):
    order = bfs(graph, start)
    return order, len(order) == len(graph) and all(
        v in graph[u] for u, v in zip(order, order[1:])
    )


def dfs_hamilton(graph, start):
    order = dfs(graph, start)
    return order, len(order) == len(graph) and all(
        v in graph[u] for u, v in zip(order, order[1:])
    )


def network_report(graph, start, end):
    distance = distances(graph, start)[0][end]
    seen = {start}
    prim_edges = []
    while len(seen) < len(graph):
        edge = select_min_edge(graph, seen)
        if edge is None:
            return distance, [], []
        prim_edges.append(edge)
        seen.add(edge[1])
    components = {u: u for u in graph}
    kruskal_edges = []
    for u, v, w in get_sorted_edges(graph):
        if merge_components(components, u, v):
            kruskal_edges.append((u, v, w))
    return distance, prim_edges, kruskal_edges


def filtered_network(graph, start, end, limit):
    filtered = {
        u: {v: w for v, w in row.items() if w <= limit} for u, row in graph.items()
    }
    return network_report(filtered, start, end)


def detour_network(graph, start, end):
    filtered = {u: row.copy() for u, row in graph.items()}
    filtered[start].pop(end, None)
    filtered[end].pop(start, None)
    return network_report(filtered, start, end)


def flow_report(graph, source, sink):
    residual = build_residual_graph(graph)
    total = 0
    while True:
        path = find_augmenting_path(residual, source, sink)
        if not path:
            break
        delta = find_bottleneck(residual, path)
        update_residual(residual, path, delta)
        total += delta
    side = {source}
    queue = [source]
    for u in queue:
        for v, w in residual[u].items():
            if w > 0 and v not in side:
                queue.append(v)
                side.add(v)
    cut = sorted(
        (u, v) for u in side for v, w in graph[u].items() if w > 0 and v not in side
    )
    return total, side, cut


def capped_flow(graph, source, sink, limit):
    adjusted = {
        u: {v: min(w, limit) for v, w in row.items()} for u, row in graph.items()
    }
    return flow_report(adjusted, source, sink)


def backup_flow(graph, source, sink):
    adjusted = {u: row.copy() for u, row in graph.items()}
    adjusted[source].pop(sink, None)
    return flow_report(adjusted, source, sink)


funcs = {
    **{
        f"T{i:02}": fn
        for i, fn in enumerate(
            [bfs, dfs, is_connected, classify_euler_graph, is_euler_path], 1
        )
    },
    **{
        f"D{i:02}": fn
        for i, fn in enumerate(
            [
                path_cost,
                initialize_dijkstra,
                select_min_vertex,
                relax_edge,
                relax_neighbors,
                dijkstra_step,
                reconstruct_path,
                dijkstra,
            ],
            1,
        )
    },
    "X3B": bfs_hamilton,
    "X3D": dfs_hamilton,
    "X4F": filtered_network,
    "X4D": detour_network,
    "X5C": capped_flow,
    "X5B": backup_flow,
}

helpers = {
    "D05": [relax_edge],
    "D06": [select_min_vertex, relax_edge, relax_neighbors],
    "D08": [
        initialize_dijkstra,
        select_min_vertex,
        relax_edge,
        relax_neighbors,
        dijkstra_step,
    ],
    "X4": [distances, select_min_edge, get_sorted_edges, merge_components],
    "X5": [
        build_residual_graph,
        find_augmenting_path,
        find_bottleneck,
        update_residual,
    ],
}
dependencies = {"X3B": bfs, "X3D": dfs, "X4": network_report, "X5": flow_report}
