from backend import bank as b
import pytest
import networkx as nx
from itertools import combinations


@pytest.mark.parametrize("p", [p for p in b.problems if p.startswith("G")])
def test_suite(p):
    cases = b.cases(p)
    assert len(set(repr(c["args"]) for c in cases)) == 50
    for c in cases:
        a = c["args"]
        b.check(p, a)
        v, t = b.solve(p, a)
        assert b.validate(p, a, v, t, False)[0] == "AC"
        assert b.validate(p, a, False if type(v) != bool else 0, t, False)[0] == "WA"
        if p in ("G10", "G15"):
            if t != a:
                assert b.validate(p, a, v, a, False)[0] != "AC"
        else:
            assert b.validate(p, a, v, {}, False)[0] == "IM"
        if p == "G12":
            assert b.validate(p, a, v, t, True)[0] == "WA"
        g = next(iter(a.values()))
        if p == "G05":
            G = nx.DiGraph()
            G.add_nodes_from(g)
            G.add_weighted_edges_from((i, j, w) for i in g for j, w in g[i].items())
            d = nx.floyd_warshall(G)
            assert v == [[d[i][j] for j in sorted(g)] for i in sorted(g)]
        if p in ("G08", "G11"):
            assert (
                v[0]
                == b.reference.kruskal(g)[0]
                == b.reference.prim(g, next(iter(g)))[0]
            )
            if len(g) <= 5:
                edges = b.reference.get_sorted_edges(g)

                def tree(es):
                    G = nx.Graph()
                    G.add_nodes_from(g)
                    G.add_weighted_edges_from(es)
                    return nx.is_tree(G)

                assert v[0] == min(
                    (
                        sum(w for _, _, w in es)
                        for es in combinations(edges, len(g) - 1)
                        if tree(es)
                    ),
                    default=float("inf"),
                )
        if p == "G16":
            s, z = a["source"], a["sink"]
            assert v[0] == min(
                sum(w for i in cut for j, w in g[i].items() if j not in cut)
                for r in range(1, len(g))
                for cut in combinations(g, r)
                if s in cut and z not in cut
            )


def test_variants():
    a = dict(graph={1: {2: 0, 3: 1}, 2: {3: 1}, 3: {}}, start=1, end=3)
    for v in ((1, [1, 3]), (1, [1, 2, 3])):
        assert b.validate("G01", a, v, a, False)[0] == "AC"
    for v in ((1, [1, 2]), (2, [1, 3]), [1, [1, 3]], (1, [1, 2, 1, 3]), (1, [True, 3])):
        assert b.validate("G01", a, v, a, False)[0] == "WA"


def test_known_mistakes():
    # Wrong programs use greedy direct path, break ties in reverse,
    # duplicate both orientations, forget reverse residual, or skip zero edges.
    a = b.cases("G01")[24]["args"]
    assert b.validate("G01", a, (5, [a["start"], a["end"]]), a)[0] == "WA"
    a = b.cases("G01")[21]["args"]
    assert b.validate("G01", a, (10**18, []), a)[0] == "WA"
    a = b.cases("G08")[20]["args"]
    assert b.validate("G08", a, (float("inf"), []), a)[0] == "WA"
    a = b.cases("G07")[2]["args"]
    assert b.validate("G07", a, ("A", "C", 1), a)[0] == "WA"
    a = b.cases("G09")[0]["args"]
    assert b.validate("G09", a, [("A", "B", 5), ("B", "A", 5)], a)[0] == "WA"
    a = b.cases("G11")[2]["args"]
    assert (
        b.validate("G11", a, (4, [("A", "C", 1), ("A", "B", 1), ("B", "D", 2)]), a)[0]
        == "WA"
    )
    a = b.cases("G13")[2]["args"]
    assert b.validate("G13", a, ["A", "C", "D"], a)[0] == "WA"
    a = b.cases("G15")[0]["args"]
    _, t = b.solve("G15", a)
    t["residual"]["B"]["A"] = 0
    assert b.validate("G15", a, None, t)[0] == "WA"
    a = b.cases("G16")[31]["args"]
    flow, r = b.solve("G16", a)[0]
    assert flow == 2
    assert b.validate("G16", a, (1, r), a)[0] == "WA"


@pytest.mark.parametrize("p", [p for p in b.problems if p.startswith("G")])
def test_random(p):
    for seed in range(100):
        a = b.generate(p, seed)
        assert a == b.generate(p, seed)
        b.check(p, a)
        v, t = b.solve(p, a)
        assert b.validate(p, a, v, t)[0] == "AC"
    for c in b.cases(p):
        assert c["id"].startswith(p)


def test_start_position_varies():
    for p in ("G01", "G10", "G16"):
        args = [c["args"] for c in b.cases(p)]
        assert (
            len(
                {
                    list(next(iter(a.values()))).index(list(a.values())[1])
                    for a in args
                    if len(next(iter(a.values()))) == 10
                }
            )
            >= 3
        )
