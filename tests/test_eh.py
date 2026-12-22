from copy import deepcopy
from collections import Counter
from itertools import pairwise
import pytest
import networkx as nx
from problems import eh


@pytest.mark.parametrize("pid", eh.problems)
def test_suite_eh(pid):
    cases = eh.cases(pid)
    assert cases == eh.cases(pid)
    assert len(set(repr(c["args"]) for c in cases)) == 100
    assert Counter(c["group"] for c in cases) == {
        "Sample": 3,
        "Basic": 12,
        "Edge Cases": 20,
        "Hidden": 20,
        "Random": 25,
        "Regression": 10,
        "Stress": 10,
    }
    positive = 0
    for c in cases:
        a = c["args"]
        eh.check(pid, a)
        orig = deepcopy(a)
        ans = eh.funcs[pid](**a)
        assert orig == a
        assert eh.validate(pid, a, ans)[0] == "AC", c
        assert eh.validate(pid, a, None)[0] == "IT"
        assert eh.validate(pid, a, 1)[0] == "IT"
        positive += bool(ans)
        G = nx.Graph(a["graph"])
        if "path" in a:
            p = a["path"]
            if pid == "EH01":
                correct = (
                    bool(p)
                    and p[0] in G
                    and p[0] == p[-1]
                    and Counter(map(frozenset, pairwise(p)))
                    == Counter(map(frozenset, G.edges()))
                )
            elif pid == "EH02":
                correct = set(p) == set(G) and nx.is_simple_path(G, p)
            else:
                correct = (
                    len(G) >= 3
                    and len(p) == len(G) + 1
                    and p[0] == p[-1]
                    and set(p[:-1]) == set(G)
                    and nx.is_simple_path(G, p[:-1])
                    and G.has_edge(*p[-2:])
                )
            assert ans == correct
            assert eh.validate(pid, a, not ans)[0] == "WA"
        else:
            s = a["start"]
            if pid == "EH04":
                G.remove_nodes_from(list(nx.isolates(G)))
                exists = not G or (s in G and nx.has_eulerian_path(G, source=s))
                if ans:
                    assert Counter(map(frozenset, pairwise(ans))) == Counter(
                        map(frozenset, G.edges())
                    )
            else:
                exists = len(G) >= 3 and any(
                    len(trail) == len(G)
                    for t in G[s]
                    for trail in nx.all_simple_paths(G, s, t)
                )
                if ans:
                    assert (
                        ans[0] == ans[-1]
                        and nx.is_simple_path(G, ans[:-1])
                        and len(ans) == len(G) + 1
                        and G.has_edge(*ans[-2:])
                    )
            assert bool(ans) == exists
            assert eh.validate(pid, a, [s, s])[0] == "WA"
            assert (eh.validate(pid, a, [])[0] == "AC") == (not exists)
            if ans:
                assert ans[0] == s
    assert 40 <= positive <= 60


@pytest.mark.parametrize("pid", ["EH04", "EH05"])
def test_variable_paths(pid):
    args = dict(graph={0: [1, 2], 1: [0, 2], 2: [0, 1]}, start=0)
    for p in ([0, 1, 2, 0], [0, 2, 1, 0]):
        assert eh.validate(pid, args, p)[0] == "AC"
    for p in (
        [1, 0, 2, 1],
        [0, 1, 0, 1],
        [False, 1, 2, 0],
        [0, 2, 1],
        [],
        [0, 2, 3, 0],
    ):
        assert eh.validate(pid, args, p)[0] == "WA"
    assert eh.validate(pid, args, (0, 2, 1, 0))[0] == "IT"


@pytest.mark.parametrize("pid", eh.problems)
def test_custom_eh(pid):
    for n in range(1, 8):
        for connected in (True, False):
            a = eh.generate(
                pid,
                n,
                n=n,
                connected=connected,
                strings=True,
                directed=False,
                density=0.8,
            )
            eh.check(pid, a)
            assert eh.validate(pid, a, eh.funcs[pid](**a))[0] == "AC"
    with pytest.raises(ValueError):
        eh.check(
            pid, {"graph": {1: [2], 2: []}, ("path" if pid <= "EH03" else "start"): 1}
        )
