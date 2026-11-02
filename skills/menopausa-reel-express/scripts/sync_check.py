"""A/V sync check of final.mp4 against the source: for sample words, find the source->output offset of the
audio (cross-correlation) and of the picture (best-matching frame). Both must agree with the EDL mapping."""
import json, subprocess, sys
import numpy as np, cv2

OUT = sys.argv[1] if len(sys.argv) > 1 else "final.mp4"
D = json.load(open("data.json", encoding="utf-8"))
SRC = D["src"]
SPLITS = [tuple(x) for x in json.load(open("splits.json"))]  # written by gen_comp.py
R, C = D["ranges"], [0.0] + D["cuts_out"]


def pcm(f, a, d, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", f, "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float)


def frame(f, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", f, "-frames:v", "1", "-vf", "scale=135:240",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(240, 135).astype(float)


rows = []
for i in range(0, len(R), 2):  # even segments: no punch-in, so frames are comparable 1:1
    s, e = R[i]
    if e - s < 2.0:
        continue
    so = s + (e - s) / 2; oo = C[i] + (so - s)          # mid-segment, mapped to output time
    split = any(sp_a <= oo < sp_b for sp_a, sp_b in SPLITS)
    # audio: offset of the voice inside the output around oo
    a = pcm(SRC, so - 0.5, 1.0); b = pcm(OUT, oo - 0.7, 1.4)
    cc = np.correlate(b - b.mean(), a - a.mean(), "valid"); lag_a = (np.argmax(cc) / 16000) - 0.2
    # picture: which source frame (+-6 frames) matches the output frame at oo
    if split:
        lag_v = None
    else:
        fo = frame(OUT, oo)
        errs = [(np.mean(np.abs(frame(SRC, so + k / 30) - fo)), k) for k in range(-6, 7)]
        lag_v = -min(errs)[1] / 30
    rows.append((i, round(oo, 2), round(lag_a * 1000), None if lag_v is None else round(lag_v * 1000)))
for i, oo, la, lv in rows:
    print(f"seg {i:2d} @ {oo:6.2f}s  audio offset {la:+5d} ms  video offset {'  (split)' if lv is None else f'{lv:+5d} ms'}")
