FROM python:3.12-slim
RUN pip install --no-cache-dir uv==0.12.23
WORKDIR /project
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache
COPY backend/server/ backend/server/
COPY frontend/ frontend/
WORKDIR /project/backend/server
CMD ["/project/.venv/bin/gunicorn", "--bind", "0.0.0.0:5000", "--timeout", "120", "run:app"]
