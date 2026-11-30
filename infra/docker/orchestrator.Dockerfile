FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

COPY packages/contracts /app/packages/contracts
COPY services/compositor /app/services/compositor
COPY services/orchestrator /app/services/orchestrator

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -e /app/packages/contracts -e /app/services/compositor -e /app/services/orchestrator

CMD ["python", "-m", "avatarforge_orchestrator.worker"]
