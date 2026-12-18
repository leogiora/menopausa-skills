"""Soundtrack for motion (8 s) + edited video, as one mix (18.11 feedback: "não ficou com música e depois tem uns sfx
que tem som a mais"):
  - one music bed running from the first frame of the motion through the end, louder under the motion (no voice),
    ducked under her voice after the cut;
  - fewer SFX: in the video only the entrance of each card (no pop per item), softer; in the motion only the comment
    pops, the title stamp and the whoosh on the cut.
Writes audio/full_mix.wav and final_com_abertura.mp4 (video stream copied from the existing render).
"""
import json, subprocess
from pathlib import Path

E = Path(__file__).parent
SFX = Path.home() / ".claude/skills/menopausa-reel-express/sfx"
MUSIC = r"C:\Edição\1. Menopausa Cancelada\01. Assets\alexrockbeat_vlog_main-01_full.wav"
INTRO, LAG = 6.0, 1 / 30  # 18.11: 6 s, the 6 comments keep entering until the cut (first one at 0.35 s), no still screen
VID = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(E / "final.mp4")],
                           capture_output=True, text=True).stdout)
TOTAL = INTRO + VID

intro_cues = [(0.08, "stamp", -10), (0.35, "pop", -11), (1.3, "pop", -11), (2.25, "pop", -12), (3.2, "pop", -11),
              (4.15, "pop", -12), (5.05, "pop", -11), (5.45, "whoosh", -8)]
video_cues, last = [], -99.0
for name, t, g in json.load(open(E / "sfx_cues.json")):  # one sound per card: drop cues within 2.5 s of the previous kept one
    if t - last >= 2.5:
        video_cues.append((INTRO + t, name, min(g, -13)))
        last = t
cues = intro_cues + video_cues

inputs = ["-i", str(E / "src.mp4"), "-ss", "0.16", "-t", f"{TOTAL + 0.5:.3f}", "-i", MUSIC]
d = int((INTRO + LAG) * 1000)
fc = [f"[0:a]aresample=48000,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
      f"adelay={d}:all=1,apad,atrim=0:{TOTAL:.3f},asplit=2[voice][sc]",
      # bed: -6 dB under the motion, eases to -15 dB right after the cut (same level as the approved reels), ducked by the voice
      f"[1:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,"
      f"volume='0.5-(0.5-0.178)*clip((t-{INTRO - 0.3})/0.9,0,1)':eval=frame,"
      f"afade=t=in:st=0:d=0.4,afade=t=out:st={TOTAL - 1.2:.3f}:d=1.2,atrim=0:{TOTAL:.3f}[music]",
      "[music][sc]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=350:makeup=1[bed]"]
labels = []
for k, (t, name, g) in enumerate(cues):
    inputs += ["-i", str(SFX / f"{name}.mp3")]
    fc.append(f"[{2 + k}:a]aresample=48000,aformat=channel_layouts=stereo,alimiter=limit=0.89:level=false,"
              f"volume={g}dB,adelay={int(max(0, t - 0.03) * 1000)}:all=1[s{k}]")
    labels.append(f"[s{k}]")
fc.append("[voice][bed]" + "".join(labels) + f"amix=inputs={2 + len(cues)}:normalize=0,atrim=0:{TOTAL:.3f},"
          "loudnorm=I=-14:TP=-1.5:LRA=11[mix]")
(E / "audio").mkdir(exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[mix]", "-ar", "48000",
                "-c:a", "pcm_s16le", str(E / "audio/full_mix.wav")], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(E / "final_com_abertura.mp4"), "-i", str(E / "audio/full_mix.wav"),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
                str(E / "final_com_abertura_mix.mp4")], check=True)
print(f"ok {TOTAL:.2f}s | {len(intro_cues)} sfx motion + {len(video_cues)} sfx video (antes 13 + 37)")
