"""Stage 3: voice (from the source, sample-accurate) + two-act music (ducked) + word-locked SFX -> final.mp4.

Act 1 (calm, informative) and act 2 (urgency/CTA) come from the team's music folder. Act 2 starts on the cut
nearest --act2, on a beat, aligned so the track's natural ending lands on the last frame.

Run from the project's edit/ folder (needs data.json, sfx_cues.json, motion.mp4):
  python mix.py --act2 51.2 [--music-a "Study Time.WAV"] [--music-b "Hip-Hop Upbeat.WAV"]
"""
import argparse, json, subprocess, sys
from pathlib import Path

EDIT = Path.cwd()
SKILL = Path(__file__).resolve().parent.parent
import os
# Trilhas da equipe: MENOPAUSA_ASSETS > pasta do Windows > ~/Menopausa Cancelada/01. Assets (Mac)
_CANDS = [Path(os.environ["MENOPAUSA_ASSETS"])] if os.environ.get("MENOPAUSA_ASSETS") else []
_CANDS += [Path(r"C:\Edição\1. Menopausa Cancelada\01. Assets"), Path.home() / "Menopausa Cancelada/01. Assets"]
ASSETS = next((p for p in _CANDS if p.exists()), _CANDS[0])
sys.path.insert(0, str(Path.home() / ".claude/skills/video-use/helpers"))
import render  # noqa: E402

D = json.load(open(EDIT / "data.json", encoding="utf-8"))
SRC = Path(D["src"])
TAIL = 0.0  # FB-20261210-01: no frozen tail
VIDEO_LAG = 1 / 30  # extracted segments start on the next frame: measured +1 frame vs the EDL (verify/sync_check.py)
TOTAL = D["total"] + TAIL
# measured per track (librosa): where act 1 enters, where act 2 ends naturally, act 2 beat grid
TRACKS = {"Study Time.WAV": {"in": 1.0}, "Chill.WAV": {"in": 0.5, "end": 121.9, "beat0": 0.07, "bpm": 86.1}, "Horizon Glow.WAV": {"in": 0.5},
          "Hip-Hop Upbeat.WAV": {"end": 92.0, "beat0": 4.76, "bpm": 90},
          "soundsurfer-hip-hop-music-575123.mp3": {"end": 120.5, "beat0": 10.31, "bpm": 95.7},
          "bombinsound-hip-hop-vlog-no-one-564654.mp3": {"end": 120.4, "beat0": 0.60, "bpm": 92.3},
          "watermello_vlog_main.wav": {"end": 121.6, "beat0": 0.12, "bpm": 89.1},
          # vlog tracks the user sent (11/2026): rotate them, one per video, as a single bed (music_a == music_b)
          "Hip Hop.wav": {"in": 0.0, "end": 116.9, "beat0": 0.63, "bpm": 99.4},
          "alexrockbeat_vlog_main-01_full.wav": {"in": 0.16, "end": 109.2, "beat0": 0.21, "bpm": 86.1},
          "alexrockbeat_vlog_short-01.wav": {"in": 0.16, "end": 60.5, "beat0": 0.56, "bpm": 86.1},
          "alexrockbeat_vlog_short-02.wav": {"in": 0.16, "end": 32.3, "beat0": 0.56, "bpm": 86.1},
          "alexrockbeat_vlog_short-03.wav": {"in": 0.16, "end": 14.6, "beat0": 0.56, "bpm": 86.1}}
MUSIC_DB = {"a": -11, "b": -10}    # bed level under the voice before ducking (default, brand level not measured)
# where each sfx's audible event sits inside its file (measured: attack for hits, peak for swells)
LEAD = {"pop": 0.05, "whoosh": 0.31, "heartbeat": 0.31, "stamp": 0.20, "typing": 0.01, "fridge": 0.0,
        "ticks": 0.0, "ding": 0.0, "riser": 1.52}


def main():
    ap = argparse.ArgumentParser()
    m = json.load(open(EDIT / "mix.json")) if (EDIT / "mix.json").exists() else {}  # written by compose.py from beats.json
    ap.add_argument("--act2", type=float, default=m.get("act2"), help="output time where the urgency/CTA act starts")
    ap.add_argument("--music-a", default=m.get("music_a", "Chill.WAV"))
    ap.add_argument("--music-b", default=m.get("music_b", "soundsurfer-hip-hop-music-575123.mp3"))
    a = ap.parse_args()
    for k in "ab":  # per-video bed level override from beats.json ("music_db_a"/"music_db_b")
        if f"music_db_{k}" in m: MUSIC_DB[k] = m[f"music_db_{k}"]
    if m.get("keep_audio"):  # footage arrives already mixed: keep its audio untouched (no music/SFX), pad the frozen tail
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(EDIT / "motion.mp4"), "-i", str(SRC), "-map", "0:v", "-map", "1:a",
                        "-af", f"apad=pad_dur={TAIL}", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{TOTAL:.3f}",
                        "-movflags", "+faststart", str(EDIT / "final.mp4")], check=True)
        print(f"ok: final.mp4  original audio kept ({TOTAL:.2f}s)"); return
    if a.act2 is None:
        raise SystemExit("--act2 missing (or set \"act2\" in beats.json)")
    near = min(D["cuts_out"] or [a.act2], key=lambda c: abs(c - a.act2))
    ACT2 = near if abs(near - a.act2) <= 1.5 else a.act2  # music changes on a picture cut when one is close, else exactly where asked
    A_IN = TRACKS.get(a.music_a, {}).get("in", 0.0)
    tb = TRACKS[a.music_b]  # add new act-2 tracks here after measuring end/beat0/bpm
    BEAT0, BEAT = tb["beat0"], 60 / tb["bpm"]
    b_len = TOTAL - ACT2
    b_in = tb["end"] - b_len
    b_in = BEAT0 + round((b_in - BEAT0) / BEAT) * BEAT  # enter on a beat
    cues, kept = [], -99.0  # FB-20261118-02 ("sfx que tem som a mais"): one sound per card entrance, no pop per item
    for name, t, gain in sorted(json.load(open(EDIT / "sfx_cues.json")), key=lambda c: c[1]):
        if t - kept >= 2.5:
            cues.append((name, t, min(gain, -13))); kept = t

    # Voice comes straight from the source, sample-accurate per segment, each piece exactly as long as its video
    # segment. (base.mp4's audio is a -c copy concat of AAC pieces: decoded linearly, every join adds ~20 ms of
    # encoder priming, which drifted the voice up to ~0.27 s late by the end.)
    cuts = [0.0] + D["cuts_out"] + [D["total"]]
    durs = [b - a for a, b in zip(cuts, cuts[1:])]
    n = len(D["ranges"])
    voice = [f"[0:a]aresample=48000,asplit={n}" + "".join(f"[v{i}]" for i in range(n))]
    for i, ((s, _), d) in enumerate(zip(D["ranges"], durs)):
        voice.append(f"[v{i}]atrim=start={s:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.4f}:d=0.03[w{i}]")
    voice.append(f"aevalsrc=0:c=mono:s=48000:d={VIDEO_LAG:.4f}[lag]")  # shift the voice one frame later
    voice.append("[lag]" + "".join(f"[w{i}]" for i in range(n)) + f"concat=n={n + 1}:v=0:a=1[vraw]")

    inputs = ["-i", str(SRC),
              "-ss", f"{A_IN}", "-t", f"{ACT2 + 0.05:.3f}", "-i", str(ASSETS / a.music_a),
              "-ss", f"{b_in:.3f}", "-t", f"{b_len:.3f}", "-i", str(ASSETS / a.music_b)]
    single = a.music_a == a.music_b  # one track for the whole video (IMG_4837): no act change, continuous bed
    if single and a.music_a in TRACKS and TRACKS[a.music_a]["end"] - A_IN < TOTAL:
        raise SystemExit(f"{a.music_a} ends at {TRACKS[a.music_a]['end']}s, shorter than the {TOTAL:.1f}s video: pick a longer track")
    if single:
        inputs[5] = f"{TOTAL:.3f}"  # act-1 input runs the whole video; input 2 stays (unused) so SFX indices hold
    fc = voice + [f"[vraw]highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
          f"apad=pad_dur={TAIL},atrim=0:{TOTAL:.3f},asplit=2[voice][sc]",
          f"[1:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,volume={MUSIC_DB['a']}dB,"
          f"afade=t=in:st=0:d=0.6,afade=t=out:st={ACT2 - 0.45:.3f}:d=0.45[ma]",
          f"[2:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,volume={MUSIC_DB['b']}dB,"
          f"afade=t=in:st=0:d=0.03,afade=t=out:st={b_len - 0.9:.3f}:d=0.9,adelay={int(ACT2 * 1000)}:all=1[mb]",
          "[ma][mb]amix=inputs=2:normalize=0:duration=longest[music]",
          # duck the bed under speech (sidechain from the voice)
          "[music][sc]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=350:makeup=1[bed]"]
    if single:
        fc[-4:-1] = [f"[1:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,volume={MUSIC_DB['a']}dB,"
                     f"afade=t=in:st=0:d=0.6,afade=t=out:st={TOTAL - 0.9:.3f}:d=0.9[music]"]
    sfx_labels = []
    for k, (name, t, gain) in enumerate(cues):
        f = EDIT / f"sfx/{name}.mp3"
        inputs += ["-i", str(f if f.exists() else SKILL / f"sfx/{name}.mp3")]  # approved brand SFX kit
        start = max(0.0, t - LEAD[name])
        idx = 3 + k
        fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,alimiter=limit=0.89:level=false,"
                  f"volume={gain}dB,adelay={int(start * 1000)}:all=1[s{k}]")
        sfx_labels.append(f"[s{k}]")
    fc.append("".join(["[voice][bed]"] + sfx_labels) + f"amix=inputs={2 + len(cues)}:normalize=0,atrim=0:{TOTAL:.3f}[mix]")
    pre = EDIT / "audio/mix_prenorm.wav"; pre.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[mix]", "-t", f"{TOTAL:.3f}",
                    "-c:a", "pcm_s16le", "-ar", "48000", str(pre)], check=True)

    # mux with the motion render, then two-pass loudnorm on the final (-14 LUFS, -1 dBTP)
    muxed = EDIT / "final.prenorm.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(EDIT / "motion.mp4"), "-i", str(pre), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(muxed)], check=True)
    out = EDIT / "final.mp4"
    render.apply_loudnorm_two_pass(muxed, out, preview=False)
    muxed.unlink(missing_ok=True)
    print(f"ok: {out.name}  act1 {a.music_a} {A_IN}s->{ACT2:.2f}s | act2 {a.music_b} from {b_in:.2f}s ({b_len:.2f}s) | {len(cues)} sfx")


if __name__ == "__main__":
    main()
