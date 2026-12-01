"""Вырезает картинки для сайта из макета клиента.
Запуск: <venv>/bin/python crop.py <maket.png> <папка-вывода>
"""
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

src = Image.open(sys.argv[1]).convert("RGB")
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

# (имя, x0, y0, x1, y1)
CROPS = [
    ("hero", 562, 95, 1316, 588),
    ("cat-kashpo", 82, 598, 370, 788),
    ("cat-svichky", 397, 598, 661, 788),
    ("cat-dekor", 687, 598, 951, 788),
    ("cat-tvorchist", 978, 598, 1259, 788),
    ("p-hogwarts", 110, 975, 379, 1205),
    ("p-mayak", 404, 975, 662, 1205),
    ("p-budynochok", 687, 975, 950, 1205),
    ("p-sferychna", 976, 975, 1235, 1205),
    ("about", 46, 1384, 608, 1936),
    ("castle", 1096, 1338, 1316, 1610),
]

# сердечки, запечённые в карточки бестселлеров: (имя, центр x, центр y) в координатах макета
HEARTS = {
    "p-hogwarts": (350, 997),
    "p-mayak": (636, 997),
    "p-budynochok": (921, 997),
    "p-sferychna": (1208, 997),
}


def erase_heart(img, cx, cy, r=22):
    """Закрывает сердечко соседним куском фона слева, с мягким краем."""
    patch = img.crop((cx - 3 * r, cy - r, cx - r, cy + r))
    mask = Image.new("L", patch.size, 0)
    ImageDraw.Draw(mask).ellipse((2, 2, patch.size[0] - 2, patch.size[1] - 2), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(4))
    img.paste(patch, (cx - r, cy - r), mask)


work = src.copy()
for name, (cx, cy) in HEARTS.items():
    erase_heart(work, cx, cy)

sheet_w = 0
for name, x0, y0, x1, y1 in CROPS:
    im = work.crop((x0, y0, x1, y1))
    if os.environ.get("RAW"):
        im.save(out / f"{name}.png")  # без потерь — для увеличения нейросетью
    else:
        im.save(out / f"{name}.jpg", quality=88, optimize=True, progressive=True)
    print(name, im.size)

# контактный лист для проверки глазом
if len(sys.argv) > 3:
    ims = [Image.open(out / f"{n}.jpg") for n, *_ in CROPS]
    W = sum(i.width for i in ims[:5]) + 60
    sheet = Image.new("RGB", (max(W, 1600), 1100), (60, 60, 60))
    x = y = 10; rowh = 0
    for im in ims:
        if x + im.width > sheet.width:
            x = 10; y += rowh + 10; rowh = 0
        sheet.paste(im, (x, y)); x += im.width + 10; rowh = max(rowh, im.height)
    sheet.save(sys.argv[3])
