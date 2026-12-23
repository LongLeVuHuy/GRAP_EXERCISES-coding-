from collections import Counter
from copy import deepcopy
from itertools import product
import networkx as nx
import pytest
from backend import bank, judge
from backend.exams import ROWS, grade
from problems.trace import trace


@pytest.mark.parametrize("pid", bank.basics.problems)
def test_oracle_and_walk(pid):
    for c in bank.cases(pid):
        a = c["args"]
        before = deepcopy(a)
        v, after = bank.solve(pid, a)
        frames = trace(pid, a)
        assert (
            a == after == before
            and len(frames) >= 2
            and frames[-1]["result"] == repr(v)
        )
        if pid == "B01":
            assert v == sorted(set(a["vertices"]), key=a["vertices"].index)
        elif pid == "B02":
            x, y = map(set, (a["A"], a["B"]))
            assert v == tuple(map(sorted, [x | y, x & y, x - y, (x | y) - (x & y)]))
        elif pid == "B03":
            assert v == Counter(a["vertices"])
        elif pid == "B04":
            assert Counter(v) == Counter(a["edges"])
            keys = [(w, u, b) for u, b, w in v]
            assert keys == sorted(keys)
        elif pid == "B05":
            expected = []
            for i in [-1, 0]:
                data = []
                result = []
                for op in a["operations"]:
                    if len(op) == 2:
                        data.append(op[1])
                    else:
                        result.append(data.pop(i) if data else None)
                expected.append(result)
            assert v == tuple(expected)
        elif pid in ("B06", "B07"):
            nodes = a["vertices"]
            g = nx.Graph()
            g.add_nodes_from(nodes)
            g.add_edges_from(a["edges"])
            if pid == "B06":
                assert v == {u: sorted(g[u]) for u in nodes}
            else:
                assert v == [[int(g.has_edge(u, w)) for w in nodes] for u in nodes]
                assert len(set(map(id, v))) == len(nodes)
        elif pid.startswith("XM"):
            g = nx.Graph()
            g.add_nodes_from(a["graph"])
            for u, row in a["graph"].items():
                for b, w in row.items():
                    if w <= a["limit"] if pid == "XM1" else w != a["limit"]:
                        g.add_edge(u, b, weight=w)
            assert v == (
                nx.minimum_spanning_tree(g).size(weight="weight")
                if nx.is_connected(g)
                else -1
            )
        else:
            path = a["path"]
            g = nx.Graph(a["graph"])
            closed = bool(path and path[0] == path[-1])
            edges = Counter(frozenset(e) for e in zip(path, path[1:]))
            euler = bool(
                path and path[0] in g and edges == Counter(map(frozenset, g.edges))
            )
            ham = len(path) == len(g) and nx.is_simple_path(g, path)
            if pid == "XP2":
                euler = euler and closed
                ham = (
                    closed
                    and len(g) >= 3
                    and len(path) == len(g) + 1
                    and nx.is_simple_path(g, path[:-1])
                    and g.has_edge(path[-2], path[-1])
                )
            assert v == (euler, ham)


def test_weighting():
    draws = list(product(*(row[-1] for row in ROWS)))
    assert len(draws) == 1040
    for ids in draws:
        assert len(set(ids)) == 5 and [p in bank.practice for p in ids] == [
            True,
            True,
            False,
            False,
            False,
        ]
        assert [bank.problems[p]["difficulty"] for p in ids[2:]] == [
            "Trung bình",
            "Khá",
            "Khó",
        ]
    ids = draws[0]
    for i, row in enumerate(ROWS):
        assert (
            grade(ids, [r[2] for r in ROWS], {p: 100 * (p == ids[i]) for p in ids})[
                "total"
            ]
            == row[2]
        )


def test_special_rules():
    assert bank.funcs["B01"]([1, "1", 1]) == [1, "1"]
    assert bank.funcs["B05"]([("pop",)]) == ([None], [None])
    assert (
        judge.grade("B05", bank.problems["B05"]["template"], bank.cases("B05")[:1], {})[
            "status"
        ]
        == "RV"
    )
    with pytest.raises(ValueError):
        bank.check("B06", dict(vertices=[1, 2], edges=[(1, 2), (2, 1)]))
    with pytest.raises(ValueError):
        bank.check("B04", dict(edges=[("a", 2, 3)]))
    case = dict(bank.cases("B07")[0], args=dict(vertices=[1, 2], edges=[]))
    r = judge.grade(
        "B07", "def build_adj_matrix(vertices,edges): return [[0,0]]*2", [case], {}
    )
    assert r["status"] == "WA"
