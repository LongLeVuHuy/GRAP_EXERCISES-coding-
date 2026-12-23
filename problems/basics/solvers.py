def unique_vertices(vertices):
    return list(dict.fromkeys(vertices))


def set_operations(A, B):
    a, b = set(A), set(B)
    return sorted(a | b), sorted(a & b), sorted(a - b), sorted(a ^ b)


def vertex_frequency(vertices):
    counts = {}
    for v in vertices:
        counts[v] = counts.get(v, 0) + 1
    return counts


def sort_edges(edges):
    return sorted(edges, key=lambda e: (e[2], e[0], e[1]))


def simulate_stack_queue(operations):
    from collections import deque

    stack = []
    queue = deque()
    left, right = [], []
    for op in operations:
        if op[0] == "push":
            stack.append(op[1])
            queue.append(op[1])
        else:
            left.append(stack.pop() if stack else None)
            right.append(queue.popleft() if queue else None)
    return left, right


def build_adj_list(vertices, edges):
    graph = {u: [] for u in vertices}
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)
    for row in graph.values():
        row.sort()
    return graph


def build_adj_matrix(vertices, edges):
    index = {u: i for i, u in enumerate(vertices)}
    matrix = [[0] * len(vertices) for _ in vertices]
    for u, v in edges:
        i, j = index[u], index[v]
        matrix[i][j] = matrix[j][i] = 1
    return matrix


def tree_cost(graph, allowed):
    seen = {next(iter(graph))}
    cost = 0
    while len(seen) < len(graph):
        edge = min(
            (
                (w, v)
                for u in seen
                for v, w in graph[u].items()
                if v not in seen and allowed(w)
            ),
            default=None,
        )
        if edge is None:
            return -1
        w, v = edge
        seen.add(v)
        cost += w
    return cost


def mst_under_limit(graph, limit):
    return tree_cost(graph, lambda w: w <= limit)


def mst_without_weight(graph, limit):
    return tree_cost(graph, lambda w: w != limit)


def classify_walk(graph, path):
    if (
        not path
        or path[0] not in graph
        or any(v not in graph[u] for u, v in zip(path, path[1:]))
    ):
        return False, False
    used = {frozenset((u, v)) for u, v in zip(path, path[1:])}
    euler = len(used) == len(path) - 1 and len(used) * 2 == sum(
        map(len, graph.values())
    )
    hamilton = len(path) == len(graph) == len(set(path))
    return euler, hamilton


def classify_cycle(graph, path):
    if not path or path[0] != path[-1]:
        return False, False
    euler, _ = classify_walk(graph, path)
    hamilton = (
        len(graph) >= 3
        and len(path) == len(graph) + 1
        and set(path[:-1]) == set(graph)
        and all(v in graph[u] for u, v in zip(path, path[1:]))
    )
    return euler, hamilton


funcs = dict(
    B01=unique_vertices,
    B02=set_operations,
    B03=vertex_frequency,
    B04=sort_edges,
    B05=simulate_stack_queue,
    B06=build_adj_list,
    B07=build_adj_matrix,
    XM1=mst_under_limit,
    XM2=mst_without_weight,
    XP1=classify_walk,
    XP2=classify_cycle,
)
