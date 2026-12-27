import numpy as np, cv2
from PIL import Image
def cutout(im, keep=None):
    """chroma key by the actual corner colour -> RGBA with soft edge and spill removed"""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    c = np.concatenate([a[:12, :12].reshape(-1, 3), a[:12, -12:].reshape(-1, 3)]); bg = np.median(c, 0)
    magenta = bg[0] > 150 and bg[2] > 150
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    k = (np.minimum(r, b) - g) if magenta else (g - np.maximum(r, b))
    kb = (min(bg[0], bg[2]) - bg[1]) if magenta else (bg[1] - max(bg[0], bg[2]))
    al = 1 - np.clip((k / kb - 0.12) / (0.80 - 0.12), 0, 1)
    al = np.where(al > 0.97, 1, np.where(al < 0.10, 0, al)).astype(np.float32)
    if keep:                                                     # real green object: keep it opaque
        sub = al[keep[1]:keep[3], keep[0]:keep[2]]; sub[(k / kb)[keep[1]:keep[3], keep[0]:keep[2]] < 0.45] = 1
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 0.5).astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if st[i, 4] < 150: al[lab == i] = 0
    out = a.copy(); s = al[..., None]
    out = np.where(s > 0.02, (a - bg * (1 - s)) / np.maximum(s, 0.02), a).clip(0, 255)
    if magenta:
        R_, G_, B_ = out[..., 0], out[..., 1], out[..., 2]
        w = np.clip((1 - cv2.GaussianBlur(al, (0, 0), 9)) * 3, 0, 1); w = np.maximum(w, (al < 1) * 1.0)
        warm = np.clip((R_ - G_) / 40, 0, 1)                                   # brown hair, skin: blue belongs below green
        out[..., 2] = B_ - np.maximum(B_ - G_ * (1 - 0.22 * warm), 0) * w
        out[..., 0] = R_ - np.maximum(R_ - (G_ * 1.38 + 8), 0) * w * 0.8
    else:
        R_, G_, B_ = out[..., 0], out[..., 1], out[..., 2]; mx, av = np.maximum(R_, B_), (R_ + B_) / 2
        w = np.clip((1 - cv2.GaussianBlur(al, (0, 0), 9)) * 3, 0, 1)          # strong near the outline, none inside
        cap = (mx + 6) * (1 - w) + (0.35 * mx + 0.65 * av) * w
        box = np.zeros(al.shape, bool)
        if keep: box[keep[1]:keep[3], keep[0]:keep[2]] = True
        leaf = box & (al > 0.9) & (G_ > mx + 12)  # real green things: stem, parsley
        out[..., 1] = np.where(leaf, np.minimum(G_, mx + 25), np.minimum(G_, cap))
    solid = (al > 0.95).astype(np.float32)                       # soft edge pixels take the colour of the solid area next to them
    wsum = cv2.GaussianBlur(solid, (0, 0), 2.5); near = cv2.GaussianBlur(out * solid[..., None], (0, 0), 2.5) / np.maximum(wsum, 1e-3)[..., None]
    mix = (np.clip((0.95 - al) * 2, 0, 1) * np.clip(wsum * 12, 0, 1))[..., None]
    out = (out * (1 - mix) + near * mix).clip(0, 255)
    return Image.fromarray(np.dstack([out, al * 255]).round().astype(np.uint8), "RGBA"), bg
