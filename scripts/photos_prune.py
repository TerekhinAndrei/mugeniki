"""Убирает из photos.json записи, для которых нет товара в products.ts.

Файл картинки удаляется только если на него больше никто не ссылается.
"""
import json, os, re, pathlib

root = pathlib.Path(__file__).resolve().parents[1]
slugs = set(re.findall(r'slug: "([^"]+)"', (root / "src/data/products.ts").read_text(encoding="utf-8")))
path = root / "src/data/photos.json"
data = json.loads(path.read_text(encoding="utf-8"))

kept, dropped = {}, []
for key, value in data.items():
    if key in slugs:
        kept[key] = value
    else:
        dropped.append(key)
        local = (value.get("local") or "").lstrip("/")
        target = root / "public" / local
        if local and target.exists():
            still_used = any((v.get("local") or "").lstrip("/") == local for v in data.values() if v is not value)
            if not still_used:
                target.unlink()

path.write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")
print("убрано записей без товара:", len(dropped))
for k in dropped:
    print("  -", k)
print("осталось записей:", len(kept), "товаров:", len(slugs))
