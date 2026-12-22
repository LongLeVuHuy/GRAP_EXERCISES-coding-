from backend.engine import *


def test_wire():
    x = {3: [(True, None, float("inf"))], "a": {1, 2}}
    assert unpack(pack(x)) == x


def test_box():
    code = "def f(x):\n if x==1: raise ValueError('abc')\n if x==2:\n  while True: pass\n return (x,)"
    r = list(run(code, "f", [{"x": i} for i in range(4)]))
    assert [a["status"] for a in r] == ["OK", "RE", "TLE", "OK"]
    assert r[1]["line"] == 2 and unpack(r[3]["value"]) == (3,)
