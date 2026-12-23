import ast, json, subprocess, threading, uuid, os
from dotenv import load_dotenv
from runner.wire import pack, unpack

load_dotenv()
TIME = float(os.getenv("TIME_LIMIT", 1))
MEM = int(os.getenv("MEMORY_MB", 128))
SIZE = int(os.getenv("OUTPUT_LIMIT", 65536))


def inspect_code(code, template, imports=False):
    if len(code.encode()) > int(os.getenv("CODE_LIMIT", 65536)):
        return ("RV", "Vượt giới hạn code", 1)
    try:
        tree = ast.parse(code)
        compile(tree, "submission.py", "exec")
    except SyntaxError as e:
        return ("CE", e.msg, e.lineno)
    except Exception as e:
        return ("CE", str(e), 1)
    target = ast.parse(template).body[0]

    def deque_import(node):
        return (
            target.name in ("bfs", "simulate_stack_queue")
            and isinstance(node, ast.ImportFrom)
            and node.module == "collections"
            and node.level == 0
            and len(node.names) == 1
            and node.names[0].name == "deque"
        )

    if any(
        not isinstance(item, ast.FunctionDef) and not deque_import(item)
        for item in tree.body
    ):
        return (
            "RV",
            "Chỉ nộp định nghĩa hàm, không import hoặc gọi hàm ở cấp tệp.",
            next(
                item.lineno
                for item in tree.body
                if not isinstance(item, ast.FunctionDef) and not deque_import(item)
            ),
        )
    found = False
    for node in ast.walk(tree):
        if deque_import(node):
            continue
        if (
            isinstance(node, ast.FunctionDef)
            and node in tree.body
            and node.name == target.name
        ):
            a = node.args
            if (
                a.vararg
                or a.kwarg
                or a.kwonlyargs
                or a.posonlyargs
                or a.defaults
                or [i.arg for i in a.args] != [i.arg for i in target.args.args]
            ):
                return ("PE", "Kiểm tra tên và thứ tự tham số", node.lineno)
            found = True
        if (
            isinstance(node, (ast.Import, ast.ImportFrom, ast.ClassDef))
            or isinstance(node, ast.Attribute)
            and node.attr.startswith("_")
            or isinstance(node, ast.FunctionDef)
            and node.decorator_list
            or isinstance(node, ast.Name)
            and node.id
            in (
                [
                    "input",
                    "print",
                    "exec",
                    "eval",
                    "open",
                    "compile",
                    "globals",
                    "locals",
                    "vars",
                    "breakpoint",
                    "getattr",
                    "setattr",
                    "delattr",
                    "__builtins__",
                    "__import__",
                ]
            )
        ):
            return ("RV", "Thao tác bị cấm trong chế độ luyện thi", node.lineno)
    if not found:
        return ("PE", "Thiếu hàm " + target.name, 1)


def run(code, name, cases, provided="", *, tracing=False):
    tag = "gj-" + uuid.uuid4().hex
    cmd = [
        "docker",
        "run",
        "--rm",
        "-i",
        "--name",
        tag,
        "--network=none",
        "--read-only",
        "--user=65534:65534",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--cpus=1",
        f"--memory={MEM}m",
        f"--memory-swap={MEM}m",
        "--pids-limit=2",
        "--log-driver=none",
        "graphjudge:2",
    ]
    p = subprocess.Popen(cmd, stdin=-1, stdout=-1, stderr=-3)

    def kill():
        p.kill()
        subprocess.run(["docker", "rm", "-f", tag], capture_output=True, timeout=10)

    timer = threading.Timer(20 + len(cases) * (TIME + 0.25), kill)
    timer.start()
    try:

        def send(x):
            p.stdin.write(json.dumps(x).encode() + b"\n")
            p.stdin.flush()

        send([code, name, TIME, (MEM - 16) * 1048576, SIZE, provided, tracing])
        for args in cases:
            send(pack(args))
            r = json.loads(p.stdout.readline((5 if tracing else 1) * SIZE + 1024))
            if r["status"] not in ["OK", "RE", "MLE", "TLE", "OLE"]:
                raise ValueError()
            yield r
        p.stdin.close()
        if p.wait(timeout=5):
            raise RuntimeError("Docker")
    finally:
        timer.cancel()
        if p.poll() is None:
            kill()
        p.stdout.close()
