"""RVM matte of a single photo: feed it repeatedly so the recurrent state settles, then refine edges for a purple bg."""
import sys
from pathlib import Path
import numpy as np, onnxruntime as ort
from PIL import Image
from scipy.ndimage import gaussian_filter, label, binary_opening, binary_dilation

src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert("RGB")).astype(np.float32) / 255
sess = ort.InferenceSession(str(Path.home() / ".cache/rvm/rvm_resnet50_fp32.onnx"), providers=["CPUExecutionProvider"])
x = im.transpose(2, 0, 1)[None]
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
for ds in [0.4] * 6:
    fgr, pha, *rec = sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": np.array([ds], np.float32)})
a = pha[0, 0]
fg = fgr[0].transpose(1, 2, 0)
# alpha: tighten the haze, keep the main silhouette, soften stair-steps
a = np.clip((a - 0.12) / 0.80, 0, 1) ** 1.2
core = binary_opening(a > 0.5, iterations=2)
lab, n = label(core)
main = lab == (np.bincount(lab.ravel())[1:].argmax() + 1)
keep = gaussian_filter(binary_dilation(main, iterations=4).astype(np.float32), 1.5)
a = np.clip(a * np.clip(keep * 1.6, 0, 1), 0, 1)
a = gaussian_filter(a, 0.6)
# colour: body keeps the photo, soft edge uses RVM's unmixed foreground (no white fringe from the studio wall)
w = np.clip((a - 0.80) / 0.18, 0, 1)[..., None]
rgb = im * w + np.clip(fg, 0, 1) * (1 - w)
Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).astype(np.uint8), "RGBA").save(out)
print("ok", a.shape, n)
