import math


def pack(x):
    t = type(x)
    if t is dict:
        return ["dict", [[pack(k), pack(v)] for k, v in x.items()]]
    if t in (list, set, tuple):
        return [t.__name__, list(map(pack, x))]
    if t is float and not math.isfinite(x):
        return ["float", str(x)]
    if t in (str, float, int, bool, type(None)):
        return x
    raise TypeError(f"Kiểu không hỗ trợ: {t.__name__}")


def unpack(x):
    if type(x) != list:
        return x
    t, v = x
    if t == "dict":
        return {unpack(k): unpack(a) for k, a in v}
    if t == "float":
        return float(v)
    return {"tuple": tuple, "list": list, "set": set}[t](map(unpack, v))
