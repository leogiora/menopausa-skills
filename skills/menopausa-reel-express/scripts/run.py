"""One command for the whole reel, from the project's edit/ folder:

  python run.py <source.MOV> [--drop a-b,c-d]      # stage 1 only if beats.json is missing: cut + transcript + words_out.txt
  python run.py <source.MOV> [--drop ...]          # with beats.json: cut (if needed) -> compose -> lint -> render -> mix -> verify -> deliver
  python run.py <source.MOV> --from compose        # skip stages already done (cut | compose | render | mix)
  python run.py <source.MOV> --snap 7,12,24        # also snapshot these instants before rendering

Prints the time of each stage. Delivers final.mp4 (1080x1920), final_mobile.mp4 (<30 MB) and a copy in Downloads.
"""
import argparse, json, shutil, subprocess, sys, time
from pathlib import Path

S = Path(__file__).resolve().parent
EDIT = Path.cwd()
STAGES = ["cut", "compose", "render", "mix"]
NPX = shutil.which("npx") or "npx"


def step(name, cmd, cwd=EDIT):
    t = time.time()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip().splitlines()
    if r.returncode:
        print("\n".join(out[-25:])); raise SystemExit(f"FAILED at {name}")
    print(f"[{time.time() - t:5.0f}s] {name}: {next((l for l in reversed(out) if l.strip()), '')[:150]}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("--drop", default="")
    ap.add_argument("--from", dest="start", choices=STAGES, default="cut")
    ap.add_argument("--snap", default=""); ap.add_argument("--workers", default=str(max(2, min(10, (__import__("os").cpu_count() or 4) - 2))))  # 12-core machine: 10 measured 14% faster than 6 (IMG_4465)
    a = ap.parse_args()
    py = [sys.executable, "-X", "utf8"]
    t0 = time.time()
    first = STAGES.index(a.start)

    if first <= 0 and (not (EDIT / "data.json").exists() or a.drop or not (EDIT / "beats.json").exists()):
        step("cut", py + [str(S / "build_base.py"), a.src] + (["--drop", a.drop] if a.drop else []))
    if not (EDIT / "beats.json").exists():
        print("next: write beats.json (words in output time: words_out.txt; retakes: takes_packed.md), then rerun with --from compose")
        return
    if first <= 1:
        step("compose", py + [str(S / "compose.py")])
        lint = step("lint", [NPX, "--yes", "hyperframes", "lint"], cwd=EDIT / "hf")
        if any("✗" in l for l in lint):
            print("\n".join(l for l in lint if "✗" in l)); raise SystemExit("lint errors")
        if a.snap:
            step("snapshot", [NPX, "hyperframes", "snapshot", ".", "-o", "../verify/snaps", "--no-end", "--at", a.snap], cwd=EDIT / "hf")
            print("   -> look at verify/snaps/contact-sheet.jpg")
    if first <= 2:
        step("render", [NPX, "hyperframes", "render", ".", "-o", "../motion.mp4", "--fps", "30", "--workers", a.workers, "--quiet"], cwd=EDIT / "hf")
    step("mix", py + [str(S / "mix.py")])
    sync = step("sync", py + [str(S / "sync_check.py"), "final.mp4"])
    offs = [int(l.split("audio offset")[1].split("ms")[0]) for l in sync if "audio offset" in l]
    keep = json.load(open(EDIT / "mix.json")).get("keep_audio") if (EDIT / "mix.json").exists() else False
    expect = 0 if keep else 33  # original audio kept: no per-segment +1 frame shift
    if max(offs) - min(offs) > 10 or abs(sum(offs) / len(offs) - expect) > 20:
        print("\n".join(sync)); raise SystemExit("A/V SYNC DRIFT")
    loud = subprocess.run(["ffmpeg", "-i", "final.mp4", "-af", "ebur128=peak=true", "-f", "null", "-"], cwd=EDIT, capture_output=True, text=True).stderr
    lufs = [l.strip() for l in loud.splitlines() if l.strip().startswith(("I:", "Peak:"))][-2:]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "final.mp4", "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "27",
                    "-preset", "fast", "-c:a", "copy", "final_mobile.mp4"], cwd=EDIT, check=True)
    name = EDIT.parent.name
    dst = Path.home() / f"Downloads/{name} - final 1080x1920.mp4"
    shutil.copyfile(EDIT / "final.mp4", dst)
    print(f"done in {(time.time() - t0) / 60:.1f} min | sync ok ({min(offs)}..{max(offs)} ms) | {' '.join(lufs)} | {dst}")


if __name__ == "__main__":
    main()
