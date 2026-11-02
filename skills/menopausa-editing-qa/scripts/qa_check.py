"""Objective QA of a render against editing-profile.json (only what can be measured).

python qa_check.py <render.mp4> --format F2_selfie_educativo --profile <brand>/editing-profile.json

Prints the measured metrics, the format's expected ranges and the deviations. The 0-100 score
is assigned by the reviewer with timecodes; this script only provides the evidence.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "menopausa-reference-analyzer", "scripts"))
from analyze_video import analyze  # noqa: E402


def in_range(value, rng):
    if value is None or rng is None:
        return None
    lo, hi = (rng, rng) if isinstance(rng, (int, float)) else rng
    return lo * 0.8 <= value <= hi * 1.2  # ponytail: ±20% tolerance, tighten once approvals accumulate


def check(m, fmt, audio_cfg):
    out = []
    shot_med = (m.get("shot_seconds") or {}).get("median")
    for name, val, rng in [("cuts_per_10s", m["cuts_per_10s"], fmt.get("cuts_per_10s")),
                           ("shot_median_s", shot_med, fmt.get("shot_median_s")),
                           ("duration_s", m["duration"], fmt.get("duration_s"))]:
        ok = in_range(val, rng)
        out.append({"metric": name, "value": val, "expected": rng, "ok": ok})
    if fmt.get("single_long_take"):
        longest = (m.get("shot_seconds") or {}).get("max")
        out.append({"metric": "longest_take_s", "value": longest, "expected": ">= 40", "ok": longest is not None and longest >= 40})
    loud = m.get("loudness") or {}
    tp = loud.get("true_peak_dbfs")
    out.append({"metric": "true_peak_dbtp", "value": tp, "expected": "<= -1.0", "ok": tp is not None and tp <= -1.0})
    target = audio_cfg.get("target_lufs") or -14  # default genérico (não calibrado)
    lufs = loud.get("integrated_lufs")
    out.append({"metric": "integrated_lufs", "value": lufs, "expected": f"{target} ±2 ({'marca' if audio_cfg.get('target_lufs') else 'default genérico'})",
                "ok": lufs is not None and abs(lufs - target) <= 2})
    return out


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        fake = {"cuts_per_10s": 2.0, "duration": 90, "shot_seconds": {"median": 3.0, "max": 10},
                "loudness": {"integrated_lufs": -14.5, "true_peak_dbfs": -1.5}}
        r = {x["metric"]: x["ok"] for x in check(fake, {"cuts_per_10s": [1.1, 3.0], "shot_median_s": [1.5, 4.1], "duration_s": [84, 95]}, {})}
        assert all(r.values()), r
        r = {x["metric"]: x["ok"] for x in check(fake, {"single_long_take": True}, {})}
        assert r["longest_take_s"] is False
        print("self-check ok"); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--format", required=True); ap.add_argument("--profile", required=True)
    a = ap.parse_args()
    prof = json.load(open(a.profile, encoding="utf-8"))
    m = analyze(a.video)
    res = check(m, prof["formats"][a.format], prof.get("audio", {}))
    print(json.dumps({"format": a.format, "checks": res, "cuts": m["cuts"]}, ensure_ascii=False, indent=2))
