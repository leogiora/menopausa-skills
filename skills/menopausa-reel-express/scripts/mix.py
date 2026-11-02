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
ASSETS = Path(r"C:\Edição\1. Menopausa Cancelada\01. Assets")
sys.path.insert(0, str(Path.home() / ".claude/skills/video-use/helpers"))
import render  # noqa: E402

D = json.load(open(EDIT / "data.json", encoding="utf-8"))
SRC = Path(D["src"])
TAIL = 0.8
VIDEO_LAG = 1 / 30  # extracted segments start on the next frame: measured +1 frame vs the EDL (verify/sync_check.py)
TOTAL = D["total"] + TAIL
# measured per track (librosa): where act 1 enters, where act 2 ends naturally, act 2 beat grid
TRACKS = {"Study Time.WAV": {"in": 1.0}, "Chill.WAV": {"in": 0.5}, "Horizon Glow.WAV": {"in": 0.5},
          "Hip-Hop Upbeat.WAV": {"end": 92.0, "beat0": 4.76, "bpm": 90}}
MUSIC_DB = {"a": -11, "b": -10}    # bed level under the voice before ducking (default, brand level not measured)
# where each sfx's audible event sits inside its file (measured: attack for hits, peak for swells)
LEAD = {"pop": 0.05, "whoosh": 0.31, "heartbeat": 0.31, "stamp": 0.20, "typing": 0.01, "fridge": 0.0,
        "ticks": 0.0, "ding": 0.0, "riser": 1.52}


def main():
    ap = argparse.ArgumentParser()
    m = json.load(open(EDIT / "mix.json")) if (EDIT / "mix.json").exists() else {}  # written by compose.py from beats.json
    ap.add_argument("--act2", type=float, default=m.get("act2"), help="output time where the urgency/CTA act starts")
    ap.add_argument("--music-a", default=m.get("music_a", "Study Time.WAV"))
    ap.add_argument("--music-b", default=m.get("music_b", "Hip-Hop Upbeat.WAV"))
    a = ap.parse_args()
    if a.act2 is None:
        raise SystemExit("--act2 missing (or set \"act2\" in beats.json)")
    ACT2 = min(D["cuts_out"], key=lambda c: abs(c - a.act2))  # music changes on a picture cut
    A_IN = TRACKS.get(a.music_a, {}).get("in", 0.0)
    tb = TRACKS[a.music_b]  # add new act-2 tracks here after measuring end/beat0/bpm
    BEAT0, BEAT = tb["beat0"], 60 / tb["bpm"]
    b_len = TOTAL - ACT2
    b_in = tb["end"] - b_len
    b_in = BEAT0 + round((b_in - BEAT0) / BEAT) * BEAT  # enter on a beat
    cues = json.load(open(EDIT / "sfx_cues.json"))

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
    fc = voice + [f"[vraw]highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
          f"apad=pad_dur={TAIL},atrim=0:{TOTAL:.3f},asplit=2[voice][sc]",
          f"[1:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,volume={MUSIC_DB['a']}dB,"
          f"afade=t=in:st=0:d=0.6,afade=t=out:st={ACT2 - 0.45:.3f}:d=0.45[ma]",
          f"[2:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,volume={MUSIC_DB['b']}dB,"
          f"afade=t=in:st=0:d=0.03,afade=t=out:st={b_len - 0.9:.3f}:d=0.9,adelay={int(ACT2 * 1000)}:all=1[mb]",
          "[ma][mb]amix=inputs=2:normalize=0:duration=longest[music]",
          # duck the bed under speech (sidechain from the voice)
          "[music][sc]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=350:makeup=1[bed]"]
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
