"""Shared Pydantic data contracts across API, Orchestrator, Compositor, and GPU workers."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class AspectRatio(str, Enum):
    RATIO_16_9 = "16:9"
    RATIO_9_16 = "9:16"
    RATIO_1_1 = "1:1"
    RATIO_4_5 = "4:5"


ASPECT_RATIO_DIMENSIONS: Dict[AspectRatio, tuple[int, int]] = {
    AspectRatio.RATIO_16_9: (1920, 1080),
    AspectRatio.RATIO_9_16: (1080, 1920),
    AspectRatio.RATIO_1_1: (1080, 1080),
    AspectRatio.RATIO_4_5: (1080, 1350),
}


class JobStatus(str, Enum):
    QUEUED = "queued"
    TTS_RUNNING = "tts_running"
    AVATAR_RUNNING = "avatar_running"
    DUBBING_RUNNING = "dubbing_running"
    COMPOSITING = "compositing"
    QA_CHECK = "qa_check"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "canceled"


class JobType(str, Enum):
    STUDIO_VIDEO = "studio_video"
    PHOTO_AVATAR = "photo_avatar"
    VIDEO_TRANSLATE = "video_translate"
    AVATAR_TRAIN = "avatar_train"


class AvatarKind(str, Enum):
    STOCK = "stock"
    INSTANT_VIDEO = "instant_video"
    PHOTO_TALKING = "photo_talking"
    STUDIO_TWIN = "studio_twin"


class AvatarEngineTier(str, Enum):
    MUSETALK = "musetalk"
    LATENTSYNC = "latentsync"
    LIVEPORTRAIT = "liveportrait"
    ECHOMIMIC = "echomimic"
    HALLO3 = "hallo3"
    WAN_S2V = "wan_s2v"


class TTSEngineTier(str, Enum):
    COSYVOICE = "cosyvoice"
    KOKORO = "kokoro"
    F5_TTS = "f5_tts"
    FISH_SPEECH = "fish_speech"


class ModelLicenseClass(str, Enum):
    PERMISSIVE = "permissive"
    ISOLATED_COPYLEFT = "isolated_copyleft"
    FLAG_GATED = "flag_gated"


class ConsentType(str, Enum):
    AVATAR_FACE = "avatar_face"
    VOICE_CLONE = "voice_clone"


class ConsentStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class LayerType(str, Enum):
    BACKGROUND = "background"
    AVATAR = "avatar"
    MEDIA = "media"
    TEXT = "text"
    SCREEN_CAPTURE = "screen_capture"


class CaptionStylePreset(str, Enum):
    NONE = "none"
    KARAOKE_GOLD = "karaoke_gold"
    CLEAN_WHITE = "clean_white"
    BOLD_SOCIAL = "bold_social"


class WordTimestamp(BaseModel):
    """Word-level timing emitted by forced alignment (WhisperX) or synthetic fallback."""

    word: str
    start: float = Field(ge=0.0)
    end: float = Field(ge=0.0)

    @field_validator("end")
    @classmethod
    def validate_end_after_start(cls, v: float, info: Any) -> float:
        start = info.data.get("start", 0.0)
        if v < start:
            raise ValueError("end timestamp must be >= start")
        return v


class AvatarLayerConfig(BaseModel):
    """Placement and rendering parameters for a talking avatar layer."""

    avatar_id: str
    engine_tier: AvatarEngineTier = AvatarEngineTier.MUSETALK
    framing: str = Field(default="full", pattern="^(full|half|circle|close_up)$")
    remove_background: bool = True
    x_pct: float = Field(default=50.0, ge=0.0, le=100.0)
    y_pct: float = Field(default=50.0, ge=0.0, le=100.0)
    scale: float = Field(default=1.0, ge=0.1, le=2.5)
    lip_sync_enhance: bool = True


class SceneLayer(BaseModel):
    """Generic studio canvas layer supporting media, backgrounds, and text."""

    layer_id: str
    layer_type: LayerType
    z_index: int = 0
    s3_key: Optional[str] = None
    color_hex: Optional[str] = None
    text_content: Optional[str] = None
    font_size: int = Field(default=48, ge=12, le=200)
    x_pct: float = Field(default=50.0, ge=0.0, le=100.0)
    y_pct: float = Field(default=50.0, ge=0.0, le=100.0)
    width_pct: float = Field(default=100.0, ge=1.0, le=100.0)
    height_pct: float = Field(default=100.0, ge=1.0, le=100.0)
    opacity: float = Field(default=1.0, ge=0.0, le=1.0)


class CaptionConfig(BaseModel):
    """Subtitle styling and karaoke highlight settings."""

    enabled: bool = True
    preset: CaptionStylePreset = CaptionStylePreset.KARAOKE_GOLD
    font_name: str = "Inter"
    font_size: int = Field(default=54, ge=18, le=120)
    margin_bottom_px: int = Field(default=140, ge=20, le=500)


class SceneSpec(BaseModel):
    """Single timeline scene combining voice script, avatar, and canvas layers."""

    scene_id: str
    order_index: int = Field(ge=0)
    script_text: str = Field(min_length=1, max_length=5000)
    voice_id: str
    tts_engine: TTSEngineTier = TTSEngineTier.COSYVOICE
    language: str = "en"
    speech_speed: float = Field(default=1.0, ge=0.6, le=1.6)
    emotion: str = "neutral"
    background_color: str = "#0B1020"
    background_s3_key: Optional[str] = None
    avatar: Optional[AvatarLayerConfig] = None
    layers: List[SceneLayer] = Field(default_factory=list)
    transition_in: str = "fade"
    min_duration_sec: float = Field(default=2.0, ge=0.5, le=600.0)


class ProjectSpec(BaseModel):
    """Complete multi-scene video studio project submitted for cloud rendering."""

    title: str = Field(min_length=1, max_length=200)
    aspect_ratio: AspectRatio = AspectRatio.RATIO_16_9
    fps: int = Field(default=30, ge=24, le=60)
    scenes: List[SceneSpec] = Field(min_length=1, max_length=50)
    captions: CaptionConfig = Field(default_factory=CaptionConfig)
    bgm_s3_key: Optional[str] = None
    bgm_volume_db: float = Field(default=-22.0, ge=-48.0, le=0.0)
    include_watermark: bool = False
    callback_url: Optional[str] = None


class VideoGenerateRequest(BaseModel):
    """Public `/v1/videos/generate` request payload."""

    project: ProjectSpec
    idempotency_key: Optional[str] = Field(default=None, max_length=128)


class VideoTranslateRequest(BaseModel):
    """Public `/v1/video-translate` request payload."""

    source_video_s3_key: str
    source_language: Optional[str] = None
    target_language: str = Field(min_length=2, max_length=16)
    avatar_engine: AvatarEngineTier = AvatarEngineTier.MUSETALK
    preserve_bgm: bool = True
    consent_id: str
    callback_url: Optional[str] = None


class StreamingSessionRequest(BaseModel):
    """Public `/v1/streaming/sessions` request payload."""

    avatar_id: str
    voice_id: str
    knowledge_base_id: Optional[str] = None
    system_prompt: str = Field(
        default="You are a concise, helpful AI representative.",
        max_length=4000,
    )
    max_duration_sec: int = Field(default=600, ge=30, le=3600)


class QAProbeResult(BaseModel):
    """Automated media validation telemetry produced by compositor QA gates."""

    passed: bool
    duration_sec: float = Field(ge=0.0)
    width: int = Field(ge=0)
    height: int = Field(ge=0)
    audio_lufs: Optional[float] = None
    true_peak_dbtp: Optional[float] = None
    black_frames_detected: int = 0
    silent_audio_detected: bool = False
    notes: List[str] = Field(default_factory=list)


class RenderJobResponse(BaseModel):
    """Standard render job status payload."""

    job_id: str
    workspace_id: str
    job_type: JobType
    status: JobStatus
    progress_pct: int = Field(ge=0, le=100)
    estimated_credits_sec: int
    actual_credits_sec: Optional[int] = None
    output_video_url: Optional[str] = None
    output_thumbnail_url: Optional[str] = None
    qa_report: Optional[QAProbeResult] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None


class WebhookEventPayload(BaseModel):
    """HMAC-signed webhook envelope dispatched to workspace callback URLs."""

    event_id: str
    event_type: str
    workspace_id: str
    job_id: str
    status: JobStatus
    timestamp_iso: str
    data: Dict[str, Any] = Field(default_factory=dict)
