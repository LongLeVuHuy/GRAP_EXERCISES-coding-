import builtins
from collections import deque
from types import SimpleNamespace


def only_deque(module, globals=None, locals=None, fromlist=(), level=0):
    if module == "collections" and fromlist == ("deque",) and level == 0:
        return SimpleNamespace(deque=deque)
    raise ImportError(module)


import os, resource, sys, time, json, signal, traceback
from wire import pack, unpack
from recording import Recording

code, name, limit, memory, size, provided, *options = json.loads(input())
tracing = bool(options and options[0])
helpers = compile(provided, "provided.py", "exec")
SAFE = """abs all any ascii bin bool bytes callable chr dict divmod enumerate filter float format frozenset hash hex id int isinstance issubclass iter len list map max min next oct ord pow range repr reversed round set slice sorted str sum tuple type zip Exception RuntimeError RecursionError OverflowError ValueError KeyError IndexError AttributeError AssertionError LookupError MemoryError NotImplementedError StopIteration TypeError ZeroDivisionError ArithmeticError""".split()
allowed = {key: getattr(builtins, key) for key in SAFE}
program = compile(code, "submission.py", "exec")


def child(fd, out, args):
    os.close(0)
    os.dup2(out, 1)
    os.dup2(out, 2)
    resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
    resource.setrlimit(resource.RLIMIT_FSIZE, (size, size))
    signal.signal(signal.SIGXFSZ, signal.SIG_DFL)
    try:
        ns = {"__name__": "submission", "__builtins__": allowed.copy()}
        if name in ("bfs", "simulate_stack_queue"):
            ns["__builtins__"]["__import__"] = only_deque
        exec(helpers, ns)
        exec(program, ns)
        a = next(iter(args.values()))
        original = list(a.values()) if isinstance(a, dict) else []
        ids = {id(v) for v in original}
        if tracing:
            recorder = Recording(log, size)
            sys.settrace(recorder.record)
        try:
            val = ns[name](*args.values())
        finally:
            if tracing:
                sys.settrace(None)
        alias = isinstance(val, dict) and any(id(v) in ids for v in val.values())
        if name == "build_adj_matrix" and type(val) == list:
            alias = len({id(row) for row in val}) != len(val)
        data = json.dumps(
            dict(status="OK", value=pack(val), after=pack(args), alias=alias)
        )
    except MemoryError:
        data = '{"status":"MLE"}'
    except BaseException as e:
        lines = [
            f.lineno
            for f in traceback.extract_tb(e.__traceback__)
            if f.filename == "submission.py"
        ]
        data = json.dumps(
            dict(
                status="RE",
                message=traceback.format_exc()[-4000:],
                line=lines[-1] if lines else None,
            )
        )
    os.write(fd, data.encode())


def timeout(*_):
    raise TimeoutError


signal.signal(signal.SIGALRM, timeout)
for line in sys.stdin:
    args = unpack(json.loads(line))
    fd, out = os.memfd_create("result"), os.memfd_create("output")
    if tracing:
        log = os.memfd_create("trace")
    start = time.monotonic()
    pid = os.fork()
    if not pid:
        try:
            child(fd, out, args)
        finally:
            os._exit(0)
    try:
        signal.setitimer(signal.ITIMER_REAL, limit)
        _, status, usage = os.wait4(pid, 0)
        signal.setitimer(signal.ITIMER_REAL, 0)
        if (
            os.fstat(out).st_size + os.fstat(fd).st_size >= size
            or status == signal.SIGXFSZ
        ):
            r = dict(status="OLE")
        elif status == 9:
            r = dict(status="MLE")
        else:
            try:
                r = json.loads(os.pread(fd, size, 0))
            except Exception:
                r = dict(status="RE", message="Tiến trình dừng trước khi trả kết quả")
    except TimeoutError:
        os.kill(pid, 9)
        _, _, usage = os.wait4(pid, 0)
        r = dict(status="TLE")
    if tracing:
        data = os.pread(log, size, 0)
        os.close(log)
        r["events"] = [json.loads(x) for x in data.splitlines() if x]
    os.close(fd)
    os.close(out)
    print(
        json.dumps(
            dict(r, ms=round((time.monotonic() - start) * 1000, 2), kb=usage.ru_maxrss)
        )
    )
