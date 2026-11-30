#!/usr/bin/env python3
"""Дописывает в src/data/photos.json записи для снимков, скачанных с сайтов мастерских.

Для каждого файла public/catalogue/<slug>.jpg, которого ещё нет в photos.json,
ставится кредит «фотография мастерской» со ссылкой на их магазин.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "public" / "catalogue"
PHOTOS = ROOT / "src" / "data" / "photos.json"

# slug → (мастерская иероглифами, латиница, адрес магазина, адрес страницы товара)
MAKERS = {
    "saji-manpuku-donabe": ("佐治陶器", "Saji Tōki", "https://sajitouki.shop-pro.jp/", "土鍋萬福"),
    "saji-yamabuki-rice-pot": ("佐治陶器", "Saji Tōki", "https://sajitouki.shop-pro.jp/", "山吹ごはん鍋"),
    "saji-ikki-sanyaku": ("佐治陶器", "Saji Tōki", "https://sajitouki.shop-pro.jp/", "一器三役"),
    "saji-hagama-donabe": ("佐治陶器", "Saji Tōki", "https://sajitouki.shop-pro.jp/", "羽釜の土鍋"),
    "saji-ohitsu-white": ("佐治陶器", "Saji Tōki", "https://sajitouki.shop-pro.jp/", "おひつ白"),
    "dessert-cup-large": ("皓洋窯", "Kōyōgama", "https://kouyougama.co.jp/", "デザートカップＬ リーヴス"),
    "taya-hibi-soup-bowl": ("田谷漆器店", "Taya Shikkiten", "https://www.wajimanuri.co.jp/", "日々｜汁椀｜朱"),
    "taya-lacquer-spoon": ("田谷漆器店", "Taya Shikkiten", "https://www.wajimanuri.co.jp/", "スプーン｜朱"),
    "taya-saigetsu-deep-bowl": ("田谷漆器店", "Taya Shikkiten", "https://www.wajimanuri.co.jp/", "歳月｜朱"),
    "kagetsu-inaho-white-2gou": ("株式会社華月", "Kagetsu", "https://www.donabe.info/", "INAHO SHIRO 2合"),
    "kagetsu-inaho-white-3gou": ("株式会社華月", "Kagetsu", "https://www.donabe.info/", "INAHO SHIRO 3合"),
    "kagetsu-inaho-white-4gou": ("株式会社華月", "Kagetsu", "https://www.donabe.info/", "INAHO SHIRO 4合"),
}


def main() -> None:
    photos = json.loads(PHOTOS.read_text(encoding="utf-8"))
    added = []
    for slug, (ja, en, shop, item) in MAKERS.items():
        path = CAT / f"{slug}.jpg"
        if not path.exists() or slug in photos:
            continue
        from PIL import Image

        w, h = Image.open(path).size
        photos[slug] = {
            "title": item,
            "thumb": "",
            "page": shop,
            "w": w,
            "h": h,
            "license": "Maker's own product photograph",
            "licenseUrl": shop,
            "artist": f"{ja} ({en})",
            "credit": "Published by the workshop in its own online shop; used with credit, permission requested",
            "local": f"/catalogue/{slug}.jpg",
            "bytes": path.stat().st_size,
            "kind": "maker",
        }
        added.append(slug)
    PHOTOS.write_text(json.dumps(photos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"добавлено записей: {len(added)}; всего в photos.json: {len(photos)}")
    for s in added:
        print("  +", s)


if __name__ == "__main__":
    main()