FROM python:3.14-slim

RUN groupadd --system app && useradd --system --gid app --create-home app
WORKDIR /app

RUN pip install --no-cache-dir uv

COPY modules/contractmesh/sdk /sdk
COPY examples/demo-service/pyproject.toml ./
COPY examples/demo-service/src ./src
COPY examples/demo-service/entrypoint.sh ./entrypoint.sh

RUN uv pip install --system --no-cache /sdk && uv pip install --system --no-cache . \
    && chmod +x ./entrypoint.sh

USER app
ENTRYPOINT ["./entrypoint.sh"]
