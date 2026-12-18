"""Pause/breath cuts that never touch a word (17.11, IMG_5084/5085 — "tá cortando palavras").

Why the old ways failed: Whisper word times are ~0.15 s off (large-v3 early), a plain volume threshold misses quiet
fricatives (/s/ of "dias", "só") and soft word endings, and cutting with only 0.04-0.07 s of margin left the 30 ms
segment fades + frame rounding eating the edges of words. Gio talks with very short pauses, so most gaps are NOT
cuttable: only cut what is left after a generous margin of room tone on both sides.

Speech mask = full-band level above the noise floor OR 3.5-7.8 kHz level above its floor (catches s/f/x/ch).
A pause is a gap in the mask; cut = [gap start + MARGIN_OUT, gap end - MARGIN_IN], snapped INWARD to the 30 fps grid
(build_base floors/ceils the drop to frames), kept only if >= --min.

  python breaths.py <video> <transcript.json> [--extra a-b,c-d] [--min 0.12]
  -> prints the --drop list for: build_base.py <video> --nocut --drop <list>   (add --nopunch for "só corte")
"""
import argparse, json, math, subprocess

import numpy as np
from scipy.signal import butter, sosfilt

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("tr")
ap.add_argument("--min", type=float, default=0.12)
ap.add_argument("--out", type=float, default=0.10, help="room tone kept after a word ends (decay, releases)")
ap.add_argument("--inn", type=float, default=0.08, help="room tone kept before a word starts (plosive closures)")
ap.add_argument("--head", type=float, default=0.15); ap.add_argument("--tail", type=float, default=0.30)
ap.add_argument("--extra", default="", help="more drops a-b,c-d (retakes, errors, unused CTA)")
a = ap.parse_args()

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float)
hop = 160  # 10 ms
env = lambda y: 20 * np.log10(np.sqrt(np.convolve(y ** 2, np.ones(hop) / hop, "valid")[::hop]) + 1)
full = env(x)
hf = env(sosfilt(butter(4, [3500, 7800], "bandpass", fs=16000, output="sos"), x))
fl_full, fl_hf = np.percentile(full, 10), np.percentile(hf, 10)
# voiced speech: well above the floor AND near the talking level; inhales (full 45-52, HF a bit lower) stay out.
# unvoiced fricatives (s/f/x/ch): weak full-band but HF-dominant -> caught by the HF test. IMG_5084/5085/5087.
p50, p50h = np.percentile(full, 50), np.percentile(hf, 50)
loud = full > max(fl_full + 12, p50 - 10)
fric = (hf > max(fl_hf + 19, p50h + 6)) & (hf > full - 8)
speech = loud | fric
# hangover: bridge 1-2 frame dips inside words
for k in (1, 2):
    speech[k:] |= speech[:-k] & np.roll(speech, -k)[k:]
dur = len(speech) / 100
on = np.flatnonzero(speech)
first, last = on[0] / 100, (on[-1] + 1) / 100

def grid_in(t0, t1):  # snap inward to frames, nudged so build_base's floor/ceil keeps them
    f0, f1 = math.ceil(t0 * 30) / 30, math.floor(t1 * 30) / 30
    return (round(f0 + 0.002, 3), round(f1 - 0.002, 3)) if f1 - f0 >= a.min else None

drops = []
if first - a.head > 0.05:
    drops.append((0.0, round(math.floor((first - a.head) * 30) / 30 - 0.002, 3)))
i = on[0]
while i < on[-1]:
    if not speech[i]:
        j = i
        while not speech[j]:
            j += 1
        g = grid_in(i / 100 + a.out, j / 100 - a.inn)
        if g:
            drops.append(g)
        i = j
    i += 1
if dur - (last + a.tail) > 0.05:
    drops.append((round(math.ceil((last + a.tail) * 30) / 30 + 0.002, 3), round(dur + 1, 3)))
drops += [tuple(map(float, r.split("-"))) for r in a.extra.split(",") if r]
merged = []
for c0, c1 in sorted(drops):
    if merged and c0 <= merged[-1][1]:
        merged[-1] = (merged[-1][0], max(merged[-1][1], c1))
    else:
        merged.append((c0, c1))
drops = merged

d = json.load(open(a.tr, encoding="utf-8"))  # Whisper starts/ends that fall in a cut: move them out so captions keep the word
for w in d["words"]:
    for c0, c1 in drops:
        if c0 <= w["start"] < c1 + 0.04 and w["end"] > c1 + 0.04:
            w["start"] = round(c1 + 0.05, 3)
        if c0 - 0.04 < w["end"] <= c1 and w["start"] < c0 - 0.04:
            w["end"] = round(c0 - 0.05, 3)
json.dump(d, open(a.tr, "w", encoding="utf-8"), ensure_ascii=False)
mid = [c for c in drops if c[0] > 0 and c[1] < dur]
print(f"floor {fl_full:.0f}/{fl_hf:.0f} dB, speech {first:.2f}-{last:.2f}, {len(mid)} mid cuts ({sum(c1 - c0 for c0, c1 in mid):.2f}s)")
print(",".join(f"{c0}-{c1}" for c0, c1 in drops))
