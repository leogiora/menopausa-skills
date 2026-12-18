"""Find hidden retakes: Whisper over the whole file merges a repeated phrase into one long word (IMG_5087: "Então já marca
a sua amiga, entra na comunidade" said twice -> one 2.6 s "comunidade,"). Transcribe phrase by phrase (chunks split at
the pauses of the breaths.py speech mask) and flag n-grams that repeat close together, plus over-long words.

  python retakes.py <video> [--model large-v3]
"""
import argparse, re, subprocess

import numpy as np
from faster_whisper import WhisperModel
from scipy.signal import butter, sosfilt

ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--model", default="large-v3")
a = ap.parse_args()
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float)
hop = 160
env = lambda y: 20 * np.log10(np.sqrt(np.convolve(y ** 2, np.ones(hop) / hop, "valid")[::hop]) + 1)
full, hf = env(x), env(sosfilt(butter(4, [3500, 7800], "bandpass", fs=16000, output="sos"), x))
p10, p50, h10, h50 = np.percentile(full, 10), np.percentile(full, 50), np.percentile(hf, 10), np.percentile(hf, 50)
sp = (full > max(p10 + 12, p50 - 10)) | ((hf > max(h10 + 19, h50 + 6)) & (hf > full - 8))
# chunks = speech runs separated by pauses >= 0.12 s
chunks, i, n = [], 0, len(sp)
while i < n:
    if sp[i]:
        j = i
        while j < n and (sp[j] or (j + 12 < n and sp[j:j + 12].any())):
            j += 1
        chunks.append((max(0, i / 100 - 0.08), min(n / 100, j / 100 + 0.1)))
        i = j
    i += 1
m = WhisperModel(a.model, device="cpu", compute_type="int8")
words = []
for c0, c1 in chunks:
    au = (x[int(c0 * 16000):int(c1 * 16000)] / 32768).astype(np.float32)
    segs, _ = m.transcribe(au, language="pt", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    ws = [(w.word.strip(), round(c0 + w.start, 2), round(c0 + w.end, 2)) for s in segs for w in s.words]
    print(f"{c0:6.2f}-{c1:6.2f} | " + " ".join(w for w, _, _ in ws))
    words += ws
norm = [re.sub(r"[^\wà-ú]", "", w.lower()) for w, _, _ in words]
print("\nREPEATS (same 3+ words again within 12 s):")
for k in (6, 5, 4, 3):
    for i in range(len(norm) - k):
        for j in range(i + k, min(len(norm) - k, i + 40)):
            if norm[i:i + k] == norm[j:j + k] and words[j][1] - words[i][1] < 12:
                print(f"  {k}w  {words[i][1]:.2f} '{' '.join(w for w, _, _ in words[i:i + k])}'  again at {words[j][1]:.2f}")
print("\nLONG WORDS (> 1.0 s):", [(w, s, e) for w, s, e in words if e - s > 1.0])
