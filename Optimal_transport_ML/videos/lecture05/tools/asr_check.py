"""Transcribe every narration clip with a speech recogniser and compare it with the script.

usage: python tools/asr_check.py [KEY ...]      (pip install faster-whisper)
Writes asr_report.json and prints the clips that differ most. Most differences are harmless formatting
("65 percent" vs "65%", "centre" vs "center"); look for real ones: a name or acronym read wrongly, a letter
symbol misheard ("a" read as the article), a word dropped. Fix those with TTS_FIX in narration.py."""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from narration import NARRATION, number_words  # noqa: E402

model = WhisperModel(os.environ.get("ASR_MODEL", "small.en"), device="cpu", compute_type="int8",
                     download_root=os.environ.get("ASR_MODEL_DIR"))


def words(s):
    """Lower case, numbers as words, no punctuation: "73%" and "seventy-three percent" compare equal."""
    s = s.replace("%", " percent")
    s = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+", lambda m: " " + number_words(m.group(0)) + " ", s)
    return re.sub(r"[^a-z ]", " ", s.lower().replace("-", " ")).split()


def wer(ref, hyp):
    d = np.zeros((len(ref) + 1, len(hyp) + 1), int)
    d[:, 0], d[0, :] = range(len(ref) + 1), range(len(hyp) + 1)
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    return d[-1, -1] / max(len(ref), 1)


report = []
for key in sys.argv[1:] or list(NARRATION):
    x, sr = sf.read(HERE / "voice" / f"{key}.wav", dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    g = np.gcd(16000, sr)
    x = resample_poly(x, 16000 // g, sr // g).astype(np.float32)   # the recogniser expects 16 kHz
    segs, _ = model.transcribe(x, language="en", beam_size=1)
    hyp = " ".join(s.text for s in segs).strip()
    report.append({"key": key, "wer": round(wer(words(NARRATION[key]), words(hyp)), 3),
                   "said": hyp, "script": NARRATION[key]})
    print(f"{key:20s} {report[-1]['wer']:.2f}", flush=True)
(HERE / "asr_report.json").write_text(json.dumps(report, indent=1))
print("median word error rate", float(np.median([r["wer"] for r in report])))
for r in sorted(report, key=lambda r: -r["wer"])[:15]:
    print(f"\n{r['key']} {r['wer']:.2f}\n  script: {r['script']}\n  heard:  {r['said']}")
