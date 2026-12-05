# Technical notes / 故障处理

- Python 3.12 + MLX-Audio 0.6.9 was used in the original Mac run. Setup pins MLX-Audio, not every transitive package; compatibility with later releases is not guaranteed. First run can download a large checkpoint. `--offline` is only appropriate after the required model files are cached.
- Base clones from `ref_audio` + exact `ref_text`; VoiceDesign invents a voice from description and CustomVoice uses preset speakers. `Voice: None` is expected for a reference-driven Base model. Verify actual WAV existence, size, playback and voice quality.
- HF unauthenticated rate-limit warnings and a Transformers model-type warning did not prevent the original run. Other warnings are not automatically harmless.
- If Python reports `can't open file ... [Errno 2]`, verify script path with `ls` or drag the file into Terminal. Do not reinstall MLX to fix a missing script.
- If `github.io` returns ERR_CONNECTION_CLOSED, use another official endpoint or model card. A proxy issue is a hypothesis, not a confirmed cause. Never disable certificate validation.
- For macOS protected app data, `du` can undercount unreadable directories. Do not infer emptiness from reported KB. Disk cleanup is unrelated to this skill and setup must never delete models or apps automatically. Full Disk Access expands access to protected data and is unnecessary for ordinary rendering.
- Keep subtitles to two lines. Frame timings are padded to 24-fps boundaries; this is sentence/segment-level timing, not ASR word alignment. User review required. Split an overloaded scene or supply custom artwork.
- Auto BGM is experimental: Commons API search, license allowlist, author/source record, bounded downloads, randomized cache fallback, ducking. Metadata and keywords do not guarantee rights or instrumental quality. Review the chosen track; include attribution and changes in the publication. Use `--bgm none` if no suitable track can be found.

Upstream references: https://agentskills.io/specification ; https://github.com/Neywa-Labs/mlx-audio ; https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit ; https://www.mediawiki.org/wiki/API:Imageinfo ; https://ffmpeg.org/ffmpeg-filters.html
