import os, time, tempfile
from fastapi.testclient import TestClient
import pytest
from backend import db, bank, judge


@pytest.fixture
def client(tmp_path):
    from backend import api

    old = db.engine
    db.engine = db.create_engine("sqlite:///" + str(tmp_path / "test.db"))
    db.meta.create_all(db.engine)
    with TestClient(api.app) as client:
        yield client
    db.engine.dispose()
    db.engine = old


def wait_for(f):
    for i in range(200):
        x = f()
        if x:
            return x
        time.sleep(0.1)
    raise TimeoutError()


def test_exam_clock(client):
    e = client.post("/api/exams", json=dict(ids=["G08"], count=1, minutes=30)).json()
    assert (
        client.post(
            "/api/problems/G08/trace", json={"code": "", "input": ""}
        ).status_code
        == 403
    )
    assert client.post("/api/problems/G08/solution").status_code == 403
    assert client.post("/api/problems/G08/submit", json={"code": ""}).status_code == 403
    assert "hints" not in client.get("/api/problems/G08").json()
    assert (
        client.put("/api/drafts/G08?scope=practice", json={"code": "x"}).status_code
        == 409
    )
    db.save("settings", "G08", {"imports": True})
    k = client.post(
        "/api/problems/G08/run", json={"code": "import math\n" + bank.solution("G08")}
    ).json()
    assert (
        wait_for(lambda: client.get("/api/jobs/" + k).json().get("result"))["status"]
        == "RV"
    )
    client.put("/api/drafts/G08?scope=" + e["id"], json={"code": bank.solution("G08")})
    e["end"] = time.time() - 0.1
    db.save("exams", e["id"], e)
    wait_for(lambda: db.get("exams", e["id"])["state"] == "finished")
    assert client.get("/api/submissions").json()[0]["score"] == 100
    assert client.get("/api/drafts/G08").json()["code"] != bank.solution("G08")


def test_stress(client):
    k = client.post(
        "/api/problems/G01/stress-test",
        json={"code": bank.problems["G01"]["template"], "count": 100},
    ).json()
    r = wait_for(lambda: client.get("/api/jobs/" + k).json().get("result"))
    assert r["failed"] == 100 and "small" in r["results"][0]
    assert not client.get("/api/dashboard").json()["history"]
    assert (
        client.get("/api/submissions/" + r["id"] + "/results").json()[0]["seed"] != None
    )
    assert client.get("/api/dashboard").json()["stress"][0]["id"] == r["id"]


def test_literals(client):
    for p in bank.problems:
        for c in bank.cases(p):
            assert judge.parse(p, judge.show(c["args"])) == c["args"]
    for x in ['graph=__import__("os")', "graph={1:{},1:{}}\nstart=1\nend=1"]:
        assert (
            client.post(
                "/api/problems/G01/preview", json={"code": "", "input": x}
            ).status_code
            == 422
        )


def test_independence():
    code = "def record(cache=[]):\n cache.append(1)\n return len(cache)\ndef dijkstra_shortest_path(graph,start,end):\n graph.clear()\n return record()"
    r = judge.grade("G01", code, bank.cases("G01")[:3], {})
    assert all(d["status"] == "IM" and d["actual"] == "1" for d in r["results"])


def test_limits():
    from backend.engine import run

    r = list(
        run(
            "def f(x):\n return 'a'*x",
            "f",
            [dict(x=90000), dict(x=200000000), dict(x=3)],
        )
    )
    assert [x["status"] for x in r] == ["OLE", "MLE", "OK"]


def test_labels():
    d = judge.grade(
        "G01", bank.problems["G01"]["template"], [bank.cases("G01")[24]], {}
    )["results"][0]
    assert "Cạnh trọng số 0" in d["tags"]


def test_stress_large():
    cases = [
        dict(
            args=bank.generate("G02", i),
            name="test",
            purpose="test",
            group="Random",
            seed=i,
        )
        for i in range(1000)
    ]
    assert judge.grade("G02", bank.solution("G02"), cases, {})["passed"] == 1000
