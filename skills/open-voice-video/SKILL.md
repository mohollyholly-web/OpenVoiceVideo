---
name: open-voice-video
description: Turn narration and optional scene artwork into a vertical video with authorized local voice cloning on Apple Silicon, segment-aligned subtitles, and optional randomly selected openly licensed background music. Use for short-video production, narration testing, or reproducible local video workflows.
license: MIT
compatibility: Apple Silicon macOS for MLX synthesis; Python 3.12 and FFmpeg. Rendering can run on Linux with existing audio. Network required for first model download and online music discovery.
metadata:
  version: '0.1.0-alpha'
---

# OpenVoiceVideo

1. Ask for or use the supplied narration, split it into short natural clauses, and map each clause to a scene. Save a UTF-8 JSON manifest following `assets/project.json`. The user may supply scene artwork; otherwise the renderer generates a notebook-style layout. Do not turn the entire text into a single block of subtitles.
2. Use a voice sample the speaker has authorized for this use. Keep it and its exact transcript outside the repository. Do not send it to music services or publish it. Confirm the transcript matches the reference. Preserve original files.
3. On Apple Silicon, run `bash scripts/setup.sh` from the skill directory if the environment is absent. Reuse a working environment via `OVV_PYTHON`. Generate a short sample first using `scripts/voice_clone.py`. Only continue if the actual WAV exists and the speaker approves its sound. See `references/technical-notes.md` for known failures.
4. Run `scripts/render_video.py` with the manifest, reference audio, reference transcript file, and a new output directory. Pass `--bgm auto` when randomized music is wanted; online discovery is experimental. `--bgm none` is explicit silence. Do not silently substitute unlicensed music. For an existing authorized BGM pass `--bgm-file` and `--credit-file` instead. Preserve attribution in the output and publication description.
5. Check generated WAV, SRT, MP4, frame dimensions, duration and actual playback. Subtitle timing is segment-level, not word-level. Never report completion without artifacts. Do not treat audio quality, music suitability or successful publication as proven by exit status.
6. Report warnings and unverified functionality. Never delete unrelated caches or grant Full Disk Access as part of setup. Use `references/technical-notes.md` for troubleshooting; review historical experiments in the repository if needed.

Example from the repository root (after setup):

```bash
skills/open-voice-video/.venv/bin/python skills/open-voice-video/scripts/render_video.py \
  --project examples/project.json --ref-audio /path/to/reference.wav \
  --ref-text-file /path/to/reference.txt --out /path/to/new-output --bgm auto
```
