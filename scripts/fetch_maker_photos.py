#!/usr/bin/env python3
"""Скачивание фотографий товаров с сайтов мастерских (shop-pro и Shopify).

Ищет позицию по японскому названию, проверяет, что в заголовке найденной
страницы есть ожидаемое слово, скачивает снимок, ужимает до 1200 px
и кладёт в public/catalogue/<slug>.jpg. Записи в photos.json добавляет
отдельный шаг (update_photos_json.py), чтобы правки были видны глазами.
"""
import io
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "public" / "catalogue"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

# shop-pro: поиск по названию → страница товара → og:image
SHOPPRO = "https://sajitouki.shop-pro.jp/?mode=ssearch&search={q}"
SHOPPRO_KOUYO = "https://www.kouyougama.co.jp/?mode=ssearch&search={q}"

# slug, магазин, запрос, обязательное слово в заголовке
SHOPPRO_ITEMS = [
    ("saji-manpuku-donabe", SHOPPRO, "土鍋 萬福", "萬福"),
    ("saji-yamabuki-rice-pot", SHOPPRO, "山吹ごはん鍋", "山吹"),
    ("saji-ikki-sanyaku", SHOPPRO, "一器三役", "一器三役"),
    ("saji-hagama-donabe", SHOPPRO, "羽釜", "羽釜"),
    ("saji-an-kyusu", SHOPPRO, "急須 庵", "庵"),
    ("saji-ohitsu-white", SHOPPRO, "おひつ", "おひつ"),
    ("saji-caldera-pot", SHOPPRO, "CALDERA", "CALDERA"),
    ("dessert-cup-large", SHOPPRO_KOUYO, "デザートカップ", "デザート"),
]

# Shopify: точное название товара в products.json
SHOPIFY = {
    "taya-hibi-soup-bowl": ("https://taya-shikkiten.myshopify.com/products.json?limit=250", "日々｜汁椀｜朱"),
    "taya-lacquer-spoon": ("https://taya-shikkiten.myshopify.com/products.json?limit=250", "スプーン｜朱"),
    "taya-saigetsu-deep-bowl": ("https://taya-shikkiten.myshopify.com/products.json?limit=250", "歳月｜朱"),
    "kagetsu-inaho-white-2gou": ("https://www.donabe.info/products.json?limit=250", "INAHO SHIRO 2合"),
    "kagetsu-inaho-white-3gou": ("https://www.donabe.info/products.json?limit=250", "INAHO SHIRO 3合"),
    "kagetsu-inaho-white-4gou": ("https://www.donabe.info/products.json?limit=250", "INAHO SHIRO 4合"),
}

CREDIT = {
    "saji": ("佐治陶器", "https://sajitouki.shop-pro.jp/"),
    "kouyo": ("皓洋窯", "https://www.kouyougama.co.jp/"),
    "taya": ("田谷漆器店", "https://www.wajimanuri.co.jp/"),
    "kagetsu": ("株式会社華月", "https://www.donabe.info/"),
}


def get(url: str) -> str:
    out = subprocess.run(["curl", "-sL", "--max-time", "40", "-A", UA, url], capture_output=True, timeout=60)
    raw = out.stdout or b""
    for enc in ("utf-8", "shift_jis", "euc-jp", "cp932"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def get_bytes(url: str) -> bytes:
    out = subprocess.run(["curl", "-sL", "--max-time", "60", "-A", UA, url], capture_output=True, timeout=90)
    return out.stdout or b""


def save(slug: str, data: bytes) -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    img = Image.open(io.BytesIO(data))
    if img.mode in ("RGBA", "P", "LA"):
        bg = Image.new("RGB", img.size, (255, 255, 255))
        img = img.convert("RGBA")
        bg.paste(img, mask=img.split()[-1])
        img = bg
    else:
        img = img.convert("RGB")
    if img.width > 1200:
        img = img.resize((1200, round(img.height * 1200 / img.width)), Image.LANCZOS)
    path = DEST / f"{slug}.jpg"
    img.save(path, "JPEG", quality=82, optimize=True, progressive=True)
    return path.stat().st_size


def shop_pro(slug: str, tpl: str, query: str, must: str) -> tuple[bool, str]:
    page = get(tpl.format(q=urllib.parse.quote(query)))
    pids = []
    for pid in re.findall(r'pid=(\d+)', page):
        if pid not in pids:
            pids.append(pid)
    for pid in pids[:14]:
        item = get(f"https://{'www.kouyougama.co.jp' if 'kouyou' in tpl else 'sajitouki.shop-pro.jp'}/?pid={pid}")
        title = re.search(r"<title>(.*?)</title>", item, re.S)
        title = title.group(1).strip() if title else ""
        if must not in title:
            continue
        og = re.search(r'og:image["\'][^>]*content=["\']([^"\']+)', item)
        if not og:
            continue
        data = get_bytes(og.group(1))
        if len(data) < 8000:
            continue
        size = save(slug, data)
        return True, f"{title[:40]} → {size // 1024} КБ"
    return False, "не найдено совпадение"


def shopify(slug: str, url: str, title: str) -> tuple[bool, str]:
    cache = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/workspace/cache/scratch")
    name = "taya.json" if "taya" in url else "donabe.json"
    local = cache / name
    if local.exists():
        data = json.loads(local.read_text(encoding="utf-8"))
    else:
        import time

        raw = ""
        for _ in range(4):
            raw = get(url)
            if raw.strip().startswith("{"):
                break
            time.sleep(6)
        data = json.loads(raw)

    def norm(s: str) -> str:
        s = s.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
        s = s.replace("\u3000", " ").replace("　", " ")
        return re.sub(r"\s+", "", s)

    want = norm(title)
    for p in data.get("products", []):
        t = norm(p["title"])
        if t != want:
            continue
        if any(bad in t for bad in ("蓋", "胴", "IH用")) and "IH" not in want:
            continue
        imgs = p.get("images") or []
        if not imgs:
            return False, "нет картинки"
        raw = get_bytes(imgs[0]["src"])
        size = save(slug, raw)
        return True, f"{p['title'].strip()} → {size // 1024} КБ"
    return False, "товар не найден"


def main() -> None:
    done, failed = [], []
    for slug, tpl, q, must in SHOPPRO_ITEMS:
        ok, note = shop_pro(slug, tpl, q, must)
        print(("✓ " if ok else "× ") + f"{slug:28} {note}")
        (done if ok else failed).append((slug, note))
    for slug, (url, title) in SHOPIFY.items():
        ok, note = shopify(slug, url, title)
        print(("✓ " if ok else "× ") + f"{slug:28} {note}")
        (done if ok else failed).append((slug, note))
    print(f"\nскачано: {len(done)} | не вышло: {len(failed)}")
    for slug, note in failed:
        print("  ×", slug, note)


if __name__ == "__main__":
    main()