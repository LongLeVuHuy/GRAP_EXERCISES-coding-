from copy import deepcopy
from random import Random
import networkx as nx
import pytest
from backend import bank, judge
from backend.engine import inspect_code
from problems.trace import trace
from problems.foundations import updates, funcs
from backend.exams import mock, ROWS, grade


def test_combinations():
    draws = {tuple(mock(Random(i))) for i in range(512)}
    assert len(ROWS) == 5 and [row[2] for row in ROWS] == [2.5, 2.5, 2, 1.5, 1.5]
    assert len(draws) > 300
    for i, (_, _, _, pool) in enumerate(ROWS):
        assert {ids[i] for ids in draws} == set(pool)
    for ids in draws:
        assert [p in bank.practice for p in ids] == [True, True, False, False, False]
        assert bank.problems[ids[0]]["difficulty"] == "Dễ"
        assert bank.problems[ids[1]]["group"] == "Dijkstra"
        assert (
            ids[2].startswith("XM")
            and ids[3].startswith("XP")
            and ids[4].startswith("X5")
        )
        assert (
            grade(ids, [r[2] for r in ROWS], dict(zip(ids, [100, 100, 80, 60, 40])))[
                "total"
            ]
            == 8.1
        )


@pytest.mark.parametrize("pid", list(funcs))
def test_walk_and_oracles(pid):
    for case in bank.cases(pid):
        args = case["args"]
        original = deepcopy(args)
        val, after = bank.solve(pid, args)
        frames = trace(pid, args)
        assert len(frames) > 1 and args == original
        assert frames[-1]["result"] == repr(val) + "".join(
            f"\n{k} = {after[k]!r}" for k in updates.get(pid, [])
        )
        if pid in updates and args != after:
            assert bank.validate(pid, args, val, args)[0] == "WA"
        if "graph" not in args:
            continue
        graph = args["graph"]
        s = args.get("start")
        if pid.startswith(("T", "X3")):
            g = nx.Graph(graph)
            if pid == "T03":
                assert val == nx.is_connected(g)
            elif pid == "T04":
                g.remove_nodes_from(list(nx.isolates(g)))
                assert val == (
                    2 if not g or nx.is_eulerian(g) else int(nx.has_eulerian_path(g))
                )
            elif pid != "T05":
                if pid in ("T01", "X3B"):
                    order = list(nx.bfs_tree(g, s, sort_neighbors=sorted))
                else:
                    order = list(nx.dfs_preorder_nodes(g, s, sort_neighbors=sorted))
                assert val == (
                    (order, nx.is_simple_path(g, order) and len(order) == len(g))
                    if pid.startswith("X")
                    else order
                )
        elif pid == "D08":
            g = nx.DiGraph()
            g.add_nodes_from(graph)
            g.add_weighted_edges_from(
                (u, v, w) for u in graph for v, w in graph[u].items()
            )
            dist = nx.single_source_dijkstra_path_length(g, s)
            assert val[0] == {u: dist.get(u, float("inf")) for u in graph}
        elif pid.startswith("X4"):
            g = nx.Graph()
            g.add_nodes_from(graph)
            t = args["end"]
            for u in graph:
                for v, w in graph[u].items():
                    if w <= args["limit"] if pid == "X4F" else {u, v} != {s, t}:
                        g.add_edge(u, v, weight=w)
            assert val[0] == nx.single_source_dijkstra_path_length(g, s).get(
                t, float("inf")
            )
            for edges in val[1:]:
                if nx.is_connected(g):
                    assert sum(w for u, v, w in edges) == nx.minimum_spanning_tree(
                        g
                    ).size(weight="weight")
                else:
                    assert not edges
        elif pid.startswith("X5"):
            g = nx.DiGraph()
            g.add_nodes_from(graph)
            s, t = args["source"], args["sink"]
            for u in graph:
                for v, w in graph[u].items():
                    if pid == "X5B" and (u, v) == (s, t):
                        continue
                    g.add_edge(u, v, capacity=min(w, args.get("limit", w)))
            flow, side, edges = val
            assert s in side and t not in side
            assert (
                flow
                == nx.maximum_flow_value(g, s, t)
                == sum(g[u][v]["capacity"] for u, v in edges)
            )


def test_deque():
    code = "from collections import deque as Q\n" + bank.solution("T01").replace(
        "queue = [start]", "queue = [start]\n    Q(queue)"
    )
    assert judge.grade("T01", code, bank.cases("T01")[:1], {})["status"] == "AC"
    for line in [
        "from collections import Counter",
        "from collections import deque, namedtuple",
        "from .collections import deque",
        "import collections",
    ]:
        assert (
            inspect_code(
                line + "\n" + bank.solution("T01"), bank.problems["T01"]["template"]
            )[0]
            == "RV"
        )
    assert (
        inspect_code(
            "from collections import deque\n" + bank.solution("T02"),
            bank.problems["T02"]["template"],
        )[0]
        == "RV"
    )


def test_limits_and_ties():
    assert funcs["D03"]({2: 0, 0: 0, 1: 0}, set()) == 0
    assert funcs["D03"]({1: float("inf")}, set()) is None
    assert funcs["D08"]({3: {2: 1, 1: 1}, 1: {0: 0}, 2: {0: 0}, 0: {}}, 3)[1][0] == 1
    assert funcs["T05"]({1: [2], 2: [1]}, [1, 2, 1]) is False
    assert funcs["T05"]({1: []}, [1]) is True
    assert funcs["D01"]({1: {2: 0}, 2: {}}, [2, 1]) == float("inf")
    assert judge.parse("D03", "distance={1:float('inf')}\nvisited=set()")["distance"][
        1
    ] == float("inf")
    for text in ["distance={1:float(1)}", "distance={1:eval('1')}", "distance={1:-1}"]:
        with pytest.raises(ValueError):
            judge.parse("D03", text + "\nvisited=set()")
    with pytest.raises(ValueError):
        judge.parse("D07", "parent={1:2,2:1}\nstart=1\nend=2")
