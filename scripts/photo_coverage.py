import json, re, pathlib

root = pathlib.Path(__file__).resolve().parents[1]
src = (root / "src/data/products.ts").read_text(encoding="utf-8")
photos = json.loads((root / "src/data/photos.json").read_text(encoding="utf-8"))

blocks = src.split("slug: \"")[1:]
rows = []
for b in blocks:
    slug = b.split("\"")[0]
    def field(name):
        m = re.search(r"\b" + name + r":\s*\"((?:[^\"\\]|\\.)*)\"", b)
        return m.group(1) if m else ""
    rows.append({
        "slug": slug,
        "name": field("name"),
        "nameJa": field("nameJa"),
        "maker": field("maker"),
        "category": field("category"),
        "has_photo": slug in photos,
    })

missing = [r for r in rows if not r["has_photo"]]
print(f"всего продуктов: {len(rows)}; с фото: {len(rows) - len(missing)}; без фото: {len(missing)}")
print()
for r in missing:
    print(f"{r['slug']}\t{r['maker']}\t{r['category']}\t{r['name']}\t{r['nameJa']}")
