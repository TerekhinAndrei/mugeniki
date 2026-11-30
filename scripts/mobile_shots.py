"""Разбор снимков mugeneki.com в ширине телефона: поля, обрезка по краям, высота контента."""
import json
from pathlib import Path

from PIL import Image

IMAGES = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/cache/images")
TAG = {
    "img_5929b8145d33.png": "/ (главная)",
    "img_1cea321df15a.png": "/collections",
    "img_eba4082ea25a.png": "/collections/toa-kitchen-shears",
    "img_9c437c9da047.png": "/wholesale",
    "img_936f54654757.png": "/makers",
}


def analyse(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    bg = px[2, h - 3]
    rows = []
    for y in range(0, h, 3):
        left = None
        right = None
        for x in range(w):
            c = px[x, y]
            if abs(c[0] - bg[0]) + abs(c[1] - bg[1]) + abs(c[2] - bg[2]) > 24:
                if left is None:
                    left = x
                right = x
        rows.append((y, left, right))
    filled = [r for r in rows if r[1] is not None]
    last_filled = filled[-1][0] if filled else 0
    lefts = sorted(r[1] for r in filled)
    rights = sorted(r[2] for r in filled)
    margins_r = [w - 1 - r for r in rights]
    return {
        "size": [w, h],
        "bg": bg,
        "content_rows": len(filled),
        "content_bottom": last_filled,
        "left_min": lefts[0] if lefts else None,
        "left_median": lefts[len(lefts) // 2] if lefts else None,
        "right_max": rights[-1] if rights else None,
        "right_margin_median": margins_r[len(margins_r) // 2] if margins_r else None,
        "right_margin_min": margins_r[0] if margins_r else None,
        "rows_touching_right": sum(1 for r in filled if w - 1 - r[2] <= 2),
        "rows_touching_left": sum(1 for r in filled if r[1] <= 2),
        "orphan_right_px": [w - 1 - r[2] for r in filled if w - 1 - r[2] <= 6][:5],
    }


out = {}
for name, label in TAG.items():
    p = IMAGES / name
    if not p.exists():
        out[label] = {"нет файла": name}
        continue
    out[label] = analyse(p)

print(f"{'страница':38} {'размер':>12} {'лево':>5} {'право':>7} {'низ':>6}  край справа/слева")
for label, d in out.items():
    if "size" not in d:
        print(label, d)
        continue
    print(f"{label:38} {d['size'][0]:>5}x{d['size'][1]:<6} {str(d['left_median']):>5} "
          f"{str(d['right_margin_median']):>7} {str(d['content_bottom']):>6}  "
          f"{d['rows_touching_right']}/{d['rows_touching_left']}")
print()
for label, d in out.items():
    if "size" in d:
        print(f"{label}: поля слева {d['left_min']}–{d['left_median']} px, справа медиана {d['right_margin_median']} px "
              f"(мин {d['right_margin_min']}), строк у самого края справа: {d['rows_touching_right']}, слева: {d['rows_touching_left']}, "
              f"контент до {d['content_bottom']} из {d['size'][1]} px")
json.dump(out, open(Path(__file__).resolve().parents[2] / "cache/scratch/mobile_report.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
