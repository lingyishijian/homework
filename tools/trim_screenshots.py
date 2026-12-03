"""压缩运行截图中的大片空白（整行背景色的空带），让报告插图更紧凑。"""

import os

import numpy as np
from PIL import Image

SHOTS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "screenshots"
)
BG = np.array([245, 247, 251])  # --bg: #f5f7fb
TOL = 6
MIN_BAND = 90      # 超过这个高度的空带才压缩
KEEP = 18          # 压缩后保留的高度


def squash(path: str) -> tuple[int, int]:
    img = Image.open(path).convert("RGB")
    arr = np.asarray(img)
    h, _, _ = arr.shape
    bg_rows = (np.abs(arr.astype(int) - BG).max(axis=2) <= TOL).all(axis=1)

    keep = np.ones(h, dtype=bool)
    y = 0
    while y < h:
        if bg_rows[y]:
            start = y
            while y < h and bg_rows[y]:
                y += 1
            if y - start >= MIN_BAND and start > 60:  # 顶部留白不动
                keep[start + KEEP : y] = False
        else:
            y += 1

    new_h = int(keep.sum())
    if new_h == h:
        return h, h
    out = arr[keep]
    Image.fromarray(out).save(path)
    return h, new_h


if __name__ == "__main__":
    for name in sorted(os.listdir(SHOTS)):
        if not name.endswith(".png"):
            continue
        p = os.path.join(SHOTS, name)
        h, nh = squash(p)
        if h != nh:
            print(f"{name}: {h} -> {nh}")
    print("done")
