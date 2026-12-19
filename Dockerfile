# Community core image. Enterprise builds extend this image; it never contains
# private edition code.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOME=/data \
    LINGDAWORK_HOME=/data/.lingdawork

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl gcc libc6-dev linux-libc-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
ARG PIP_INDEX_URL=https://pypi.org/simple
RUN --mount=type=cache,target=/root/.cache/pip pip install --index-url "$PIP_INDEX_URL" .

EXPOSE 8088
VOLUME ["/data/.lingdawork"]
CMD ["lingdawork", "run", "--host", "0.0.0.0", "--port", "8088"]
