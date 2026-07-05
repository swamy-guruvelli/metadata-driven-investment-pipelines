FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml uv.lock* ./
RUN pip install --no-cache-dir uv && uv sync --no-dev
COPY src ./src
COPY config ./config
ENTRYPOINT ["uv", "run", "metadata-pipeline"]

