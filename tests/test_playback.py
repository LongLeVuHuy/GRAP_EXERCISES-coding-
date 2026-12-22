import pytest
from backend import bank, engine
from backend.playback import playback


def trace(code, pid="T01"):
    return playback(pid, code, bank.problems[pid]["examples"][0]["input"])


@pytest.mark.parametrize("pid", bank.practice)
def test_student_examples(pid):
    r = trace(bank.solution(pid), pid)
    assert r["status"] == "OK", r["message"]
    assert r["frames"] and not r["truncated"]
    assert "result" in r["frames"][-1]


def test_wrong_order_and_custom_names(monkeypatch):
    monkeypatch.setattr(bank, "solve", lambda *_: pytest.fail("reference called"))
    r = trace("""def bfs(graph, start):
    chemin = [start]
    for point in graph[start]:
        chemin.append(point)
    return chemin
""")
    frames = r["frames"]
    assert frames[-1]["result"] == "['A', 'C', 'B']"
    assert frames[-1]["groups"]["chemin"] == ["A", "C", "B"]
    assert any(
        f["groups"].get("chemin") == ["A", "C"] and f["scalars"]["point"] == "C"
        for f in frames
    )
    assert frames[0]["line"] == 2 and "chemin" not in frames[0]["variables"]


def test_partial_exception_and_timeout():
    code = "def bfs(graph, start):\n    seen={start}\n    "
    r = trace(code + "return graph['missing']")
    assert r["status"] == "RE" and "KeyError" in r["message"]
    assert any("Ngoại lệ" in f["text"] and f["line"] == 3 for f in r["frames"])
    r = trace(code + "while True:\n        start=start")
    assert r["status"] == "TLE" and r["truncated"]
    assert 0 < len(r["frames"]) <= 600


def test_mutation_custom_table_and_helper():
    r = trace("""def bfs(graph, start):
    def change(u):
        graph[u].clear()
    change(start)
    return False""")
    assert any("change" in f["text"] for f in r["frames"])
    last = r["frames"][-1]
    assert last["directed"] and not any(u == "A" for u, v, _, _ in last["edges"])
    assert any(v == "A" for u, v, _, _ in last["edges"])
    r = trace(
        """def dijkstra(graph, start):
    d, parent, seen = initialize_dijkstra(graph, start)
    dijkstra_step(graph, d, parent, seen)
    d['C']=99
    return d""",
        "D08",
    )
    assert r["frames"][-1]["tables"]["d"]["C"] == "99"
    assert any("hàm có sẵn" in f["text"] for f in r["frames"])


def test_guard_before_container(monkeypatch):
    monkeypatch.setattr(engine, "run", lambda *_a, **_kw: pytest.fail("must not run"))
    for code, status in [
        ("def bfs(", "CE"),
        ("import os\ndef bfs(graph,start): pass", "RV"),
    ]:
        r = trace(code)
        assert r["status"] == status and not r["frames"]
