"""
Synthesise the voice-over clips with Kokoro-82M (open-weight TTS, Apache-2.0) through kokoro-onnx.

    pip install kokoro-onnx soundfile
    # model files (about 350 MB), e.g. from https://huggingface.co/fastrtc/kokoro-onnx :
    #   kokoro-v1.0.onnx  voices-v1.0.bin   -> put them in $KOKORO_DIR (default: ./models)
    python make_voice.py

Writes voice/<key>.wav for every entry of narration.NARRATION and voice/durations.json, which
ot_explainer.py reads to time each beat. Clips whose text, voice and speed are unchanged are kept.
"""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from narration import NARRATION, tts_text

HERE = Path(__file__).resolve().parent
MODEL_DIR = Path(os.environ.get("KOKORO_DIR", HERE / "models"))
OUT = HERE / "voice"
VOICE = os.environ.get("VOICE", "af_heart")
SPEED = float(os.environ.get("SPEED", "1.15"))


def trim(samples, sr, thresh=0.012, head=0.03, tail=0.12):
    loud = np.flatnonzero(np.abs(samples) > thresh * np.abs(samples).max())
    a = max(loud[0] - int(head * sr), 0)
    b = min(loud[-1] + int(tail * sr), len(samples))
    return samples[a:b]


def main():
    OUT.mkdir(exist_ok=True)
    index_path = OUT / "durations.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    tts = None
    for key, text in NARRATION.items():
        spoken = tts_text(text)
        digest = hashlib.sha1(f"{VOICE}|{SPEED}|{spoken}".encode()).hexdigest()[:12]
        wav = OUT / f"{key}.wav"
        if index.get(key, {}).get("hash") == digest and wav.exists():
            continue
        if tts is None:
            tts = Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))
        samples, sr = tts.create(spoken, voice=VOICE, speed=SPEED, lang="en-us")
        samples = trim(np.asarray(samples, dtype=np.float32), sr)
        samples = 0.89 * samples / np.abs(samples).max()
        sf.write(wav, samples, sr, subtype="PCM_16")
        index[key] = {"duration": round(len(samples) / sr, 3), "hash": digest}
        print(f"{key:12s} {index[key]['duration']:5.2f}s  {spoken}")
    for key in list(index):
        if key not in NARRATION:
            del index[key]
    index_path.write_text(json.dumps(index, indent=1))
    total = sum(v["duration"] for v in index.values())
    print(f"{len(index)} clips, {total:.1f}s of speech")


if __name__ == "__main__":
    main()
