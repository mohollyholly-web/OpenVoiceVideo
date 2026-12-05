# Verification matrix / 验证报告

Historical evidence (Dec 5, 2026): M5 Mac user confirmed Qwen3-TTS Base reference-voice test, inspected both WAV files, gave positive feedback on episode-specific production. No final local MP4 was received independently. The generalized alpha is a separate implementation.

| Check | Evidence |
|---|---|
| Python syntax | compileall passes in Linux test environment |
| Setup shell syntax | bash -n passes; actual macOS setup not exercised here |
| Commons metadata allowlist | Synthetic fixture accepts CC BY 4.0 and rejects CC BY-NC 4.0 |
| Rendering with existing audio | Offline synthetic tones: two scenes, three captions, 1080x1920 H.264/AAC MP4 |
| BGM mixing | Local synthetic tone loop, fades, ducking and mix; MP4 and credit JSON generated |
| Duration | ffprobe duration differs from combined WAV by less than 0.15 s in fixture |
| Real online BGM search/download | Not run successfully on target Mac; pending |
| Generalized clone pipeline and installer | Not run on target Mac; pending |
| Word-level timing, all fonts, visual quality, music suitability | Not established |

Reproduce offline test on a machine with Python, Pillow, NumPy, SciPy, SoundFile, FFmpeg + ffprobe, and a CJK font: `python tests/smoke.py`. Synthetic tones are test fixtures only, not realistic narration or published example music. No personal recording was used. 
