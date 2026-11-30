FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg fonts-dejavu-core && rm -rf /var/lib/apt/lists/*

COPY packages/contracts /app/packages/contracts
COPY services/compositor /app/services/compositor

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -e /app/packages/contracts -e /app/services/compositor

CMD ["python", "-m", "avatarforge_compositor.worker"]
