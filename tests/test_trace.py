"""Dry runs use snapshots of the reference workflow, not learner code."""

import json
from copy import deepcopy

import pytest
from problems.trace import trace

triangle = {1: [2, 3], 2: [1, 3], 3: [1, 2]}
weighted = {1: {2: -1, 3: 4}, 2: {1: -1, 3: 0}, 3: {1: 4, 2: 0}}
network = {1: {2: 3, 3: 1}, 2: {3: 3}, 3: {}}


@pytest.mark.parametrize(
    "pid,args,result",
    [
        ("EH01", dict(graph=triangle, path=[1, 2, 3, 1]), "True"),
        ("EH02", dict(graph=triangle, path=[1, 2, 2]), "False"),
        ("EH03", dict(graph=triangle, path=[1, 2, 3, 1]), "True"),
        ("EH04", dict(graph=triangle, start=1), "[1, 3, 2, 1]"),
        ("EH05", dict(graph=triangle, start=1), "[1, 2, 3, 1]"),
        ("MST01", dict(graph=weighted, edges=[(1, 2, -1), (1, 3, 4)]), "True"),
        ("MST02", dict(graph=weighted, edges=[(1, 2, -1), (1, 3, 4)]), "False"),
        ("MST03", dict(graph=weighted, u=1, v=2), "4."),
        ("MF01", dict(residual={1: {2: 0}, 2: {1: 1}}, source=1), "{1}"),
        ("MF02", dict(graph=network, S={1}), "4."),
        ("MF03", dict(graph=network, source=1, sink=3), "4."),
    ],
)
def test_walkthrough(pid, args, result):
    before = deepcopy(args)
    frames = trace(pid, args)
    assert result in frames[-1]["text"]
    assert args == before and json.loads(json.dumps(frames)) == frames
    if pid == "MF03":
        assert any("Đường tăng luồng" in f["text"] for f in frames)
        assert {color for node, color in frames[-1]["nodes"]} == {"S", "T"}
    if pid == "MST03":
        assert any(e[-1] == "removed" for e in frames[-1]["edges"])


def test_rewind():
    frames = trace("EH05", {"graph": {1: [2], 2: [1, 3], 3: [2]}, "start": 1})
    assert any("Quay lui" in f["text"] for f in frames)
    assert "[]" in frames[-1]["text"]
