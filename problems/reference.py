def distances(graph, start):
    d = {v: float("inf") for v in graph}
    d[start] = 0
    parent = {}
    todo = set(graph)
    while todo:
        u = min(todo, key=lambda v: (d[v], v))
        todo.remove(u)
        for v, w in graph[u].items():
            if d[u] + w < d[v]:
                d[v] = d[u] + w
                parent[v] = u
    return d, parent


def dijkstra_shortest_path(graph, start, end):
    d, parent = distances(graph, start)
    if d[end] == float("inf"):
        return d[end], []
    path = [end]
    while path[-1] != start:
        path.append(parent[path[-1]])
    return d[end], path[::-1]


def vertices_within_distance(graph, start, limit):
    d, _ = distances(graph, start)
    return sorted(v for v in graph if v != start and d[v] <= limit)


def nearest_destination(graph, start, destinations):
    d, _ = distances(graph, start)
    return min(
        ((v, d[v]) for v in destinations if d[v] < float("inf")),
        key=lambda p: (p[1], p[0]),
        default=(None, float("inf")),
    )


def farthest_reachable_vertex(graph, start):
    d, _ = distances(graph, start)
    return min(
        ((v, d[v]) for v in graph if v != start and d[v] < float("inf")),
        key=lambda p: (-p[1], p[0]),
        default=(None, float("inf")),
    )


def all_pairs_shortest_paths(graph):
    matrix = []
    for u in sorted(graph):
        d, _ = distances(graph, u)
        matrix.append([d[v] for v in sorted(graph)])
    return matrix


def shortest_path_via(graph, start, end, via):
    return distances(graph, start)[0][via] + distances(graph, via)[0][end]


def select_min_edge(graph, visited):
    return min(
        ((u, v, w) for u in visited for v, w in graph[u].items() if v not in visited),
        key=lambda e: (e[2], e[0], e[1]),
        default=None,
    )


def prim(graph, start):
    seen = {start}
    edges = []
    while len(seen) < len(graph):
        e = select_min_edge(graph, seen)
        if e is None:
            return float("inf"), []
        seen.add(e[1])
        edges.append(e)
    return sum(e[2] for e in edges), edges


def get_sorted_edges(graph):
    return sorted(
        ((u, v, w) for u in graph for v, w in graph[u].items() if u < v),
        key=lambda e: (e[2], e[0], e[1]),
    )


def merge_components(component, u, v):
    old = component[v]
    if component[u] == old:
        return False
    for x in component:
        if component[x] == old:
            component[x] = component[u]
    return True


def kruskal(graph):
    component = {x: x for x in graph}
    edges = []
    for e in get_sorted_edges(graph):
        if merge_components(component, e[0], e[1]):
            edges.append(e)
    if len(edges) != len(graph) - 1:
        return float("inf"), []
    return sum(e[2] for e in edges), edges


def build_residual_graph(graph):
    r = {u: graph[u].copy() for u in graph}
    for u in graph:
        for v in graph[u]:
            r[v].setdefault(u, 0)
    return r


def find_augmenting_path(residual, source, sink):
    q = [[source]]
    seen = {source}
    for path in q:
        u = path[-1]
        if u == sink:
            return path
        for v in sorted(residual[u]):
            if residual[u][v] > 0 and v not in seen:
                q.append(path + [v])
                seen.add(v)
    return []


def find_bottleneck(residual, path):
    return min(residual[u][v] for u, v in zip(path, path[1:]))


def update_residual(residual, path, delta):
    for u, v in zip(path, path[1:]):
        residual[u][v] -= delta
        residual[v][u] += delta


def edmonds_karp(graph, source, sink):
    residual = build_residual_graph(graph)
    total = 0
    while True:
        path = find_augmenting_path(residual, source, sink)
        if not path:
            return total, residual
        delta = find_bottleneck(residual, path)
        update_residual(residual, path, delta)
        total += delta
