from copy import deepcopy
import json
import pytest
from backend import bank
from problems.trace import trace


@pytest.mark.parametrize("pid", [f"G{i:02}" for i in range(1, 17)])
def test_all_walkthroughs(pid):
    for case in bank.cases(pid):
        args = case["args"]
        before = deepcopy(args)
        frames = trace(pid, args)
        expected, after = bank.solve(pid, before)
        assert args == before
        assert len(frames) >= 2
        assert frames[-1]["result"] == repr(expected)
        assert json.dumps(frames, allow_nan=False)
        if pid == "G10":
            assert frames[-1]["values"] == {
                str(k): str(v) for k, v in after["component"].items()
            }
        if pid in ("G12", "G15", "G16"):
            graph = (
                after["residual"]
                if pid == "G15"
                else expected[1] if pid == "G16" else expected
            )
            assert {(u, v): w for u, v, w, _ in frames[-1]["edges"]} == {
                (str(u), str(v)): str(w) for u in graph for v, w in graph[u].items()
            }
        for f in frames:
            labels = {v for v, _ in f["nodes"]}
            assert all(u in labels and v in labels for u, v, *_ in f["edges"])


def test_distances_are_snapshots():
    frames = trace(
        "G01", dict(graph={0: {1: 9, 2: 0}, 1: {}, 2: {1: 2}}, start=0, end=1)
    )
    assert frames[0]["values"]["1"] == "∞"
    assert any(f["values"]["1"] == "9" for f in frames)
    assert frames[-1]["values"]["1"] == "2"
    assert frames[-1]["result"] == "(2, [0, 2, 1])"
