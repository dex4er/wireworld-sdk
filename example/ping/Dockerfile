# From the root of the repository: docker build -t wireworld-ping -f example/ping/Dockerfile .
FROM ghcr.io/astral-sh/uv:python3.13-alpine
RUN apk add --no-cache socat
WORKDIR /wireworld
COPY pyproject.toml README.md ./
COPY src src
WORKDIR /wireworld/example/ping
COPY example/ping/pyproject.toml example/ping/uv.lock ./
RUN uv sync --frozen --no-cache
COPY example/ping/echo.py example/ping/pong.py ./
ENTRYPOINT ["socat", "-t", "5", "-b", "65536", "IP4-RECVFROM:1,fork"]
CMD ["EXEC:.venv/bin/python pong.py"]
