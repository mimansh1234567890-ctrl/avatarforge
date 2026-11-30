# AvatarForge — Full Cloud HeyGen-Equivalent SaaS Implementation Specification

## Locked Decisions (Approved)
- **Cloud Topology (Option A — Hybrid Serverless + Enterprise EKS Option B):**
  - Control Plane (`web`, `api`, `orchestrator`, `compositor`, `livekit`) on AWS ECS Fargate / Railway + RDS PostgreSQL 16 + ElastiCache Redis 7 + S3/CloudFront.
  - CUDA GPU Workers (`gpu-tts`, `gpu-avatar`, `gpu-dubbing`, `gpu-streaming`) built as multi-stage CUDA Docker images for **RunPod Serverless / Modal** (scale-to-zero).
  - Enterprise **Option B** Terraform modules (`eks_gpu` with Karpenter + KEDA autoscaling) also included under `infra/terraform/modules/eks_gpu/`.
- **Auth & Billing:**
  - Self-hosted JWT + Argon2 auth + HMAC API Keys backed by PostgreSQL (`workspaces`, `users`, `api_keys`).
  - Dual payment webhooks: **Stripe** (Global USD) + **Razorpay** (India INR).
- **Model Licensing Default (`ALLOW_NON_COMMERCIAL_MODELS=false`):**
  - Default production path uses `CosyVoice` (Apache-2.0), `Kokoro-82M` (Apache-2.0 draft), `WhisperX` (BSD-2), `MuseTalk v1.5` (MIT), `Demucs` (MIT), `Openspline` (Apache-2.0), and isolated `RobustVideoMatting` sidecar.
  - `f5_tts`, `fish_speech`, `latentsync`, `liveportrait`, `echomimic`, `hallo3`, `wan_s2v` are implemented as modular adapters gated by `avatarforge_contracts.licensing.assert_model_allowed`.

---

## System Architecture

```mermaid
flowchart TB
    WEB["apps/web (Next.js 15 Studio + Portals)"] --> GW["apps/api (FastAPI Control Plane & /v1/* API)"]
    API_EXT["External Public API Consumers"] --> GW
    SDK["LiveAvatar WebRTC SDK"] <-->|"WebRTC"| LIVE["services/gpu-streaming (LiveKit + Pipecat + Openspline)"]
    GW --> PG[("PostgreSQL 16 (Multi-Tenant + Credit Ledger + Consent)")]
    GW --> REDIS[("Redis 7 (Queues + PubSub)")]
    GW --> ORCH["services/orchestrator (DAG Coordinator)"]
    ORCH --> TTS["services/gpu-tts (CosyVoice + WhisperX)"]
    ORCH --> LIP["services/gpu-avatar (MuseTalk / LatentSync / LivePortrait / EchoMimic + RVM)"]
    ORCH --> DUB["services/gpu-dubbing (Demucs + WhisperX + Translation + LipSync)"]
    ORCH --> COMP["services/compositor (FFmpeg Alpha Compositor + EBU R128 + QA)"]
    TTS & LIP & DUB & COMP <--> S3[("S3 / MinIO / Cloudflare R2")]
```

---

## Database Schema Blueprint (`apps/api/db/schema.sql`)

Must include:
1. `workspaces` (`id`, `name`, `plan_tier`, `credit_balance_seconds >= 0`, `reserved_seconds >= 0`, `webhook_url`, `webhook_secret_enc`)
2. `users` & `workspace_members` & `api_keys` (SHA-256/HMAC hashed prefix+secret)
3. `credit_ledger` (`id`, `workspace_id`, `job_id`, `tx_type` ENUM `grant|purchase|reserve|settle|refund|expire`, `amount_seconds`, `idempotency_key` UNIQUE, `metadata` JSONB)
4. `consent_verifications` (`id`, `workspace_id`, `subject_name`, `consent_type` `avatar_face|voice_clone`, `liveness_video_s3_key`, `spoken_phrase`, `transcript_match_score`, `face_match_score`, `verified_status` `pending|approved|rejected`)
5. `avatars` (`id`, `workspace_id` nullable for stock, `consent_id`, `kind`, `engine_tier`, `source_media_s3_key`, `alpha_mask_s3_key`, `idle_loop_s3_key`, `license_class`, `status`)
6. `voices` (`id`, `workspace_id`, `consent_id`, `name`, `language`, `engine_tier`, `sample_s3_key`, `embedding_s3_key`, `status`)
7. `projects` & `render_jobs` (`id`, `workspace_id`, `project_id`, `job_type`, `status`, `progress_pct`, `estimated_credits_sec`, `actual_credits_sec`, `scene_payload` JSONB, `output_video_s3_key`, `output_thumbnail_s3_key`, `qa_report` JSONB)
8. `streaming_sessions` & `knowledge_bases` (LiveAvatar WebRTC billing & RAG chunks)

---

## Required Services & Deliverables

### 1. `apps/api/` (FastAPI + SQLAlchemy/AsyncPG)
- Auth (`POST /v1/auth/register`, `/v1/auth/login`), Workspace & API key management (`POST /v1/api-keys`).
- Atomic Credit Service using row locks (`SELECT ... FOR UPDATE`) + `credit_ledger` idempotency keys (`reserve_credits`, `settle_credits`, `refund_credits`).
- Consent Gate Service (`POST /v1/consent/verify`) enforcing `approved` consent before custom avatar/voice inference.
- Video Endpoints (`POST /v1/videos/generate`, `GET /v1/videos/{job_id}`, `POST /v1/videos/{job_id}/cancel`).
- Avatar & Voice Endpoints (`GET/POST /v1/avatars`, `POST /v1/avatars/instant`, `GET/POST /v1/voices`, `POST /v1/voices/clone`).
- Video Translate (`POST /v1/video-translate`) & Streaming (`POST /v1/streaming/sessions`, `POST /v1/streaming/sessions/{id}/heartbeat`).
- Billing Webhooks (`POST /v1/billing/webhooks/stripe`, `POST /v1/billing/webhooks/razorpay` with signature verification + idempotent credit grants).
- Outbound Webhook Dispatcher signed with `X-AvatarForge-Signature` (HMAC-SHA256).

### 2. `services/orchestrator/`
- Redis queue worker consuming `render.jobs`, checking S3/hash audio cache, dispatching per-scene TTS + Avatar tasks in parallel, fanning into `compositor`, settling/refunding credits, and triggering webhooks.
- Supports `GPU_DISPATCH_MODE` = `local_preview` | `runpod` | `modal` | `redis_gpu`.

### 3. `services/compositor/`
- `ffmpeg_mux.py`: Multi-layer `filter_complex` pipeline:
  - Background layer (color / image / video)
  - Foreground avatar overlay with `alphamerge` / circle framing / X-Y positioning / scale
  - Animated karaoke `.ass` subtitle generation from `WordTimestamp` lists
  - BGM sidechain ducking + EBU R128 normalization (`loudnorm=I=-15:TP=-1.5:LRA=11`)
  - Automated QA probe (`ffprobe`, blackdetect, silencedetect -> `QAProbeResult`).

### 4. CUDA GPU Workers (`services/gpu-tts`, `services/gpu-avatar`, `services/gpu-dubbing`, `services/gpu-streaming`)
- Each must include:
  - Multi-stage CUDA `Dockerfile` (`nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04`)
  - `worker.py` (Redis / RunPod Serverless handler)
  - Strict `assert_model_allowed` enforcement from `avatarforge_contracts`
  - Unit/contract tests runnable on CPU without CUDA hardware.

### 5. Infrastructure (`infra/docker/`, `infra/terraform/`, `.github/workflows/`)
- `infra/docker/docker-compose.yml`: `postgres`, `redis`, `minio`, `livekit`, `api`, `orchestrator`, `compositor`, `web`.
- `infra/terraform/`: `modules/network`, `modules/data`, `modules/ecs_control_plane`, `modules/eks_gpu` (Karpenter GPU NodePool + KEDA ScaledObject), `main.tf`, `variables.tf`, `outputs.tf`.
- `.github/workflows/ci-cd.yml`: `pytest`, `pnpm typecheck && pnpm build`, `docker compose config`, Terraform fmt/validate.

### 6. `apps/web/` (Next.js 15 App Router + TypeScript + Tailwind)
- HeyGen-parity UI:
  - Studio Multi-Scene Canvas Editor (16:9 / 9:16 / 1:1, avatar cutout placement, background picker, script box, voice selector, captions toggle, live render status)
  - Avatar & Voice Vault + Consent Webcam Liveness Wizard
  - Video Translate / Dubbing Portal
  - Interactive LiveAvatar Console (LiveKit WebRTC room client + embed snippet generator)
  - Billing (Credits + Stripe/Razorpay checkout UI) & Developer API Keys page.

---

## Automated Verification Requirements
Before considering the build complete, run and pass all checks:
1. `pytest` across `packages/contracts`, `apps/api/tests` (including concurrency test on credit reservation & 403 consent gate tests), `services/orchestrator/tests`, `services/compositor/tests` (real `ffmpeg` alpha-mux + `ffprobe` + EBU R128 check), and all `services/gpu-*/tests`.
2. `cd apps/web && pnpm typecheck && pnpm build`.
3. `docker compose -f infra/docker/docker-compose.yml config -q`.
4. Commit all work cleanly and push to `origin/main`.
