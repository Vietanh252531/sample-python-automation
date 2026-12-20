FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

WORKDIR /app

RUN groupadd --system app && useradd --system --gid app --home-dir /app app \
    && mkdir -p /app/data \
    && chown -R app:app /app

COPY --chown=app:app src ./src
COPY --chown=app:app examples ./examples
COPY --chown=app:app pyproject.toml README.md ./

USER app

VOLUME ["/app/data"]

ENTRYPOINT ["python", "-m", "sample_python_automation.cli"]
CMD ["--source", "sample", "--db", "/app/data/records.sqlite3", "--csv", "/app/data/records.csv"]
