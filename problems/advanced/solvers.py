"""Teacher functions. Only the explicitly listed prerequisites are sent to the runner."""

from problems.reference import (
    prim,
    kruskal,
    select_min_edge,
    merge_components,
    get_sorted_edges,
    edmonds_karp,
    build_residual_graph,
    find_augmenting_path,
    find_bottleneck,
    update_residual,
)


def is_spanning_tree(graph, edges):
    if len(edges) != len(graph) - 1:
        return False
    tree = {v: set() for v in graph}
    for u, v, w in edges:
        if u not in graph or v not in graph[u] or graph[u][v] != w or v in tree[u]:
            return False
        tree[u].add(v)
        tree[v].add(u)
    queue = [next(iter(graph))]
    visited = set(queue)
    for u in queue:
        for v in tree[u]:
            if v not in visited:
                visited.add(v)
                queue.append(v)
    return len(visited) == len(graph)


def is_minimum_spanning_tree(graph, edges):
    if not is_spanning_tree(graph, edges):
        return False
    minimum, _ = kruskal(graph)
    return sum(w for _, _, w in edges) == minimum


def mst_after_removal(graph, u, v):
    remaining = {x: row.copy() for x, row in graph.items()}
    del remaining[u][v]
    del remaining[v][u]
    cost, _ = prim(remaining, u)
    return cost


def residual_reachable(residual, source):
    seen = {source}
    queue = [source]
    for u in queue:
        for v, w in residual[u].items():
            if w > 0 and v not in seen:
                seen.add(v)
                queue.append(v)
    return seen


def cut_capacity(graph, S):
    total = 0
    for u in S:
        for v, c in graph[u].items():
            if v not in S:
                total += c
    return total


def min_cut(graph, source, sink):
    _, residual = edmonds_karp(graph, source, sink)
    S = residual_reachable(residual, source)
    T = set(graph) - S
    return S, T, cut_capacity(graph, S)


funcs = dict(
    MST01=is_spanning_tree,
    MST02=is_minimum_spanning_tree,
    MST03=mst_after_removal,
    MF01=residual_reachable,
    MF02=cut_capacity,
    MF03=min_cut,
)


def helpers(pid):
    return {
        "MST02": [is_spanning_tree, get_sorted_edges, merge_components, kruskal],
        "MST03": [select_min_edge, prim],
        "MF03": [
            build_residual_graph,
            find_augmenting_path,
            find_bottleneck,
            update_residual,
            edmonds_karp,
            residual_reachable,
            cut_capacity,
        ],
    }.get(pid, [])
