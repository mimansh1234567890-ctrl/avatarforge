"""Model licensing policy guard enforcing commercial weight compliance."""

from dataclasses import dataclass
from typing import Dict
from avatarforge_contracts.schemas import ModelLicenseClass


class ModelLicenseError(PermissionError):
    """Raised when attempting to execute a license-restricted model in strict commercial mode."""


@dataclass(frozen=True)
class ModelSpec:
    model_id: str
    license_name: str
    license_class: ModelLicenseClass
    min_vram_gb: int
    notes: str


MODEL_LICENSE_REGISTRY: Dict[str, ModelSpec] = {
    "cosyvoice": ModelSpec(
        model_id="cosyvoice",
        license_name="Apache-2.0",
        license_class=ModelLicenseClass.PERMISSIVE,
        min_vram_gb=8,
        notes="Zero-shot 3s cloning, multilingual streaming TTS.",
    ),
    "kokoro": ModelSpec(
        model_id="kokoro",
        license_name="Apache-2.0",
        license_class=ModelLicenseClass.PERMISSIVE,
        min_vram_gb=0,
        notes="Lightweight 82M CPU/ONNX draft TTS.",
    ),
    "musetalk": ModelSpec(
        model_id="musetalk",
        license_name="MIT",
        license_class=ModelLicenseClass.PERMISSIVE,
        min_vram_gb=6,
        notes="Real-time 256x256 latent lip-sync engine.",
    ),
    "whisperx": ModelSpec(
        model_id="whisperx",
        license_name="BSD-2-Clause",
        license_class=ModelLicenseClass.PERMISSIVE,
        min_vram_gb=4,
        notes="ASR + wav2vec2 forced word alignment.",
    ),
    "demucs": ModelSpec(
        model_id="demucs",
        license_name="MIT",
        license_class=ModelLicenseClass.PERMISSIVE,
        min_vram_gb=4,
        notes="Vocal/BGM source separation for dubbing.",
    ),
    "openspline": ModelSpec(
        model_id="openspline",
        license_name="Apache-2.0",
        license_class=ModelLicenseClass.PERMISSIVE,
        min_vram_gb=12,
        notes="Real-time WebRTC streaming avatar pipeline.",
    ),
    "rvm": ModelSpec(
        model_id="rvm",
        license_name="GPL-3.0 (Isolated Container Boundary)",
        license_class=ModelLicenseClass.ISOLATED_COPYLEFT,
        min_vram_gb=4,
        notes="Executed strictly as an isolated HTTP/CLI worker.",
    ),
    "f5_tts": ModelSpec(
        model_id="f5_tts",
        license_name="MIT Code / CC-BY-NC Weights",
        license_class=ModelLicenseClass.FLAG_GATED,
        min_vram_gb=8,
        notes="Requires clean commercially trained checkpoint before SaaS use.",
    ),
    "fish_speech": ModelSpec(
        model_id="fish_speech",
        license_name="Apache-2.0 Code / Check Weight Terms",
        license_class=ModelLicenseClass.FLAG_GATED,
        min_vram_gb=16,
        notes="Verify checkpoint terms prior to production rollout.",
    ),
    "latentsync": ModelSpec(
        model_id="latentsync",
        license_name="Apache-2.0 / Check Sub-Weights",
        license_class=ModelLicenseClass.FLAG_GATED,
        min_vram_gb=20,
        notes="512x512 latent diffusion lip-sync; verify sub-weight terms.",
    ),
    "liveportrait": ModelSpec(
        model_id="liveportrait",
        license_name="MIT / Check InsightFace Dependencies",
        license_class=ModelLicenseClass.FLAG_GATED,
        min_vram_gb=8,
        notes="Replace non-commercial InsightFace detector before SaaS use.",
    ),
    "echomimic": ModelSpec(
        model_id="echomimic",
        license_name="Apache-2.0 / Check Base Diffusion Weights",
        license_class=ModelLicenseClass.FLAG_GATED,
        min_vram_gb=16,
        notes="Upper-body gesture avatar; verify diffusion checkpoint license.",
    ),
    "hallo3": ModelSpec(
        model_id="hallo3",
        license_name="Check DiT Weights",
        license_class=ModelLicenseClass.FLAG_GATED,
        min_vram_gb=40,
        notes="High-VRAM DiT cinema avatar.",
    ),
    "wan_s2v": ModelSpec(
        model_id="wan_s2v",
        license_name="Apache-2.0 / Check Enterprise Terms",
        license_class=ModelLicenseClass.FLAG_GATED,
        min_vram_gb=48,
        notes="Enterprise A100/H100 speech-to-video avatar.",
    ),
}


def assert_model_allowed(
    model_id: str,
    allow_non_commercial: bool = False,
) -> ModelSpec:
    """Validate that a requested model exists and satisfies the deployment license policy."""
    normalized = model_id.strip().lower()
    spec = MODEL_LICENSE_REGISTRY.get(normalized)
    if spec is None:
        raise ModelLicenseError(f"Unknown model identifier: '{model_id}'")

    if spec.license_class == ModelLicenseClass.FLAG_GATED and not allow_non_commercial:
        raise ModelLicenseError(
            f"Model '{normalized}' ({spec.license_name}) is gated when "
            "ALLOW_NON_COMMERCIAL_MODELS=false. Use a commercial-safe default or clear licensing."
        )
    return spec
