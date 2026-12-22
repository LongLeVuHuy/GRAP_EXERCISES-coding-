import sys, os, time, subprocess, webbrowser, urllib.request, json, secrets
from pathlib import Path

url = "http://127.0.0.1:8787"
file = Path(".instance")


def request(path, data=None):
    with urllib.request.urlopen(url + path, data, timeout=3) as response:
        return json.load(response)


if __name__ == "__main__":
    if "serve" in sys.argv:
        import uvicorn
        from backend.api import app, jobs, active
        from fastapi import HTTPException

        token = secrets.token_hex(32)
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8787))

        @app.middleware("http")
        async def local_stop(req, call_next):
            if req.url.path == "/local-stop":
                from fastapi.responses import JSONResponse

                if (
                    req.method != "POST"
                    or req.headers.get("origin")
                    or await req.body() != token.encode()
                ):
                    return JSONResponse(False, 403)
                if (
                    any("result" not in j for j in jobs.values())
                    or (active() or {}).get("state") == "grading"
                ):
                    return JSONResponse(False)
                server.should_exit = True
                return JSONResponse(True)
            return await call_next(req)

        file.write_text(token)
        server.run()
    elif "stop" in sys.argv:
        try:
            if not request("/local-stop", file.read_bytes()):
                sys.exit("Grading in progress. Retry later.")
        except (FileNotFoundError, ConnectionError, urllib.error.URLError):
            print("Server unavailable.")
    else:

        def ready():
            try:
                return request("/openapi.json")["info"]["title"] == "GraphJudge"
            except Exception:
                return False

        if "--prepare" in sys.argv:
            from scripts.prepare import run

            run()
        if not ready():
            with open("server.log", "a") as log:
                proc = subprocess.Popen(
                    [sys.executable, "launch.py", "serve"],
                    stdin=subprocess.DEVNULL,
                    stdout=log,
                    stderr=log,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
                for _ in range(40):
                    if ready():
                        break
                    if proc.poll() != None:
                        sys.exit("Check server.log and port 8787")
                    time.sleep(0.25)
                else:
                    sys.exit("Server startup timeout; check server.log")
        if "headless" not in sys.argv:
            webbrowser.open(url)
