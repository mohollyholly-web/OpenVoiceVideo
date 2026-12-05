# OpenVoiceVideo

**Your words, your authorized voice, your machine.**

开源本地短视频制作 Agent Skill。Apple Silicon Mac 使用 Qwen3-TTS / MLX，按实际语音片段长度同步字幕，使用 FFmpeg 合成竖屏视频。可选联网随机开放授权配乐。No paid API required for the implemented workflow; initial downloads, storage and network access are still needed.

> **0.1.0-alpha:** 原始专用版声音克隆在 M5 Mac 上实测通过；这个重构版需要独立验收。在线自动选曲尚未在目标机器验证，搜索关键词不能保证音乐一定适合内容。字幕为片段级而非逐字对齐。不要将下载成功等同于音乐版权已完全清除。

## 使用 / Quick start

```bash
bash skills/open-voice-video/scripts/setup.sh
```

将自己的授权录音和逐字转写保存在仓库外。可用 `afconvert -f WAVE -d LEI16 input.m4a reference.wav` 转换。先生成短段，试听通过再继续：

```bash
PY=skills/open-voice-video/.venv/bin/python
$PY skills/open-voice-video/scripts/voice_clone.py --ref-audio /path/to/reference.wav --ref-text-file /path/to/reference.txt --text '今天分享一个小经验。' --out /path/to/sample
$PY skills/open-voice-video/scripts/render_video.py --project examples/project.json --ref-audio /path/to/reference.wav --ref-text-file /path/to/reference.txt --out /path/to/output --bgm auto
```

已有虚拟环境可 `OVV_PYTHON=/path/to/.venv/bin/python bash skills/open-voice-video/scripts/setup.sh`，并将上面的 `PY` 指向该环境。若不想联网选曲，使用 `--bgm none`；若有已获授权的音乐，传入 `--bgm-file` 和 `--credit-file`（JSON 含 title, author, license, source, license_url）。在线选曲仅将许可元数据作为初筛，发布前检查来源、授权、署名、内容适配。自动配乐失败时不会偷偷使用无授权音乐。

Use `--audio-dir` with sequential `001.wav`, `002.wav` etc. instead of reference input to render already recorded audio. Optional scene `image` paths are relative to the project manifest and should be user-owned or licensed. Set `--font` if the default CJK font is unavailable. Result: `video.mp4`, `narration.wav`, `captions.srt`, and when applicable `music-credit.json`.

## Agent Skills

Load the directory `skills/open-voice-video/` into a compatible agent host. Host-specific installation and local execution support vary; the skill does not grant access to the user's machine.

## Research and reproducibility

- [中文研发日记 / Chinese development record](experiments/2026-12-05.zh.md)
- [English development record](experiments/2026-12-05.en.md)
- [Sanitized terminal evidence](logs/2026-12-05.txt)
- [Troubleshooting](skills/open-voice-video/references/technical-notes.md)
- [Test status](docs/verification.md)
- [Roadmap](ROADMAP.md)

## Privacy and licensing

The code is proposed under MIT; project owner should review license and authorship before publication. No private reference voice, raw personal chat history, unpublished personal video, or downloaded music is included. Third-party components retain their own licenses. See [THIRD_PARTY.md](THIRD_PARTY.md). Only clone voices with authorization; keep voice assets outside the repository. Do not enable Full Disk Access or remove apps just to install this project.
