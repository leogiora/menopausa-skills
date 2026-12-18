"""Second pass for a cutout shot on a white wall: difference-matte the side hair against the wall (the wall shows
through the strands and RVM calls it opaque), unmix the wall colour out of the strands. Face/neck/shirt untouched."""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_erosion
src_p, cut_p = sys.argv[1], sys.argv[2]
x_l, x_r, y_max = (int(v) for v in sys.argv[3:6])  # hair zones: x < x_l or x > x_r, above y_max
im = np.array(Image.open(src_p).convert("RGB")).astype(np.float32) / 255
cut = np.array(Image.open(cut_p)).astype(np.float32) / 255
a = cut[..., 3]
h, w = a.shape
W = np.full(3, np.median(im[a < 0.02], 0))  # the studio wall, flat white
gold = binary_erosion(a > 0.95, iterations=3) & (im[..., 0] - im[..., 2] > 0.20)  # real hair pixels only
H = np.stack([gaussian_filter(im[..., k] * gold, 14) for k in range(3)], -1) / np.maximum(gaussian_filter(gold.astype(np.float32), 14)[..., None], 1e-3)
num, den = W - im, np.maximum(W - H, 0.06)
a_est = np.clip((num * den).sum(-1) / (den * den).sum(-1), 0, 1)
X, Y = np.meshgrid(np.arange(w), np.arange(h))
zone = ((X < x_l) | (X > x_r)) & (Y < y_max)
zone = gaussian_filter(zone.astype(np.float32), 20)  # no visible seam where the zone ends
a2 = a * (1 - zone) + np.minimum(a, np.clip(a_est * 1.15, 0, 1) ** 1.1) * zone
band = (a > 0.02) & ~binary_erosion(a > 0.95, iterations=6)  # thin outer edge everywhere
a2[band] = np.minimum(a2[band], np.clip(a_est[band] * 1.15, 0, 1))
a2 = gaussian_filter(a2, 0.6)
F = np.clip((im - (1 - a2[..., None]) * W) / np.maximum(a2[..., None], 0.2), 0, 1)
t = np.clip((a2[..., None] - 0.2) / 0.5, 0, 1); F = F * t + H * (1 - t)
wgt = np.clip((a2 - 0.9) / 0.09, 0, 1)[..., None]
Image.fromarray((np.dstack([im * wgt + F * (1 - wgt), a2]) * 255 + 0.5).astype(np.uint8), "RGBA").save(cut_p)
print("ok wall", W)
