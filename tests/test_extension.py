from collections import Counter
from backend import bank, judge
import pytest
from backend.engine import inspect_code
from copy import deepcopy


@pytest.mark.parametrize("pid", list(bank.providers))
def test_integrated(pid):
    suite = bank.cases(pid)
    assert len(suite) == 100
    assert Counter(c["group"] for c in suite) == dict(
        Sample=3,
        Basic=12,
        **{"Edge Cases": 20},
        Hidden=20,
        Random=25,
        Regression=10,
        Stress=10
    )
    assert len(set(c["id"] for c in suite)) == 100
    for c in suite:
        bank.check(pid, c["args"])
    r = judge.grade(pid, bank.solution(pid), suite, {})
    assert r["score"] == 100 and r["passed"] == 100, (
        pid,
        r.get("message"),
        [x for x in r["results"] if x["status"] != "AC"][:1],
    )
    assert sum(g[3] for g in r["groups"].values()) == 100
    for d in r["results"]:
        if d["group"] == "Hidden":
            assert (
                not {
                    "input",
                    "seed",
                    "actual",
                    "expected",
                    "base",
                    "message",
                    "purpose",
                }
                & d.keys()
            )
    assert [c["id"] for c in suite] == [d["id"] for d in r["results"]]


@pytest.mark.parametrize("pid", list(bank.providers))
def test_sandbox_failures(pid):
    template = bank.problems[pid]["template"]
    suite = bank.cases(pid)[:1]
    assert inspect_code("import math\n" + template, template)[0] == "RV"
    for op in ('open("data")', "print(42)", "input()", '__import__("sys")'):
        assert inspect_code(template.replace("pass", op), template)[0] == "RV"
    arg = next(iter(suite[0]["args"]))
    for stmt, status in [
        (arg + ".clear()", "WA" if pid == "D04" else "IM"),
        ('return "wrong"', "WA" if pid in ("D03", "D06") else "IT"),
        ("pass", "IT"),
        ('raise ValueError("x")', "RE"),
        ("while True: pass", "TLE"),
        ("f()", "RE"),
    ]:
        if pid in ("D04", "D05", "D06") and stmt in ('return "wrong"', "pass"):
            status = "WA"
        if pid == "B05":
            stmt = "from collections import deque\n    queue=deque()\n    " + stmt
        code = template.replace("pass", stmt) + "\ndef f():\n    f()\n"
        r = judge.grade(pid, code, suite, {})
        assert r["status"] == status, (pid, stmt, r["status"])
        if status == "RE":
            assert r["results"][0]["line"]


@pytest.mark.parametrize(
    "pid,old,new",
    [
        ("EH01", "zip(path, path[1:])", "zip(path, path[1:-1])"),
        ("EH01", "if not path or", "if not path and"),
        ("EH01", "frozenset((u, v))", "(u, v)"),
        ("EH02", "len(graph)", "sum(map(len,graph.values()))//2+1"),
        ("EH03", "zip(path, path[1:])", "zip(path, path[1:-1])"),
        ("EH05", "visited.remove(v)", "return False"),
        ("MST01", "return len(visited)==len(graph)", "return True"),
        (
            "MST02",
            "return sum((w for _,_,w in edges))==minimum",
            "return edges==kruskal(graph)[1]",
        ),
        (
            "MST03",
            "remaining={x:row.copy() for x,row in graph.items()}",
            "remaining=graph.copy()",
        ),
        ("MF01", "w>0", "w>=0"),
        ("MF02", "if v not in S:", "if v in S:"),
        ("MF03", "cut_capacity(graph,S)", "cut_capacity(residual,S)"),
    ],
)
def test_mutants(pid, old, new):
    import ast

    source = ast.unparse(ast.parse(bank.solution(pid)))
    # Compare tokens without whitespace differences from formatter.
    import re

    pattern = r"\s*".join(re.escape(c) for c in old if not c.isspace())
    altered, n = re.subn(pattern, lambda m: new, source)
    assert n
    if pid == "MF02":
        altered = bank.problems[pid]["template"].replace(
            "pass",
            "return sum(w for u in graph if u not in S for v,w in graph[u].items() if v in S)",
        )
    r = judge.grade(pid, altered, bank.cases(pid), {})
    assert r["score"] < 100 and len(r["results"]) == 100, (
        pid,
        r["status"],
        r.get("message"),
    )
