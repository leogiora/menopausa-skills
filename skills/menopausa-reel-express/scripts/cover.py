"""Cover frame for group (WhatsApp) videos: a good still of Gio (clean, from base.mp4, NO title) held at the very start,
so the chat thumbnail is a nice frame of her (17.11, IMG_5084/5085: "no grupo vai o frame no início para ir de capa";
"tem que ser um frame da gio, bom"; "sem título"). Pick T from a contact sheet: smiling, eyes open, looking at camera.

  python cover.py <final.mp4> <base.mp4> <T seconds> <out.mp4> [--dur 0.5]
"""
import argparse, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("final"); ap.add_argument("base"); ap.add_argument("t", type=float); ap.add_argument("out")
ap.add_argument("--dur", type=float, default=0.5)
ap.add_argument("--prepend", action="store_true", help="old behaviour: add --dur s of still before the video (changes duration)")
a = ap.parse_args()
if not a.prepend:  # FB-20261214: "o video ja esta com a minutagem certa, nao alterar" -> cover replaces frame 0 only
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.final, "-ss", str(a.t), "-i", a.base, "-filter_complex",
                    "[1:v]trim=end_frame=1,setpts=PTS-STARTPTS,setsar=1[c];[0:v][c]overlay=0:0:eof_action=pass:enable='eq(n,0)'[v]",
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", a.out], check=True)
    print("ok", a.out); raise SystemExit
ms = int(a.dur * 1000)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.t), "-i", a.base, "-i", a.final, "-filter_complex",
                f"[0:v]trim=end_frame=1,setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration={a.dur},trim=duration={a.dur},"
                f"format=yuv420p,setsar=1[c];[1:v]setsar=1[m];[c][m]concat=n=2:v=1:a=0[v];[1:a]adelay={ms}|{ms}[au]",
                "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", a.out], check=True)
print("ok", a.out)
