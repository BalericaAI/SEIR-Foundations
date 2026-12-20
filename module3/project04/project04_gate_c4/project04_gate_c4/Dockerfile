FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt requirements-live.txt ./
RUN pip install --no-cache-dir -r requirements.txt
ARG ENABLE_CREWAI=false
RUN if [ "$ENABLE_CREWAI" = "true" ]; then pip install --no-cache-dir -r requirements-live.txt; fi
COPY common/ ./common/
COPY crews/ ./crews/
COPY workflows/ ./workflows/
COPY fixtures/ ./fixtures/
RUN useradd -r -u 10001 runner && chown -R runner:runner /srv
USER runner
CMD ["python", "-m", "workflows.pg_cli", "inspect", "--incident-id", "eb5e6a8c-e025-4515-90be-24130246a9e7"]
