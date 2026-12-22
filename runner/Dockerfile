FROM python:3.12-slim
WORKDIR /box
COPY wire.py worker.py ./
USER 65534:65534
ENTRYPOINT ["python","-Bu","worker.py"]
