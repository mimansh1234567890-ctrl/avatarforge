import pytest
from pydantic import ValidationError

from avatarforge_contracts import (
    AspectRatio,
    AvatarEngineTier,
    AvatarLayerConfig,
    ModelLicenseError,
    ProjectSpec,
    SceneSpec,
    TTSEngineTier,
    WordTimestamp,
    assert_model_allowed,
)


def test_word_timestamp_rejects_inverted_interval() -> None:
    with pytest.raises(ValidationError):
        WordTimestamp(word="hello", start=2.0, end=1.5)


def test_project_spec_validates_multi_scene_payload() -> None:
    project = ProjectSpec(
        title="Launch Demo",
        aspect_ratio=AspectRatio.RATIO_9_16,
        scenes=[
            SceneSpec(
                scene_id="scene-1",
                order_index=0,
                script_text="Welcome to AvatarForge cloud studio.",
                voice_id="voice-en-pro",
                tts_engine=TTSEngineTier.COSYVOICE,
                avatar=AvatarLayerConfig(
                    avatar_id="avatar-maya",
                    engine_tier=AvatarEngineTier.MUSETALK,
                    framing="circle",
                ),
            )
        ],
    )
    assert project.scenes[0].avatar is not None
    assert project.scenes[0].avatar.framing == "circle"


def test_model_license_guard_enforces_commercial_default() -> None:
    spec = assert_model_allowed("cosyvoice", allow_non_commercial=False)
    assert spec.license_name == "Apache-2.0"

    musetalk = assert_model_allowed("musetalk", allow_non_commercial=False)
    assert musetalk.license_name == "MIT"

    with pytest.raises(ModelLicenseError):
        assert_model_allowed("f5_tts", allow_non_commercial=False)

    gated_allowed = assert_model_allowed("f5_tts", allow_non_commercial=True)
    assert gated_allowed.model_id == "f5_tts"
