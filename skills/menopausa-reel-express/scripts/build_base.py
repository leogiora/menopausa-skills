"""Stage 1: breath cuts -> base.mp4 (alternating punch-in) + data.json for the motion composition.

Cuts come from transcript gaps >= 0.30 s, snapped to the quiet part of the audio envelope (never inside a word).
data.json carries words in output time, the segment map and the face track, so the HyperFrames layer and the
audio mix are driven by the same timings.

Run from the project's edit/ folder:
  python build_base.py <source.MOV> [--drop 5.22-5.84,49.93-50.19]
Transcribes with ElevenLabs Scribe (video-use) when transcripts/<name>.json is missing. --drop removes retakes or
stutters by source time (find them in takes_packed.md).
"""
import argparse, json, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

EDIT = Path.cwd()
SRC = None  # set in main()
sys.path.insert(0, str(Path.home() / ".claude/skills/video-use/helpers"))
import render  # noqa: E402

GAP = 0.30            # transcript gap that counts as a breath
QUIET_DB = 48         # envelope floor (this take: silence 28-45, speech 55-75)
KEEP_BEFORE, KEEP_AFTER = 0.05, 0.08
PUNCH = 1.12
DROP = []  # manual removals (source seconds), from --drop
W, H = 1080, 1920


def envelope(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(SRC),
                          "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float)
    return [20 * np.log10(np.sqrt(np.mean(x[i:i + 160] ** 2)) + 1) for i in range(0, len(x) - 160, 160)]


def words():
    d = json.load(open(EDIT / f"transcripts/{SRC.stem}.json", encoding="utf-8"))
    return [w for w in d["words"] if w.get("type") == "word"]


def cut_ranges():
    ws = words()
    cuts = list(DROP)
    for p, n in zip(ws, ws[1:]):
        if n["start"] - p["end"] < GAP:
            continue
        env = envelope(p["end"], n["start"])
        quiet = [i for i, v in enumerate(env) if v < QUIET_DB]
        if not quiet:
            continue
        a = p["end"] + quiet[0] * 0.01 + KEEP_AFTER
        b = p["end"] + quiet[-1] * 0.01 - KEEP_BEFORE
        if b - a >= 0.12:
            cuts.append((a, b))
    cuts.sort()
    keep, t = [], max(0.0, ws[0]["start"] - 0.12)
    for a, b in cuts:
        if a > t:
            keep.append((round(t, 3), round(a, 3)))
        t = max(t, b)
    keep.append((round(t, 3), round(ws[-1]["end"] + 0.35, 3)))
    # snap to the 30 fps frame grid so every segment is a whole number of frames (no A/V drift after concat)
    keep = [(round(a * 30) / 30, round(b * 30) / 30) for a, b in keep]
    return [(round(a, 4), round(b, 4)) for a, b in keep if b > a]


def to_out(t, ranges, durs):
    """durs: real segment lengths after extraction (ffmpeg can add a frame), so offsets match base.mp4 exactly."""
    off = 0.0
    for (s, e), d in zip(ranges, durs):
        if s <= t <= e:
            return round(off + t - s, 3)
        off += d
    return None


def frames(p):
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames",
                               "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def face_track(base, fps=5):
    """Haar face boxes in output coords, (t, x0, y0, x1, y1), hairline..chin with margin."""
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cap = cv2.VideoCapture(str(base)); vfps = cap.get(cv2.CAP_PROP_FPS); step = max(1, round(vfps / fps))
    track, last, i = [], None, 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if i % step == 0:
            g = cv2.cvtColor(cv2.resize(frame, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
            faces = det.detectMultiScale(g, 1.1, 5, minSize=(110, 110))
            if len(faces):
                x, y, w, h = [int(v) * 2 for v in max(faces, key=lambda f: f[2] * f[3])]
                last = (x - 0.05 * w, y - 0.15 * h, x + 1.05 * w, y + 1.08 * h)
            if last:
                track.append([round(i / vfps, 2), *[round(v) for v in last]])
        i += 1
    cap.release()
    return track


# approved vivid grade (IMG_4837, 11/11/2026): more saturation/contrast, mids cooled so skin stays natural
GRADE = "eq=contrast=1.08:saturation=1.2:gamma=0.97:brightness=0.01,colorbalance=rm=-0.035:gm=-0.005:bm=0.02:rs=-0.01,unsharp=5:5:0.35"


def main():
    global SRC
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--drop", default="")
    ap.add_argument("--nograde", action="store_true", help="skip the approved vivid grade")
    ap.add_argument("--nocut", action="store_true", help="footage already edited: one range, no breath cuts, no punch-in")
    ap.add_argument("--nopunch", action="store_true", help="no alternating punch-in on the cuts (stories 'só corte')")
    a = ap.parse_args()
    SRC = Path(a.src).resolve()
    DROP.extend(tuple(map(float, r.split("-"))) for r in a.drop.split(",") if r)
    if not (EDIT / f"transcripts/{SRC.stem}.json").exists():
        h = Path.home() / ".claude/skills/video-use/helpers"
        subprocess.run([sys.executable, "-X", "utf8", str(h / "transcribe.py"), str(SRC), "--edit-dir", str(EDIT), "--language", "pt"], check=True)
        subprocess.run([sys.executable, "-X", "utf8", str(h / "pack_transcripts.py"), "--edit-dir", str(EDIT)])
    if a.nocut:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(SRC)],
                                   capture_output=True, text=True).stdout)
        ranges = [(0.0, round(int(dur * 30) / 30, 4))]
        for d0, d1 in sorted(DROP):  # --nocut + --drop: keep everything except the named stumbles (IMG_4867)
            r0, r1 = ranges.pop()
            ranges += [(r0, round(int(d0 * 30) / 30, 4)), (round(-(-d1 * 30 // 1) / 30, 4), r1)]
    else:
        ranges = cut_ranges()
    ranges = [r for r in ranges if r[1] - r[0] > 0.05]  # a drop that runs to the end leaves an empty tail range
    segs = []
    for i, (s, e) in enumerate(ranges):
        zoom = f"crop=iw/{PUNCH}:ih/{PUNCH}:(iw-ow)/2:(ih-oh)*0.3,scale=1080:1920" if i % 2 and not a.nopunch else ""
        p = EDIT / f"clips_graded/seg_{i:02d}.mp4"
        vf = ",".join(x for x in (zoom, "" if a.nograde else GRADE) if x)
        render.extract_segment(SRC, s, e - s, vf, p, preview=False, rate="30")
        segs.append(p)
    base = EDIT / "base.mp4"
    render.concat_segments(segs, base, EDIT)
    durs = [frames(p) / 30 for p in segs]
    total = round(sum(durs), 3)

    ws = [{"text": w["text"], "start": to_out(w["start"], ranges, durs), "end": to_out(w["end"], ranges, durs), "src": w["start"]}
          for w in words()]
    ws = [w for w in ws if w["start"] is not None and w["end"] is not None]
    data = {"src": str(SRC), "total": total, "ranges": ranges, "cuts_out": [round(sum(durs[:i + 1]), 3) for i in range(len(durs) - 1)],
            "words": ws, "face": face_track(base)}
    (EDIT / "words_out.txt").write_text(  # authoring view for beats.json: output time + word, one phrase per line
        "".join(("\n" if k and w["start"] - ws[k - 1]["end"] > 0.3 else " ") + f'{w["start"]:.2f} {w["text"]}' for k, w in enumerate(ws)).strip() + "\n",
        encoding="utf-8")
    (EDIT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    src_len = ranges[-1][1] - ranges[0][0]
    assert abs(total - float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(base)], capture_output=True, text=True).stdout)) < 0.05
    print(f"ok: {len(ranges)} segments, {total:.2f}s (from {src_len:.2f}s, -{src_len - total:.2f}s of breaths), "
          f"{len(data['face'])} face samples, max face bottom {max(f[4] for f in data['face'])}")


if __name__ == "__main__":
    main()
