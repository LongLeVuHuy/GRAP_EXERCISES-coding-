def is_euler_circuit(graph, path):
    if not path or path[0] != path[-1] or path[0] not in graph:
        return False
    unused = {frozenset((u, v)) for u in graph for v in graph[u]}
    for u, v in zip(path, path[1:]):
        edge = frozenset((u, v))
        if edge not in unused:
            return False
        unused.remove(edge)
    return not unused


def is_hamiltonian_path(graph, path):
    if len(path) != len(graph) or set(path) != set(graph):
        return False
    return all(v in graph[u] for u, v in zip(path, path[1:]))


def is_hamiltonian_cycle(graph, path):
    n = len(graph)
    if n < 3 or len(path) != n + 1 or path[0] != path[-1]:
        return False
    if set(path[:-1]) != set(graph):
        return False
    return all(v in graph[u] for u, v in zip(path, path[1:]))


def find_euler_path(graph, start):
    odd = [v for v in graph if len(graph[v]) % 2]
    if odd and (len(odd) != 2 or start not in odd):
        return []
    edges = sum(map(len, graph.values())) // 2
    todo = {v: graph[v][:] for v in graph}
    used = set()
    stack = [start]
    reverse = []
    while stack:
        u = stack[-1]
        if not todo[u]:
            reverse.append(stack.pop())
            continue
        v = todo[u].pop()
        edge = frozenset((u, v))
        if edge not in used:
            stack.append(v)
            used.add(edge)
    return reverse[::-1] if len(used) == edges else []


def find_hamiltonian_cycle(graph, start):
    path = [start]
    visited = {start}

    def search(u):
        if len(path) == len(graph):
            return start in graph[u]
        for v in graph[u]:
            if v in visited:
                continue
            path.append(v)
            visited.add(v)
            if search(v):
                return True
            visited.remove(v)
            path.pop()
        return False

    return path + [start] if len(graph) >= 3 and search(start) else []
