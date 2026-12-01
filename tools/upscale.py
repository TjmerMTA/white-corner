"""Увеличивает картинки нейросетью Real-ESRGAN x4 и сохраняет JPEG для сайта.
Запуск: <venv>/bin/python -I upscale.py <веса.pth> <папка PNG> <папка вывода> [множитель=2]
Сначала: RAW=1 python crop.py <макет> <папка PNG>
Итог — в `множитель` раз больше исходного вырезанного куска (4x сеть, потом уменьшение — так чётче).
"""
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

weights, src, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
factor = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
out.mkdir(parents=True, exist_ok=True)

dev = "mps" if torch.backends.mps.is_available() else "cpu"
model = ModelLoader().load_from_file(weights).to(dev).eval()

TILE, PAD = 256, 16


@torch.no_grad()
def upscale(img: Image.Image) -> Image.Image:
    a = torch.from_numpy(np.asarray(img.convert("RGB"), dtype=np.float32) / 255).permute(2, 0, 1)[None]
    _, _, h, w = a.shape
    s = model.scale
    res = torch.zeros(1, 3, h * s, w * s)
    for y in range(0, h, TILE):
        for x in range(0, w, TILE):
            y0, x0 = max(y - PAD, 0), max(x - PAD, 0)
            y1, x1 = min(y + TILE + PAD, h), min(x + TILE + PAD, w)
            o = model(a[:, :, y0:y1, x0:x1].to(dev)).cpu()
            ty, tx = (y - y0) * s, (x - x0) * s
            hh, ww = min(TILE, h - y) * s, min(TILE, w - x) * s
            res[:, :, y * s:y * s + hh, x * s:x * s + ww] = o[:, :, ty:ty + hh, tx:tx + ww]
    arr = (res[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)
    return Image.fromarray(arr)


for p in sorted(src.glob("*.png")):
    im = Image.open(p)
    big = upscale(im)
    target = (round(im.width * factor), round(im.height * factor))
    big = big.resize(target, Image.LANCZOS)
    big.save(out / f"{p.stem}.jpg", quality=84, optimize=True, progressive=True)
    print(p.stem, im.size, "->", big.size)
