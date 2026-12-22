"""First-time setup and incremental updates for the Windows launcher."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / ".venv" / "graphjudge-state.json"
IMAGE = "graphjudge:2"
DOCKER_URL = "https://docs.docker.com/desktop/setup/install/windows-install/"
NODE_URL = "https://nodejs.org/"
PROGRAM_FILES = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
LOCAL = Path(os.environ.get("LOCALAPPDATA", Path.home()))


def fingerprint(*patterns):
    digest = hashlib.sha256()
    for pattern in patterns:
        for file in sorted(ROOT.glob(pattern)):
            if file.is_file():
                digest.update(file.relative_to(ROOT).as_posix().encode())
                digest.update(file.read_bytes())
    return digest.hexdigest()


def command(*args):
    subprocess.run(args, check=True)


def probe(*args, timeout=8):
    try:
        result = subprocess.run(args, capture_output=True, timeout=timeout)
        return (
            result.stdout.decode(errors="replace").strip()
            if not result.returncode
            else ""
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""


def install(package, name, link):
    winget = shutil.which("winget")
    if (
        winget
        and input(f"Chưa tìm thấy {name}. Cài bằng WinGet? [Y/N] ").strip().lower()
        == "y"
    ):
        subprocess.run(
            [winget, "install", "--exact", "--id", package, "--source", "winget"]
        )
    else:
        print(f"Tải {name} tại {link}")


def tool(name, *folders):
    found = shutil.which(name)
    if found:
        return found
    for directory in folders:
        path = directory / name
        if path.is_file():
            os.environ["PATH"] = (
                str(directory) + os.pathsep + os.environ.get("PATH", "")
            )
            return str(path)


def node():
    for attempt in range(2):
        npm = tool("npm.cmd", PROGRAM_FILES / "nodejs", LOCAL / "Programs" / "nodejs")
        if (
            npm
            and probe("node", "-p", "Number(process.versions.node.split('.')[0]) >= 20")
            == "true"
        ):
            return npm
        if not attempt:
            install("OpenJS.NodeJS.LTS", "Node.js LTS", NODE_URL)
    raise RuntimeError(f"Hãy cài Node.js LTS từ {NODE_URL} và bấm lại start.bat.")


def linux_ready(docker):
    return probe(docker, "info", "--format", "{{.OSType}}", timeout=5) == "linux"


def docker_engine():
    paths = [
        PROGRAM_FILES / "Docker" / "Docker",
        LOCAL / "Programs" / "DockerDesktop",
        LOCAL / "Docker" / "Docker",
    ]
    folders = [path / "resources" / "bin" for path in paths]
    docker = tool("docker.exe", *folders)
    if not docker:
        install("Docker.DockerDesktop", "Docker Desktop", DOCKER_URL)
        docker = tool("docker.exe", *folders)
    if not docker:
        return None
    if linux_ready(docker):
        return docker
    print(
        "Đang mở Docker Desktop. Nếu đây là lần đầu, hãy hoàn tất hướng dẫn của Docker trong cửa sổ ứng dụng.",
        flush=True,
    )
    desktop = next(
        (
            path / "Docker Desktop.exe"
            for path in paths
            if (path / "Docker Desktop.exe").is_file()
        ),
        None,
    )
    if desktop:
        subprocess.Popen(
            [str(desktop)],
            creationflags=subprocess.CREATE_NO_WINDOW,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        try:
            subprocess.run([docker, "desktop", "start"], timeout=90, check=True)
        except (OSError, subprocess.SubprocessError):
            return None
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        if linux_ready(docker):
            return docker
        time.sleep(2)
    return None


def prepare(force=False):
    os.chdir(ROOT)
    cache = {}
    if not force and STATE.exists():
        try:
            cache = json.loads(STATE.read_text("utf8"))
        except ValueError:
            pass

    def done(key, signature):
        cache[key] = signature
        STATE.write_text(json.dumps(cache), "utf8")

    requirements = fingerprint("requirements.txt")
    if cache.get("python") != requirements:
        print("Đang chuẩn bị thư viện Python…", flush=True)
        command(
            sys.executable,
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "-r",
            "requirements.txt",
        )
        done("python", requirements)

    packages = fingerprint("package*.json")
    ui = fingerprint(
        "frontend/**/*",
        "index.html",
        "tsconfig.json",
        "vite.config.ts",
        "scripts/copy.cjs",
        "package*.json",
    )
    if cache.get("ui") != ui or not all(
        Path(p).is_file() for p in ("dist/index.html", "dist/vs/loader.js")
    ):
        npm = node()
        print("Đang chuẩn bị giao diện…", flush=True)
        if (
            cache.get("packages") != packages
            or not Path("node_modules/.bin/vite.cmd").exists()
        ):
            command(npm, "ci", "--no-audit", "--no-fund")
            done("packages", packages)
        command(npm, "run", "build")
        done("ui", ui)

    docker = docker_engine()
    if not docker:
        print("Chưa kết nối được Docker Linux. Bạn vẫn có thể đọc đề và mô phỏng.")
        print("Để chấm bài, mở Docker Desktop rồi chạy lại start.bat.", DOCKER_URL)
        if force:
            raise RuntimeError("Thiếu Docker Engine.")
        return
    runner = fingerprint("runner/*.py", "runner/Dockerfile")
    if cache.get("runner") != runner or not probe(
        docker, "image", "inspect", IMAGE, "--format", "{{.Id}}"
    ):
        print("Đang dựng môi trường chấm Python…", flush=True)
        command(docker, "build", "-t", IMAGE, "runner")
        done("runner", runner)


def run():
    try:
        prepare("--rebuild" in sys.argv)
    except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        sys.exit(f"Không thể chuẩn bị GraphJudge. {exc}")


if __name__ == "__main__":
    run()
