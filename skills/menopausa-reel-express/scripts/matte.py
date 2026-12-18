"""Presenter cut-out for depth / frame floats: seg.mp4 -> VP9 webm with alpha.

Robust Video Matting (ResNet50, ONNX) instead of per-frame segmentation: it carries state from frame to frame, so the
hair edge doesn't flicker ("o tracking da máscara dá uma quebrada", FB-20261103-04), and it returns the foreground colour
with the wall unmixed from the edge pixels, so no pink fringe on the purple background.
Model: ~/.cache/rvm/rvm_resnet50_fp32.onnx (github.com/PeterL1n/RobustVideoMatting, release v1.0.0).
Speed (FB-20261103-05 "30 minutos???"): GPU through DirectML when started with ~/.cache/rvm/venv (onnxruntime-directml, compose.py
picks it); clean-up touches only edge pixels; VP9 realtime preset; GPU inference and clean-up/encode overlap in two threads.

  python matte.py seg.mp4 out.webm [downsample]   # 0.25 for depth layers, 0.375 for the frame break (hair detail)
"""
import itertools, queue, subprocess, sys, threading
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

MODEL = Path.home() / ".cache/rvm/rvm_resnet50_fp32.onnx"
WARMUP = 12  # frames fed twice at the start so the recurrent state is settled on frame 0


def frames(path):
    cap = cv2.VideoCapture(str(path))
    while True:
        ok, f = cap.read()
        if not ok:
            break
        yield f
    cap.release()


# tighter falloff as a lookup table: no wall-coloured haze around the hair on the purple
CURVE = (np.clip((np.arange(256) / 255 - 0.10) / 0.82, 0, 1) ** 1.35 * 255).round().astype(np.uint8)


def clean_alpha(a):
    """float alpha -> uint8. Kill faint haze, keep only the presenter (largest blob: drops the plant leaf and stray wall bits)."""
    a8 = cv2.LUT((a * 255).astype(np.uint8), CURVE)
    h, w = a8.shape
    small = cv2.resize(a8, (w // 4, h // 4), interpolation=cv2.INTER_AREA)  # blob search at 1/4 size: 16x cheaper, same answer
    n, lab, st, _ = cv2.connectedComponentsWithStats((small > 127).astype(np.uint8), 8)
    if n > 2:
        keep = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
        keep = cv2.resize(cv2.dilate(keep, np.ones((7, 7), np.uint8)), (w, h), interpolation=cv2.INTER_NEAREST)  # her soft hair edge stays
        a8 *= keep
    return a8


def median3(a, b, c):
    return np.maximum(np.minimum(a, b), np.minimum(np.maximum(a, b), c))


def main(src, out, downsample=0.25):
    so = ort.SessionOptions(); so.enable_mem_pattern = False; so.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL  # DirectML needs both
    gpu = [p for p in ("DmlExecutionProvider", "CUDAExecutionProvider", "CoreMLExecutionProvider") if p in ort.get_available_providers()]
    sess = ort.InferenceSession(str(MODEL), so, providers=gpu + ["CPUExecutionProvider"])
    head = []  # streamed, not loaded: a 14 s window at 1080x1920 would be ~2.6 GB in RAM
    for f in frames(src):
        head.append(f)
        if len(head) == WARMUP:
            break
    h, w = head[0].shape[:2]
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", "30", "-i", "-",
                            "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "16", "-row-mt", "1", "-tile-columns", "2",
                            "-threads", "8", "-deadline", "realtime", "-cpu-used", "8", str(out)], stdin=subprocess.PIPE)

    def write(rgb, fgr, a8):
        # solid body keeps the original pixels; only the soft edge (a few % of the frame) gets RVM's unmixed foreground colour
        out_ = np.empty((h, w, 4), np.uint8); out_[..., :3] = rgb; out_[..., 3] = a8
        ys, xs = np.nonzero((a8 > 0) & (a8 < 252))
        wgt = np.clip((a8[ys, xs] / 255 - 0.90) / 0.09, 0, 1)[:, None]
        out_[ys, xs, :3] = (rgb[ys, xs] * wgt + fgr[:, ys, xs].T * 255 * (1 - wgt)).clip(0, 255).astype(np.uint8)
        enc.stdin.write(out_.tobytes())

    q = queue.Queue(maxsize=6)

    def writer():  # temporal median of 3 on alpha: kills one-frame flicker on the hair edge, follows real motion with no lag
        win, i = [], 0
        while (item := q.get()) is not None:
            item = (item[0], item[1], clean_alpha(item[2]))  # clean-up here, off the GPU loop
            if i == 0:
                write(*item)  # first and last frame have no neighbour on one side: written as they are
            i += 1
            win.append(item)
            if len(win) == 3:
                write(win[1][0], win[1][1], median3(*(x[2] for x in win)))
                win.pop(0)
        if len(win) == 2:
            write(*win[-1])

    th = threading.Thread(target=writer); th.start()
    rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    ds = np.array([downsample], np.float32)
    rest = frames(src)
    for _ in head:
        next(rest)
    for k, f in enumerate(itertools.chain(head, head, rest)):
        x = cv2.dnn.blobFromImage(f, 1 / 255, swapRB=True)  # NCHW float, one pass
        rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
        fgr, pha, *rec = sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ds})
        if k >= len(head):
            q.put((rgb, fgr[0], pha[0, 0]))
    q.put(None); th.join()
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("webm encode failed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]))
