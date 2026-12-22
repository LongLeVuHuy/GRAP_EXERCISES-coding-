from backend.judge import *
import pytest


@pytest.mark.parametrize("pid", [f"G{i:02}" for i in range(1, 17)])
def test_perfect(pid):
    r = grade(pid, bank.solution(pid), bank.cases(pid), {})
    assert r["score"] == 100, [x for x in r["results"] if x["status"] != "AC"][:1]


def test_rules():
    t = "def f(x): pass"
    assert inspect_code("import os\n" + t, t)[0] == "RV"
    assert inspect_code("def f(y):pass", t)[0] == "PE"
    assert inspect_code("def f(:", t)[0] == "CE"


@pytest.mark.parametrize(
    "pid,old,new",
    [
        ("G01", "if d[u] + w <", "if w and d[u] + w <"),
        ("G01", "return d[end], []", "return 999999, []"),
        ("G08", "(e[2], e[0], e[1])", "(e[2], e[1], e[0])"),
        ("G07", "(e[2], e[0], e[1])", "(e[2], e[1], e[0])"),
        ("G09", "if u < v", "if u != v"),
        ("G10", "component[x] = component[u]", "pass"),
        (
            "G11",
            "return sum(e[2] for e in edges), edges",
            "return sum(e[2] for e in edges), edges[::-1]",
        ),
        ("G12", "graph[u].copy()", "graph[u]"),
        ("G13", "sorted(residual[u])", "sorted(residual[u], reverse=True)"),
        ("G15", "residual[v][u] += delta", "pass"),
        ("G16", "residual[v][u] += delta", "pass"),
    ],
)
def test_wrong_sources(pid, old, new):
    code = bank.solution(pid)
    assert old in code
    r = grade(pid, code.replace(old, new), bank.cases(pid), {})
    assert r["score"] < 100 and len(r["results"]) == 50
