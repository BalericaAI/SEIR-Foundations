FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY scan.py .

# Runs as root so it can open gvmd's Unix socket regardless of the mode the
# gvmd image gives it. The container has no listening ports and holds only the
# task role (S3 PutObject to reports/*, KMS, ECS Exec).
# gvm-cli is installed too, so you can drive GMP by hand via `scanctl gvm`.
ENTRYPOINT ["python", "/app/scan.py"]
