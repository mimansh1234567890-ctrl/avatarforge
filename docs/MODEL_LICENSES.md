# Model Licensing Matrix (`ModelLicenseGuard`)

| Component | Model | Upstream License | Default SaaS Status (`ALLOW_NON_COMMERCIAL_MODELS=false`) | Notes |
|---|---|---|---|---|
| TTS & Voice Cloning | CosyVoice 2 / 3 | Apache-2.0 | **Enabled (Default)** | Zero-shot 3s cloning, multilingual, commercial-safe |
| Fast CPU Draft TTS | Kokoro-82M ONNX | Apache-2.0 | **Enabled (Draft Mode)** | Used for free preview / local CPU fallback |
| Forced Alignment | WhisperX (`wav2vec2`) | BSD-2-Clause | **Enabled (Default)** | Word-level caption & lip-sync timing |
| Lip-Sync (Fast/Real-Time) | MuseTalk v1.5 | MIT | **Enabled (Default)** | 256x256 face crop, ~30+ FPS on L4/4090 |
| Stem Separation | Demucs | MIT | **Enabled (Default)** | Separates vocals from BGM for dubbing |
| Real-Time Streaming | LiveKit + Pipecat + Openspline | Apache-2.0 / BSD-2 | **Enabled (Default)** | WebRTC SFU + real-time frame pipeline |
| Alpha Matting | RobustVideoMatting (RVM) | GPL-3.0 (Sidecar Boundary) | **Isolated Container** | Executed as standalone CLI/HTTP microservice boundary |
| High-Res Lip-Sync | LatentSync 1.6 | Apache-2.0 / Check Weights | **Flag-Gated** | Verify specific checkpoint license before enabling in prod |
| Expressive TTS | F5-TTS | MIT Code / CC-BY-NC Weights | **Flag-Gated (`false`)** | CC-BY-NC-4.0 weights restrict commercial SaaS unless fine-tuned cleanly |
| Gesture Avatar | EchoMimic V2/V3 | Apache-2.0 / Check Sub-weights | **Flag-Gated** | Verify base video model weights license before enabling |
| Cinema DiT Avatar | Hallo3 / Wan2.2-S2V | Apache-2.0 / Check Terms | **Flag-Gated** | High VRAM (A100/H100) + weight terms verification required |
