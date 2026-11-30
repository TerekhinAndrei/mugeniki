"""Честный разбор снимков телефона: текстовые строки (светлый фон) — поля и ширина колонки текста;
верхняя полоса — как выглядит навигация."""
from pathlib import Path

from PIL import Image

IMAGES = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/cache/images")
SHOTS = [
    ("Главная", "img_5929b8145d33.png", "/"),
    ("Каталог", "img_1cea321df15a.png", "/collections"),
    ("Карточка TDK-12", "img_eba4082ea25a.png", "/collections/toa-kitchen-shears"),
    ("Оптовая", "img_9c437c9da047.png", "/wholesale"),
    ("Мастерские", "img_936f54654757.png", "/makers"),
]


def light(c):
    return min(c) > 205 and max(c) - min(c) < 28


def ink(c):
    return sum(c) / 3 < 150


def nav_band(px, w):
    """Кластеры тёмных пикселей в верхних 90 px: сколько блоков и где."""
    cols = []
    for x in range(w):
        dark = sum(1 for y in range(0, 90) if ink(px[x, y]))
        cols.append(dark > 0)
    clusters, start = [], None
    for x, d in enumerate(cols):
        if d and start is None:
            start = x
        elif not d and start is not None:
            clusters.append((start, x - 1))
            start = None
    if start is not None:
        clusters.append((start, w - 1))
    merged = []
    for c in clusters:
        if merged and c[0] - merged[-1][1] <= 12:
            merged[-1] = (merged[-1][0], c[1])
        else:
            merged.append(list(c))
    return merged


for label, name, path in SHOTS:
    im = Image.open(IMAGES / name).convert("RGB")
    w, h = im.size
    px = im.load()
    nav = nav_band(px, w)
    lefts, rights = [], []
    plain_rows = 0
    for y in range(100, h, 2):
        row = [px[x, y] for x in range(w)]
        if sum(1 for c in row if light(c)) / w < 0.6:
            continue
        plain_rows += 1
        xs = [x for x, c in enumerate(row) if ink(c)]
        if not xs:
            continue
        lefts.append(xs[0])
        rights.append(w - 1 - xs[-1])
    lefts.sort(); rights.sort()
    n = len(lefts) or 1
    print(f"{path:38} текстовых строк {plain_rows:>4}  поля слева {lefts[0] if lefts else '-'}–{lefts[n//2] if lefts else '-'} px, "
          f"справа {rights[n//2] if rights else '-'}–{rights[-1] if rights else '-'} px; "
          f"навигация: блоков {len(nav)} {nav[:7]}")
