FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

COPY packages/contracts /app/packages/contracts
COPY apps/api /app/apps/api

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -e /app/packages/contracts -e /app/apps/api

EXPOSE 8000
CMD ["uvicorn", "avatarforge_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
