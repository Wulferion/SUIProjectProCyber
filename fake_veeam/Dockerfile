FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY fake_veeam/app.py fake_veeam/fixtures.json ./fake_veeam/

CMD ["/app/.venv/bin/uvicorn", "fake_veeam.app:app", "--host", "0.0.0.0", "--port", "8000"]
