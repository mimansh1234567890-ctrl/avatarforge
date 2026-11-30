# AvatarForge Engineering Rules & Agent Instructions

## 1. Architecture & Quality Invariants
- Keep functions small, single-purpose, and strictly typed (`pydantic` in Python, strict TypeScript in `apps/web`).
- Never duplicate schema definitions across services: import from `packages/contracts` (`avatarforge_contracts`).
- Never silently mask errors or fake GPU renders as real neural output. If running without CUDA (`GPU_DISPATCH_MODE=local_preview`), explicitly label outputs and enforce deterministic FFmpeg/CPU test fixtures.

## 2. Billing & Security Invariants
- All credit mutations MUST execute inside serializable/row-locked database transactions (`SELECT ... FOR UPDATE`) and write an immutable row in `credit_ledger` with a unique `idempotency_key`.
- Failed or canceled jobs MUST refund reserved credits cleanly before finalizing job status.
- Every custom avatar or voice clone upload MUST have a linked `consent_verifications` row with `verified_status = 'approved'` before inference runs.
- Webhook payloads sent to customer endpoints MUST be signed with HMAC-SHA256 (`X-AvatarForge-Signature`).

## 3. Model Licensing Invariant
- Commercial production defaults (`ALLOW_NON_COMMERCIAL_MODELS=false`) may only execute permissively licensed models (`CosyVoice`, `MuseTalk`, `RobustVideoMatting` where Apache/MIT verified).
- Any model with non-commercial or research-only weights must raise `ModelLicensePolicyError` unless explicitly enabled by configuration.

## 4. Verification Before Pushing
- Python tests: `make test-python`
- Frontend check: `cd apps/web && pnpm typecheck && pnpm build`
- Infra validation: `docker compose -f infra/docker/docker-compose.yml config -q`
