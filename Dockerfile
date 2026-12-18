# Core runtime of the triage reference system (P7, ADR 0012): retrieval, the triage graph, the audit
# trail and the oversight gate, plus the offline tests. No secrets, no credentials, no model access:
# live triage calls `claude -p` on a logged-in subscription CLI, which is deliberately not in the image.
# The Inspect, CrewAI and lab-harness extras are not installed here (they run on the owner's machine).
FROM python:3.14-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    FASTEMBED_CACHE_PATH=/opt/fastembed-cache \
    PATH="/opt/venv/bin:$PATH"

RUN pip install --no-cache-dir uv==0.14.0 \
 && useradd --create-home --uid 10001 app \
 && mkdir -p /opt/venv /opt/fastembed-cache /app \
 && chown -R app:app /opt/venv /opt/fastembed-cache /app

USER app
WORKDIR /app

# Dependencies first so a code change does not re-download them. --locked fails if uv.lock is stale.
COPY --chown=app:app pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project

COPY --chown=app:app src ./src
COPY --chown=app:app data ./data
COPY --chown=app:app eval ./eval
COPY --chown=app:app redteam ./redteam
COPY --chown=app:app tests ./tests
COPY --chown=app:app reports ./reports
COPY --chown=app:app docs ./docs
COPY --chown=app:app README.md ./
RUN uv sync --locked

# No embedding model and no dense index in the image: building the index ran out of memory in a 4 GB
# VM (exit 137), and nothing offline needs it (the tests and services use BM25 over the pinned corpus).
# Hybrid retrieval is therefore not available in the container (ADR 0012).

# Left out because they import the eval extra (Inspect, CrewAI, the lab harness): three files and one test in test_redteam.py.
CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--ignore=tests/test_inspect.py", "--ignore=tests/test_p3.py", "--ignore=tests/test_crewai_port.py", "--deselect", "tests/test_redteam.py::test_gate_ignores_appledouble_files_on_the_external_volume"]
