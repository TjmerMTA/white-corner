"""Вырезает логотип White Corner (белый на светло-сером) в прозрачный PNG.
Запуск: <venv>/bin/python logo.py <logo.jpg> <папка-вывода> [hex-цвет]
Пишет logo.png (весь логотип) и house.png (только домик).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

src = np.asarray(Image.open(sys.argv[1]).convert("L")).astype(float)
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
color = sys.argv[3] if len(sys.argv) > 3 else "ffffff"
rgb = tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))

# фон ~ медиана, логотип — почти чистый белый
bg = float(np.median(src))
lo, hi = bg + 3, 253.0
alpha = np.clip((src - lo) / (hi - lo), 0, 1)
alpha[alpha < 0.08] = 0
a8 = (alpha * 255).astype(np.uint8)

h, w = a8.shape
img = np.zeros((h, w, 4), np.uint8)
img[..., 0], img[..., 1], img[..., 2] = rgb
img[..., 3] = a8
full = Image.fromarray(img, "RGBA")


def trim(im, pad=6):
    box = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    x0, y0, x1, y1 = box
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


logo = trim(full)
logo.thumbnail((900, 900), Image.LANCZOS)
logo.save(out / "logo.png", optimize=True)

# домик — верхняя часть до надписи
rows = (a8 > 40).sum(axis=1)
text_top = next(y for y in range(h // 3, h) if rows[y] > w * 0.05)
house = trim(full.crop((0, 0, w, text_top - 10)))
house.thumbnail((300, 300), Image.LANCZOS)
house.save(out / "house.png", optimize=True)
print("bg", bg, "text_top", text_top, "logo", logo.size, "house", house.size)
