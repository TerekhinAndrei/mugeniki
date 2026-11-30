"""Разбор снимков телефона: сколько колонок в сетке, поля, полосы во всю ширину, обрезка."""
import json
from collections import Counter
from pathlib import Path

from PIL import Image

IMAGES = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/cache/images")
SHOTS = {
    "/ (главная)": "img_5929b8145d33.png",
    "/collections": "img_1cea321df15a.png",
    "/collections/toa-kitchen-shears": "img_eba4082ea25a.png",
    "/wholesale": "img_9c437c9da047.png",
    "/makers": "img_936f54654757.png",
}


def colour_runs(im, y):
    """Длины однородных цветовых отрезков в строке y."""
    w, _ = im.size
    px = im.load()
    runs, start, cur = [], 0, px[0, y]
    for x in range(1, w):
        c = px[x, y]
        if max(abs(c[i] - cur[i]) for i in range(3)) > 12:
            runs.append((start, x - 1, cur))
            start, cur = x, c
    runs.append((start, w - 1, cur))
    return runs


def analyse(name):
    im = Image.open(IMAGES / name).convert("RGB")
    w, h = im.size
    px = im.load()
    # фон — самый частый цвет
    cnt = Counter(px[x, y] for y in range(0, h, 7) for x in range(0, w, 7))
    bg = cnt.most_common(1)[0][0]
    right_margins, left_margins, full_bleed = [], [], 0
    for y in range(0, h, 3):
        # правый фон
        r = 0
        while r < w and max(abs(px[w - 1 - r, y][i] - bg[i]) for i in range(3)) <= 18:
            r += 1
        right_margins.append(r)
        l = 0
        while l < w and max(abs(px[l, y][i] - bg[i]) for i in range(3)) <= 18:
            l += 1
        left_margins.append(l)
        if right_margins[-1] < 3 and left_margins[-1] < 3:
            full_bleed += 1
    inner_lines = [y for y in range(0, h, 3) if right_margins[y // 3] > 8 and left_margins[y // 3] > 8]
    # число колонок: по строкам, где видны разделители фона внутри контента
    col_votes = Counter()
    for y in inner_lines[::7]:
        runs = colour_runs(im, y)
        gaps = [r for r in runs if r[1] - r[0] > 8 and max(abs(r[2][i] - bg[i]) for i in range(3)) <= 18]
        if gaps:
            col_votes[len(gaps) + 1] += 1
    return {
        "size": f"{w}x{h}",
        "inner_rows": len(inner_lines),
        "left_margin_median": sorted(left_margins)[len(left_margins) // 2],
        "right_margin_median": sorted(right_margins)[len(right_margins) // 2],
        "rows_flush_both_edges": full_bleed,
        "rows_clipped_right": sum(1 for y in inner_lines if right_margins[y // 3] <= 2),
        "column_votes": col_votes.most_common(4),
    }


out = {}
for label, name in SHOTS.items():
    if not (IMAGES / name).exists():
        out[label] = "нет снимка"
        continue
    out[label] = analyse(name)
    d = out[label]
    print(f"{label:34} {d['size']:>10}  поля слева {d['left_margin_median']:>3} / справа {d['right_margin_median']:>3} px  "
          f"во всю ширину {d['rows_flush_both_edges']:>4} строк  обрезано справа {d['rows_clipped_right']:>3}  "
          f"колонки {d['column_votes']}")
Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/workspace/cache/scratch/mobile_v2.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
