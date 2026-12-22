"""Independent NetworkX and exhaustive checks of the six advanced tasks."""

from itertools import combinations
import pytest
import networkx as nx
from problems import advanced as a


def tree_weight(g):
    n = len(g)
    if not nx.is_connected(g):
        return float("inf")
    if n <= 5:

        def tree(es):
            t = nx.Graph()
            t.add_nodes_from(g)
            t.add_weighted_edges_from(es)
            return nx.is_tree(t)

        choices = combinations(g.edges(data="weight"), n - 1)
        return min(sum(w for u, v, w in es) for es in choices if tree(es))
    return int(nx.minimum_spanning_tree(g).size(weight="weight"))


def oracle(pid, args):
    g = nx.Graph() if pid.startswith("MST") else nx.DiGraph()
    graph = next(iter(args.values()))
    g.add_nodes_from(graph)
    g.add_weighted_edges_from((u, v, w) for u in graph for v, w in graph[u].items())
    if pid == "MST03":
        g.remove_edge(args["u"], args["v"])
        return tree_weight(g)
    if pid.startswith("MST"):
        h = nx.Graph()
        h.add_nodes_from(graph)
        es = args["edges"]
        h.add_weighted_edges_from(es)
        valid = (
            len(es) == len(graph) - 1
            and nx.is_tree(h)
            and all(g.has_edge(u, v) and g[u][v]["weight"] == w for u, v, w in es)
        )
        return valid and (pid == "MST01" or h.size(weight="weight") == tree_weight(g))
    if pid == "MF01":
        g.remove_edges_from([(u, v) for u, v, w in g.edges(data="weight") if not w])
        return nx.descendants(g, args["source"]) | {args["source"]}
    if pid == "MF02":
        return sum(
            w for _, v, w in g.out_edges(args["S"], data="weight") if v not in args["S"]
        )
    return nx.minimum_cut_value(g, args["source"], args["sink"], capacity="weight")


@pytest.mark.parametrize("pid", a.funcs)
def test_advanced(pid):
    cases = a.cases(pid)
    assert len(cases) == len(set(repr(c["args"]) for c in cases)) == 100
    assert cases == a.cases(pid)
    values = []
    for c in cases:
        args = c["args"]
        a.check(pid, args)
        result = a.funcs[pid](**args)
        values.append(result)
        assert a.validate(pid, args, result)[0] == "AC"
        assert a.validate(pid, args, None)[0] == "IT"
        assert (result[2] if pid == "MF03" else result) == oracle(pid, args)
        for bad in [0, False, True, [], ()]:
            if type(bad) != type(result) or result != bad:
                assert a.validate(pid, args, bad)[0] != "AC"
    if pid in ("MST01", "MST02"):
        assert 40 <= sum(values) <= 60


def test_cut_contract():
    args = dict(graph={1: {2: 5}, 2: {3: 5}, 3: {}}, source=1, sink=3)
    for val in [({1}, {2, 3}, 5), ({1, 2}, {3}, 5)]:
        assert a.validate("MF03", args, val)[0] == "AC"
    for val in [
        ({1}, {2, 3}, 0),
        ({1, 2}, {2, 3}, 5),
        ({1}, {3}, 5),
        ({1}, {2, 3, 4}, 5),
        ({3}, {1, 2}, 5),
        ({True}, {2, 3}, 5),
        ({1}, {2, 3}, True),
        [{1}, {2, 3}, 5],
    ]:
        assert a.validate("MF03", args, val)[0] != "AC"


def test_mutations():
    def detected(pid, mutant):
        return any(
            a.validate(pid, c["args"], mutant(**c["args"]))[0] != "AC"
            for c in a.cases(pid)
        )

    from problems.reference import kruskal, edmonds_karp
    from problems.advanced.solvers import cut_capacity, residual_reachable

    assert detected("MST01", lambda graph, edges: len(edges) == len(graph) - 1)
    assert detected("MST02", lambda graph, edges: edges == kruskal(graph)[1])
    assert detected(
        "MF01",
        lambda residual, source: residual_reachable(
            {u: {v: w + 1 for v, w in row.items()} for u, row in residual.items()},
            source,
        ),
    )
    assert detected("MF02", lambda graph, S: cut_capacity(graph, set(graph) - S))

    def wrong_cut(graph, source, sink):
        _, r = edmonds_karp(graph, source, sink)
        S = residual_reachable(r, source)
        return S, set(graph) - S, cut_capacity(r, S)

    assert detected("MF03", wrong_cut)
