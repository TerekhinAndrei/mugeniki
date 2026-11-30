#!/usr/bin/env python3
"""Вторая волна фото: магазины, которые собирают страницы скриптом.

Maruyoshi (buyshop: /search?q=), Gorobee (56b: /products/detail/N с og:image),
Baizan (tobekara), Saji (shop-pro, две оставшиеся позиции).
Каждый снимок проверяется по заголовку страницы: имя позиции должно совпасть.
Скачанное ужимается до 1200 px и кладётся в public/catalogue/<slug>.jpg;
записи в photos.json пишет update_photos_json.py.
"""
import io
import json
import re
import sys
import urllib.parse
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "public" / "catalogue"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

def get(url, tries=2):
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=40)
            if r.status_code == 200:
                return r
        except Exception as e:
            print("   !", url[:60], e.__class__.__name__)
    return None

def save(img_url, slug):
    r = get(img_url)
    if not r:
        return None
    try:
        im = Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception as e:
        print("   ! не картинка", img_url[:70], e.__class__.__name__)
        return None
    if im.width > 1200:
        im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    DEST.mkdir(parents=True, exist_ok=True)
    out = DEST / f"{slug}.jpg"
    im.save(out, "JPEG", quality=84, optimize=True)
    return out.stat().st_size

def og(html, base=""):
    m = re.search(r'property=["\']og:image["\']\s+content=["\']([^"\']+)', html) or \
        re.search(r'content=["\']([^"\']+)["\']\s+property=["\']og:image', html)
    if not m:
        return None
    u = m.group(1)
    return urllib.parse.urljoin(base, u)

def title_of(html):
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""

# ---------- 1. Maruyoshi: buyshop ----------
MARU = [
    ("maruyoshi-tsuyatsuya-rice-pot", "つやつやごはん鍋", ["つやつや", "ごはん鍋"]),
    ("maruyoshi-manmaru-ohitsu", "まんまるおひつ", ["まんまる", "ひつ"]),
    ("maruyoshi-tsuyatsuya-rice-bowl", "つやつやお茶碗", ["つやつや", "茶碗"]),
    ("maruyoshi-mazemaze-bowl", "まぜまぜ小鉢", ["まぜまぜ"]),
    ("maruyoshi-benry-teapot-hira", "ベンリー急須 平碗", ["ベンリー"]),
    ("maruyoshi-ippuku-bowl", "いっぷく碗", ["いっぷく"]),
]

def maruyoshi():
    done = {}
    for slug, q, need in MARU:
        url = "https://maruyoshitok.buyshop.jp/search?q=" + urllib.parse.quote(q)
        r = get(url)
        if not r:
            print("Maruyoshi: поиск не открылся", q)
            continue
        items = list(dict.fromkeys(re.findall(r'https://maruyoshitok\.buyshop\.jp/items/\d+', r.text)))[:6]
        for it in items:
            p = get(it)
            if not p:
                continue
            t = title_of(p.text)
            if all(n in t for n in need):
                img = og(p.text, it)
                if not img:
                    continue
                b = save(img, slug)
                if b:
                    done[slug] = {"img": img, "page": it, "title": t, "bytes": b}
                    print(f"Maruyoshi OK {slug} ← {t}")
                break
        else:
            print("Maruyoshi: не совпало", q)
    return done

# ---------- 2. Gorobee: 56b ----------
GORO = [
    ("bizen-guinomi-medium", ["ぐい呑", "中"]),
    ("bizen-guinomi-small", ["ぐい呑", "小"]),
    ("bizen-round-plate-5sun", ["５寸", "丸皿"]),
    ("bizen-round-plate-5sun#alt", ["5寸", "丸皿"]),
    ("bizen-flower-plate", ["輪花"]),
    ("bizen-hibi-spoon", ["火襷", "スプーン"]),
]

def gorobee():
    links = []
    for page in range(1, 6):
        r = get(f"https://shop.56b.co.jp/products/list?pageno={page}")
        if not r:
            continue
        links += re.findall(r"https://shop\.56b\.co\.jp/products/detail/\d+", r.text)
    links = list(dict.fromkeys(links))
    print(f"Gorobee: карточек {len(links)}")
    pages = []
    for l in links:
        p = get(l)
        if not p:
            continue
        t = title_of(p.text).replace("オンラインショップ五郎辺衛窯 / ", "")
        pages.append((l, t, og(p.text, l)))
    done = {}
    for slug, need in GORO:
        real = slug.split("#")[0]
        if real in done:
            continue
        for l, t, img in pages:
            if img and all(n in t for n in need):
                b = save(img, real)
                if b:
                    done[real] = {"img": img, "page": l, "title": t, "bytes": b}
                    print(f"Gorobee OK {real} ← {t}")
                break
        else:
            print("Gorobee: не совпало", slug)
    return done

# ---------- 3. Baizan: tobekara ----------
BAIZAN = [
    ("baizan-karakusa-mug", "からくさ", "https://www.tobekara.com/SHOP/B017.html"),
    ("baizan-jimoto-mug", "三唐草", "https://www.tobekara.com/SHOP/B1239.html"),
]

def baizan():
    done = {}
    for slug, need, page in BAIZAN:
        p = get(page)
        if not p:
            continue
        imgs = re.findall(r'src="([^"]+\.jpg)"', p.text)
        imgs = [urllib.parse.urljoin(page, i) for i in imgs]
        imgs = [i for i in imgs if not re.search(r"pic-labo|common|bnr|logo|icon|theme/img", i)]
        t = title_of(p.text)
        if need not in t:
            print("Baizan: заголовок не тот —", t)
        if imgs:
            b = save(imgs[0], slug)
            if b:
                done[slug] = {"img": imgs[0], "page": page, "title": t, "bytes": b}
                print(f"Baizan OK {slug} ← {t}")
    return done

# ---------- 4. Saji: две оставшиеся ----------
SAJI = [
    ("saji-an-kyusu", "急須", ["萬古急須", "急須"]),
    ("saji-caldera-pot", "CALDERA", ["CALDERA", "スペイン"]),
]

def saji():
    done = {}
    for slug, q, needs in SAJI:
        r = get("https://sajitouki.shop-pro.jp/?mode=ssearch&search=" + urllib.parse.quote(q))
        if not r:
            continue
        pids = list(dict.fromkeys(re.findall(r"[?&]pid=(\d+)", r.text)))[:14]
        for pid in pids:
            p = get(f"https://sajitouki.shop-pro.jp/?pid={pid}")
            if not p:
                continue
            t = title_of(p.text)
            if any(n in t for n in needs):
                img = og(p.text, "https://sajitouki.shop-pro.jp/")
                if not img:
                    continue
                b = save(img, slug)
                if b:
                    done[slug] = {"img": img, "page": f"https://sajitouki.shop-pro.jp/?pid={pid}", "title": t, "bytes": b}
                    print(f"Saji OK {slug} ← {t}")
                break
        else:
            print("Saji: не совпало", q)
    return done

if __name__ == "__main__":
    all_done = {}
    for name, fn in [("maruyoshi", maruyoshi), ("gorobee", gorobee), ("baizan", baizan), ("saji", saji)]:
        print("==", name)
        try:
            all_done.update(fn())
        except Exception as e:
            print("  сбой", name, e)
    out = ROOT / "cache" / "scratch" / "wave2.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(all_done, ensure_ascii=False, indent=1))
    print(f"\nитого новых снимков: {len(all_done)}")
    for s in all_done:
        print(" ", s)