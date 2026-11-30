# AvatarForge — Locked Architectural Specification

## Locked Decisions
- **Cloud Topology (Option A — Hybrid Serverless):**
  - Control Plane (`web`, `api`, `orchestrator`, `compositor`, `livekit`) on AWS ECS Fargate / Railway + RDS PostgreSQL 16 + ElastiCache Redis 7 + S3/CloudFront.
  - CUDA GPU Workers (`gpu-tts`, `gpu-avatar`, `gpu-dubbing`, `gpu-streaming`) packaged as multi-stage CUDA Docker images targeting **RunPod Serverless / Modal** for scale-to-zero cost control.
  - **Enterprise Option B:** Full AWS EKS + Karpenter GPU Spot/On-Demand + KEDA autoscaling modules included under `infra/terraform/modules/eks_gpu/`.
- **Auth & Billing:**
  - Self-hosted JWT + Argon2 password/session + API Key HMAC auth backed by PostgreSQL (`workspaces`, `users`, `api_keys`).
  - Dual payment gateway webhooks: **Stripe** (Global USD) + **Razorpay** (India INR).
- **Default Model Policy:**
  - `ALLOW_NON_COMMERCIAL_MODELS=false` by default — commercial SaaS executes `CosyVoice` (Apache-2.0) + `MuseTalk` (MIT) + `WhisperX` (BSD-2) + `Demucs` (MIT).
  - Higher-VRAM / custom-licensed engines (`LatentSync`, `F5-TTS`, `EchoMimic`, `Hallo3`) are implemented in modular adapters gated by `ModelLicenseGuard`.

## Delivery Milestones
1. Contracts, Postgres Schema, Atomic Credit Ledger, Consent Gate, Public `/v1/*` API.
2. Pipeline DAG Orchestrator & Deterministic FFmpeg Alpha-Matte Compositor (`EBU R128` + `.ass` karaoke captions + QA probes).
3. GPU CUDA Workers (`gpu-tts`, `gpu-avatar`, `gpu-dubbing`, `gpu-streaming`) + Serverless Handlers + Unit/Contract Tests.
4. Terraform IaC (`network`, `data`, `ecs_control_plane`, `eks_gpu`) + Docker Compose + GitHub Actions CI/CD.
5. Next.js 15 Studio UI (Canvas Editor, Avatar/Voice Vault, Consent Wizard, Dubbing, LiveAvatar, Billing & API Keys).
