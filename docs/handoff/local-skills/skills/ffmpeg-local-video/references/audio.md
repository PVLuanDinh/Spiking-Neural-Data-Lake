# Audio and transcription

## What works today, with no install

`video_prep.sh --audio` writes `audio16k.wav`: 16 kHz, mono, `pcm_s16le` — exactly
what every whisper variant expects.

```bash
ffmpeg -hide_banner -loglevel warning -y -i INPUT.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le audio16k.wav
```

Verified on the ground-truth clip: `pcm_s16le, 16000 Hz, 1 channel`, and a
stdlib DFT confirmed the 440 Hz test tone dominates (peak −17.8 dBFS, every other
candidate bin ≤ 0.1) — the plumbing genuinely moves signal, not just a valid header.

**Timestamp alignment:** the WAV came out 30.016 s against a 30.000 s video. That
16 ms is **trailing** encoder padding, not a leading offset — the AAC priming frame
(1,024 samples) is trimmed at the head, so audio starts aligned at t=0 and transcript
timestamps map directly onto video time. No offset correction needed.

## Transcription is NOT installed

`whisper` is not on PATH, and neither `whisper` nor `faster_whisper` is importable in
any Python here. **Do not write code that imports them.**

### Recommended install — faster-whisper in a dedicated venv

Kept outside every repo, mirroring how `.venv-scrapling` is isolated. Do **not**
install into `.venv-cu128`, `.venv-lake`, `.venv-scrapling`, `.venv-nengo`, or the
bare `python` on PATH (that one is a hermes-agent venv with no pip).

```bash
~\AppData\Local\Programs\Python\Python313\python.exe -m venv D:\AI-project\.venv-whisper
D:\AI-project\.venv-whisper\Scripts\python.exe -m pip install --upgrade pip
D:\AI-project\.venv-whisper\Scripts\python.exe -m pip install "faster-whisper>=1.2.1" "ctranslate2>=4.8.1"
D:\AI-project\.venv-whisper\Scripts\python.exe -m pip install nvidia-cublas-cu12
```

The CTranslate2 wheel is prebuilt for cp313-win_amd64 and already bundles
`cudnn64_9.dll`; only cuBLAS must be added, and it has a Windows wheel. No compiler
needed. Put the cuBLAS DLLs on the loader path before importing:

```python
import os
os.add_dll_directory(r"D:\AI-project\.venv-whisper\Lib\site-packages\nvidia\cublas\bin")
```

(A `$env:PATH` prepend may not suffice — since Python 3.8, Windows extension modules
do not resolve dependent DLLs from PATH by default. Both forms are given because the
resolution mechanism was **not** verified here.)

### Two non-negotiable settings on this GPU

This machine has an **RTX 5070 (sm_120 Blackwell)**, driver 591.86, ~9.9 GB free.

1. **`ctranslate2 >= 4.8.1`.** NVIDIA dropped IMMA kernels for sm_120, so
   `cublasGemmEx` fails when `n` is not a multiple of 4 — and Whisper's multilingual
   vocab is 51,865, which is not. CT2 4.6.2 disabled INT8 on Blackwell to fix the
   resulting `CUBLAS_STATUS_NOT_SUPPORTED` crash; 4.6.3 added CUDA 12.8; **4.8.1**
   fixed an uncatchable Windows `0xC0000094` process kill in `align()` reached
   precisely via the VAD + `word_timestamps` no-speech path this tool will hit.
2. **`compute_type="float16"`** — not `"auto"`, not `"int8_float16"`. INT8 is
   disabled on sm_120 so `"auto"` is at best pointless, and fp16 costs ~1 s per
   13 min of audio versus int8 anyway.

Default model **`large-v3-turbo`** (1,543 MB, ~2–3 GB VRAM at fp16). Fall back to
`large-v3` (2,944 MB) for low-resource languages or X→English translation, where
turbo's pruned 4-layer decoder measurably regresses.

### Smoke-test before trusting the GPU

```bash
D:\AI-project\.venv-whisper\Scripts\python.exe -c "import ctranslate2; print(ctranslate2.__version__, ctranslate2.get_cuda_device_count())"
```

Expect `4.8.1` and a non-zero device count. **If it returns 0 or throws, that is the
sm_120 risk materialising** — fall back to `device="cpu", compute_type="int8"`
(INT8 is fine on CPU; it is only disabled on Blackwell GPUs), which still beats
openai-whisper on CPU.

**None of the GPU claims above were verified on this machine** — nothing was
installed. `torch 2.11.0+cu128` reporting `cuda.is_available()==True` does **not**
transfer: CTranslate2 is an independent C++ runtime with its own kernels. The
evidence is strong but indirect. That is exactly why the smoke test and CPU fallback
are here.

## Honest behaviour notes

**No speech:** Whisper does *not* reliably return nothing. It was trained on 30 s
windows that essentially always contain speech, so on music or silence it commonly
**hallucinates** stock phrases ("Thank you.", "Subtitles by …"). Always run with
`vad_filter=True` and `condition_on_previous_text=False`. Zero segments is the
**good** outcome, not a failure.

**Non-English:** language detection runs on the **first 30 s only**, so a video
opening with music, silence, or an intro sting can be misdetected. Pass
`language="xx"` explicitly whenever known. Accuracy varies enormously by language.

**Rejected alternatives:** `openai-whisper` is strictly dominated (slowest, drags a
full torch, same weights). `whisper.cpp` is ruled out for GPU here — its prebuilt
Windows CUDA binaries stop at CUDA 12.4, while ggml needs 12.8 to emit Blackwell
(`120a-real`) code and ships no virtual arch above `90-virtual`, so native sm_120
kernels would require building from source with MSVC.
