"""Итог по снимкам телефона: поля на строках с контентом, колонки сетки, и общий лист для просмотра."""
from collections import Counter
from pathlib import Path

from PIL import Image

IMAGES = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/cache/images")
OUT = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/workspace")
SHOTS = [
    ("Главная", "img_5929b8145d33.png", "/"),
    ("Каталог", "img_1cea321df15a.png", "/collections"),
    ("Карточка TDK-12", "img_eba4082ea25a.png", "/collections/toa-kitchen-shears"),
    ("Оптовая", "img_9c437c9da047.png", "/wholesale"),
    ("Мастерские", "img_936f54654757.png", "/makers"),
]


def analyse(im):
    w, h = im.size
    px = im.load()
    bg = Counter(px[x, y] for y in range(0, h, 9) for x in range(0, w, 9)).most_common(1)[0][0]
    lefts, rights, clipped = [], [], 0
    card_gaps = Counter()
    for y in range(0, h, 2):
        xs = [x for x in range(w) if max(abs(px[x, y][i] - bg[i]) for i in range(3)) > 20]
        if not xs:
            continue
        lefts.append(xs[0])
        rights.append(w - 1 - xs[-1])
        if xs[-1] >= w - 2:
            clipped += 1
        # промежутки фона шириной 6..40 px внутри строки = зазоры между блоками сетки
        gaps, run = 0, 0
        for x in range(xs[0], xs[-1] + 1):
            if max(abs(px[x, y][i] - bg[i]) for i in range(3)) > 20:
                if 6 <= run <= 40:
                    gaps += 1
                run = 0
            else:
                run += 1
        if gaps >= 1:
            card_gaps[gaps + 1] += 1
    lefts.sort(); rights.sort()
    return {
        "rows_with_content": len(lefts),
        "left_margin": lefts[len(lefts) // 2],
        "right_margin": rights[len(rights) // 2],
        "left_margin_min": lefts[0],
        "right_margin_min": rights[0],
        "rows_touching_right": clipped,
        "columns_common": [k for k, _ in card_gaps.most_common(3)],
    }


composite_parts = []
for label, name, path in SHOTS:
    im = Image.open(IMAGES / name).convert("RGB")
    d = analyse(im)
    print(f"{path:38} {im.size[0]}x{im.size[1]}  поля {d['left_margin_min']}–{d['left_margin']} / {d['right_margin_min']}–{d['right_margin']} px  "
          f"строк у правого края {d['rows_touching_right']}/{d['rows_with_content']}  блоков в строке {d['columns_common']}")
    part = im.crop((0, 0, im.size[0], 1560))
    composite_parts.append((label, part))

gap = 18
width = sum(p.size[0] for _, p in composite_parts) + gap * (len(composite_parts) + 1)
height = max(p.size[1] for _, p in composite_parts) + gap * 2 + 40
sheet = Image.new("RGB", (width, height), (236, 234, 229))
x = gap
for label, part in composite_parts:
    sheet.paste(part, (x, gap + 40))
    x += part.size[0] + gap
sheet.save(OUT / "mugeniki-telefon.png", optimize=True)
print("\nлист:", OUT / "mugeniki-telefon.png", sheet.size)
