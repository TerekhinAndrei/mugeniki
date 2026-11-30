#!/usr/bin/env python3
"""Сбор кандидатов фотографий с сайтов мастерских для позиций каталога без снимков.

Ничего не публикует: складывает URL картинок в отчёт, чтобы выбрать снимки
и запросить у мастерских разрешение на публикацию.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

SOURCES = {
    "Kōyōgama": "https://www.kouyougama.co.jp/",
    "Saji Tōki": "https://sajitouki.shop-pro.jp/",
    "Maruyoshi Tōki": "https://maruyoshitok.buyshop.jp/",
    "Gorobee-gama": "https://shop.56b.co.jp/products/list",
    "Kagetsu": "https://www.donabe.info/collections/donabe",
    "Taya Shikkiten": "https://www.wajimanuri.co.jp/item/hibi/",
    "Baizan-gama": "https://www.tobekara.com/SHOP/B017.html",
    "Tōa Scissors": "http://washouscissors.main.jp/pg146.html",
}


def fetch(url: str) -> str:
    try:
        out = subprocess.run(
            ["curl", "-sL", "--max-time", "40", "-A", UA, url],
            capture_output=True, timeout=60,
        )
        raw = out.stdout or b""
    except Exception as exc:  # noqa: BLE001
        print(f"  ! {url}: {exc}", file=sys.stderr)
        return ""
    for enc in ("utf-8", "shift_jis", "euc-jp", "cp932"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def images(html: str) -> list[str]:
    found = []
    for pat in (
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)',
        r'<img[^>]+src=["\']([^"\']+\.(?:jpe?g|png|webp))',
        r'<img[^>]+data-src=["\']([^"\']+\.(?:jpe?g|png|webp))',
    ):
        found += re.findall(pat, html, re.I)
    clean = []
    for u in found:
        if u.startswith("//"):
            u = "https:" + u
        if u.startswith("http") and u not in clean:
            clean.append(u)
    return clean


def main() -> None:
    report = {}
    for maker, url in SOURCES.items():
        html = fetch(url)
        imgs = images(html)
        report[maker] = {"source": url, "count": len(imgs), "images": imgs[:12]}
        print(f"{maker:18} {len(imgs):3} картинок  {url}")
    out = ROOT / "photos-candidates.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nотчёт:", out)


if __name__ == "__main__":
    main()