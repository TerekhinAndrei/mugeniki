"""Проверка снимков телефона по существу: сколько карточек в ряд в каталоге и уложилась ли
сетка «1fr 2fr 1fr» на главной."""
from collections import Counter
from pathlib import Path

from PIL import Image

IMAGES = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/cache/images")


def runs_in_row(px, y, w, bg, tol=18):
    out, start = [], None
    for x in range(w):
        c = px[x, y]
        content = max(abs(c[i] - bg[i]) for i in range(3)) > tol
        if content and start is None:
            start = x
        elif not content and start is not None:
            out.append((start, x - 1))
            start = None
    if start is not None:
        out.append((start, w - 1))
    return [r for r in out if r[1] - r[0] >= 2]


def report(name, label, long_min):
    im = Image.open(IMAGES / name).convert("RGB")
    w, h = im.size
    px = im.load()
    bg = Counter(px[x, y] for y in range(0, h, 11) for x in range(0, w, 11)).most_common(1)[0][0]
    long_lines = Counter()
    examples = []
    three_cluster = 0
    for y in range(0, h, 2):
        rs = runs_in_row(px, y, w, bg)
        longs = [r for r in rs if r[1] - r[0] >= long_min]
        if longs:
            long_lines[len(longs)] += 1
            if len(examples) < 4:
                examples.append((y, [(r[0], r[1]) for r in longs]))
        if len(rs) == 3 and rs[0][1] - rs[0][0] < 120 and rs[1][1] - rs[1][0] > 120:
            three_cluster += 1
    print(f"{label}\n  длинные линии (≥{long_min} px) по строкам: {long_lines.most_common(4)}")
    print(f"  примеры: {examples}")
    print(f"  строк с тремя блоками 'узкий–широкий–узкий': {three_cluster}")


report("img_1cea321df15a.png", "каталог /collections (390 px)", 250)
report("img_5929b8145d33.png", "главная / (390 px)", 250)
