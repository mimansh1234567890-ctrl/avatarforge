# AvatarForge — Self-Hosted Cloud AI Avatar & Video SaaS Platform

AvatarForge is a production-grade, multi-tenant AI video creation, talking avatar, voice cloning, video translation, and real-time WebRTC interactive avatar SaaS engineered for cloud GPU execution.

## Architecture Overview

- **`apps/web`** — Next.js 15 Studio Canvas, Avatar/Voice Vault, Consent Liveness Wizard, Video Translate Portal, LiveAvatar Console, Billing & API Keys.
- **`apps/api`** — FastAPI Control Plane & Public `/v1/*` Developer API with PostgreSQL atomic double-entry credit ledger, consent gates, Stripe/Razorpay webhooks, and HMAC-signed outbound webhooks.
- **`packages/contracts`** — Shared Pydantic schemas and JSON contracts across Control Plane, Orchestrator, Compositor, and GPU workers.
- **`services/orchestrator`** — Redis-backed DAG job coordinator managing multi-scene parallel fan-out, retries, and credit settlement.
- **`services/compositor`** — Deterministic FFmpeg multi-track alpha compositor, WhisperX karaoke `.ass` captions, sidechain audio ducking, EBU R128 mastering (`-15.0 LUFS`, `-1.5 dBTP`), and automated QA probing.
- **`services/gpu-tts`** — CUDA worker for `CosyVoice` (Apache-2.0) zero-shot voice cloning + `WhisperX` word alignment.
- **`services/gpu-avatar`** — CUDA worker routing between `MuseTalk v1.5` (fast/real-time), `LivePortrait`, `LatentSync` (high-res dubbing), `EchoMimic` (body/gestures), and `RobustVideoMatting` (alpha channel extraction).
- **`services/gpu-dubbing`** — CUDA worker for `Demucs` stem split -> `WhisperX` diarization -> duration-matched translation -> voice clone -> lip-sync.
- **`services/gpu-streaming`** — `LiveKit` WebRTC + `Pipecat` + `Silero VAD` + streaming `CosyVoice` + `Openspline`/`SoulX-FlashTalk` interactive avatar worker.
- **`infra/docker`** — Local CPU/FFmpeg/MinIO/Postgres/Redis/LiveKit dev stack + production multi-stage CUDA Dockerfiles.
- **`infra/terraform`** — AWS VPC, RDS Postgres, ElastiCache Redis, S3/CloudFront, ECS Control Plane + RunPod/Modal Serverless GPU bridge (default Option A), plus optional EKS + Karpenter GPU cluster (`Option B`).

## Quick Start (Local Development)

```bash
cp .env.example .env
# Start Postgres, Redis, MinIO, LiveKit, API, Orchestrator, Compositor, Web
docker compose -f infra/docker/docker-compose.yml up --build
```

## Running Tests

```bash
make test
```

## Commercial Licensing & Safety Invariants

1. **Default Commercial-Safe Models:** `CosyVoice` (Apache-2.0) and `MuseTalk` (MIT) are enabled by default. Models with non-commercial or restrictive weight licenses remain disabled behind `ALLOW_NON_COMMERCIAL_MODELS=false` until commercial rights are cleared.
2. **Mandatory Consent Gate:** Custom avatar and voice clone APIs reject rendering without an approved `consent_verifications` liveness audit record.
3. **Zero Fabricated Metrics:** All credit accounting uses atomic row-locked Postgres transactions (`reserve` -> `settle` / `refund`).
