"""Лист телефонных снимков ключевых страниц mugeneki.com (390 px) с подписями."""
from pathlib import Path

from PIL import Image, ImageDraw

IMAGES = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/cache/images")
OUT = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/workspace/mugeniki-telefon-390.png")

SHOTS = [
    ("Главная — первый экран", "img_5895237dccca.png", None),
    ("Услуги после правки", "img_ce0535febfe6.png", None),
    ("Оптовая страница", "img_48c2bc8d2e97.png", None),
    ("Каталог", "img_1cea321df15a.png", 900),
    ("Карточка TDK-12", "img_eba4082ea25a.png", 900),
]

pad, cap, gap = 16, 34, 18
parts = []
for label, name, crop in SHOTS:
    im = Image.open(IMAGES / name).convert("RGB")
    if crop:
        im = im.crop((0, 0, im.size[0], min(crop, im.size[1])))
    parts.append((label, im))

W = sum(p.size[0] for _, p in parts) + gap * (len(parts) - 1) + pad * 2
H = max(p.size[1] for _, p in parts) + cap + pad * 2
sheet = Image.new("RGB", (W, H), (240, 238, 233))
draw = ImageDraw.Draw(sheet)
x = pad
for label, p in parts:
    draw.text((x + 2, pad + 8), label, fill=(40, 38, 36))
    sheet.paste(p, (x, pad + cap))
    draw.rectangle([x - 1, pad + cap - 1, x + p.size[0], pad + cap + p.size[1]], outline=(190, 184, 174))
    x += p.size[0] + gap
sheet.save(OUT, optimize=True)
print("лист:", OUT, sheet.size, f"{OUT.stat().st_size/1024:.0f} КБ")
