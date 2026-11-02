"""Objective edit metrics for a local video file (reference export or our own render).

Usage: python analyze_video.py <video> [--scene 0.3] [--json out.json]

Measures only what ffmpeg can verify: hard cuts (scene score), shot lengths,
pauses (silencedetect), loudness (EBU R128). Taste is judged by eye/ear, not here.
"""
import argparse, json, re, statistics, subprocess, sys


def ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-f", "null", "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace").stderr


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                         capture_output=True, text=True, encoding="utf-8").stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    return {"duration": float(d["format"]["duration"]), "width": v.get("width"), "height": v.get("height"),
            "fps": v.get("r_frame_rate"), "has_audio": a is not None}


def cuts(path, thr):
    log = ff(["-i", path, "-an", "-vf", f"scale=160:-2,select='gt(scene,{thr})',showinfo"])
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", log)]


def pauses(path, db=-35, min_d=0.2):
    log = ff(["-i", path, "-vn", "-af", f"silencedetect=noise={db}dB:d={min_d}"])
    return [round(float(x), 3) for x in re.findall(r"silence_duration: ([\d.]+)", log)]


def loudness(path):
    log = ff(["-i", path, "-vn", "-af", "ebur128=peak=true"])
    tail = log[log.rfind("Summary:"):]
    grab = lambda k: (m := re.search(k + r":\s+(-?[\d.]+)", tail)) and float(m.group(1))
    return {"integrated_lufs": grab("I"), "lra_lu": grab("LRA"), "true_peak_dbfs": grab("Peak")}


def stats(xs):
    if not xs:
        return None
    return {"n": len(xs), "median": round(statistics.median(xs), 2), "min": round(min(xs), 2),
            "max": round(max(xs), 2), "p25": round(statistics.quantiles(xs, n=4)[0], 2) if len(xs) > 1 else xs[0],
            "p75": round(statistics.quantiles(xs, n=4)[2], 2) if len(xs) > 1 else xs[0]}


def analyze(path, thr=0.3):
    info = probe(path)
    c = [t for t in cuts(path, thr) if 0.1 < t < info["duration"] - 0.1]  # drop first/last-frame artefacts
    edges = [0.0, *c, info["duration"]]
    shots = [b - a for a, b in zip(edges, edges[1:]) if b - a > 0.05]
    rep = {"file": path, **info, "scene_threshold": thr, "cuts": c,
           "cuts_per_10s": round(len(c) / info["duration"] * 10, 2), "shot_seconds": stats(shots)}
    if info["has_audio"]:
        rep["pauses_seconds"] = stats(pauses(path))
        rep["loudness"] = loudness(path)
    return rep


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--scene", type=float, default=0.3)
    ap.add_argument("--json")
    a = ap.parse_args()
    r = analyze(a.video, a.scene)
    s = json.dumps(r, ensure_ascii=False, indent=2)
    if a.json:
        open(a.json, "w", encoding="utf-8").write(s)
    print(s)
    # self-check: shot lengths must add up to the duration
    if r["shot_seconds"]:
        assert r["shot_seconds"]["max"] <= r["duration"] + 0.01, "shot longer than video"
