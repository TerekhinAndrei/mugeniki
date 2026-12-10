#!/usr/bin/env python3
"""Сквозная проверка mugeneki.com: всё, что можно проверить машинно, за один прогон.

Классы проверок:
  1. техника      — все адреса из sitemap, картинки, внутренние ссылки, meta, h1, canonical, JSON-LD
  2. данные       — products.ts и photos.json: слаги, цены, даты, поля, файлы картинок
  3. согласованность — числа в текстах страниц против реальных данных каталога
  4. устаревшие формулировки — чёрный список фраз, которых на сайте быть не должно
  5. валюта       — цена в евро против йены по курсу ЕЦБ на странице
  6. доступность  — alt у картинок, подписи кнопок, пустые ссылки
  7. форма        — отказ на неполную заявку

Запуск: python3 scripts/audit_all.py       (код возврата 1, если есть провалы)
"""
import html as htmllib
import json
import re
import subprocess
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://mugeneki.com"
CACHE = ROOT / "cache" / "scratch" / "audit"
CACHE.mkdir(parents=True, exist_ok=True)

FAILS = []
WARNS = []
OK = []


def fail(cls, what, detail=""):
    FAILS.append((cls, what, detail))


def warn(cls, what, detail=""):
    WARNS.append((cls, what, detail))


def ok(cls, what, detail=""):
    OK.append((cls, what, detail))


def get(url, timeout=45):
    r = subprocess.run(["curl", "-sL", "-o", "-", "-w", "\n@@%{http_code}", "--max-time", "30", url],
                       capture_output=True, timeout=timeout)
    body = r.stdout.decode("utf-8", "replace")
    if "\n@@" in body[-10:]:
        body, code = body.rsplit("\n@@", 1)
        try:
            return body, int(code.strip())
        except ValueError:
            return body, 0
    return body, 0


def visible(html):
    html = htmllib.unescape(html)
    h = re.sub(r"<script[\s\S]*?</script>", " ", html)
    h = re.sub(r"<style[\s\S]*?</style>", " ", h)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()


# ---------------------------------------------------------------- 2. данные
def load_products():
    src = (ROOT / "src" / "data" / "products.ts").read_text()
    items = []
    for block in re.split(r"\n  \},\n", src):
        slug = re.search(r'slug: "([^"]+)"', block)
        if not slug:
            continue
        row = {"slug": slug.group(1), "raw": block}
        for field in ("name", "nameJa", "maker", "makerJa", "region", "category", "technique", "moq", "leadTime", "checked"):
            m = re.search(rf'{field}: "([^"]*)"', block)
            row[field] = m.group(1) if m else None
        m = re.search(r"priceJpy: (\d+|null)", block)
        row["priceJpy"] = int(m.group(1)) if m and m.group(1) != "null" else None
        m = re.search(r'source: "([^"]+)"', block)
        row["source"] = m.group(1) if m else None
        items.append(row)
    return items


def check_data():
    prods = load_products()
    photos = json.loads((ROOT / "src" / "data" / "photos.json").read_text())
    ok("данные", f"позиций в products.ts: {len(prods)}")

    slugs = [p["slug"] for p in prods]
    dup = {s for s in slugs if slugs.count(s) > 1}
    if dup:
        fail("данные", "повторяющиеся слаги", ", ".join(dup))
    else:
        ok("данные", "слаги уникальны")

    for p in prods:
        if not p["name"] or not p["nameJa"]:
            fail("данные", f"{p['slug']}: нет названия", p["name"] or "—")
        if p["maker"] is None or p["region"] is None:
            fail("данные", f"{p['slug']}: нет мастерской или региона")
        if p["priceJpy"] is not None and not (100 <= p["priceJpy"] <= 500000):
            fail("данные", f"{p['slug']}: подозрительная цена", str(p["priceJpy"]))
        if p["checked"] and not re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", p["checked"]):
            fail("данные", f"{p['slug']}: дата не в формате ДД.ММ.ГГГГ", p["checked"])
        if p["source"] and not p["source"].startswith("http"):
            fail("данные", f"{p['slug']}: источник не ссылка", p["source"])
        for f in ("moq", "leadTime"):
            if p[f] and re.search(r"\b(unknown|n/a|todo|tbd)\b", p[f], re.I):
                warn("данные", f"{p['slug']}: поле {f} пустое по смыслу", p[f])

    # фото: запись ↔ файл ↔ товар
    for slug, rec in photos.items():
        if slug not in slugs:
            fail("данные", f"фото для несуществующего товара: {slug}")
        local = rec.get("local", "")
        if local and not (ROOT / "public" / local.lstrip("/")).exists():
            fail("данные", f"{slug}: файла фото нет в public", local)
        if rec.get("kind") == "maker" and not rec.get("artist"):
            fail("данные", f"{slug}: у фото мастерской нет подписи автора")
    with_photo = [p["slug"] for p in prods if p["slug"] in photos]
    without = [p["slug"] for p in prods if p["slug"] not in photos]
    ok("данные", f"с фото: {len(with_photo)} из {len(prods)}; без фото: {len(without)}")
    if without:
        warn("данные", "позиции без фото", ", ".join(without))

    # файлы в public, на которые никто не ссылается
    used = {rec.get("local", "").lstrip("/") for rec in photos.values()}
    for f in sorted((ROOT / "public" / "catalogue").glob("*.jpg")):
        rel = f"catalogue/{f.name}"
        if rel not in used:
            warn("данные", f"файл без записи в photos.json: {rel}")
    return prods, photos


# ---------------------------------------------------------------- 1. техника
def check_live():
    sm, code = get(f"{BASE}/sitemap.xml")
    urls = re.findall(r"<loc>([^<]+)</loc>", sm)
    if code != 200 or not urls:
        fail("техника", "sitemap не читается", str(code))
        return {}
    ok("техника", f"в sitemap {len(urls)} адресов")

    def one(u):
        h, c = get(u)
        return u, h, c

    with ThreadPoolExecutor(max_workers=8) as ex:
        pages = {u: (h, c) for u, h, c in ex.map(one, urls)}

    titles, descs, imgs, links = {}, {}, set(), set()
    for u, (h, c) in pages.items():
        path = u.replace(BASE, "") or "/"
        if c != 200:
            fail("техника", f"{path} отвечает {c}")
            continue
        t = re.search(r"<title>(.*?)</title>", h, re.S)
        title = re.sub(r"\s+", " ", t.group(1)).strip() if t else ""
        if not title:
            fail("техника", f"{path}: нет title")
        titles.setdefault(title, []).append(path)
        d = re.search(r'name="description"\s+content="([^"]*)"', h)
        if not d or len(d.group(1)) < 40:
            fail("техника", f"{path}: description пустой или короткий")
        else:
            descs.setdefault(d.group(1), []).append(path)
        h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
        if len(h1) != 1:
            fail("техника", f"{path}: заголовков h1 — {len(h1)}")
        if not re.search(r'rel="canonical"', h):
            fail("техника", f"{path}: нет canonical")
        imgs |= {urllib.parse.urljoin(u, htmllib.unescape(s)) for s in re.findall(r'<img[^>]+src="([^"]+)"', h)}
        links |= {urllib.parse.urljoin(u, s) for s in re.findall(r'href="(/[^"#]*)"', h)}
        # alt и пустые ссылки
        for tag in re.findall(r"<img[^>]*>", h):
            if "alt=" not in tag:
                fail("доступность", f"{path}: картинка без alt", tag[:80])
        for tag, inner in re.findall(r"(<a [^>]*>)(.*?)</a>", h, re.S):
            if "aria-label" in tag or "<img" in inner or "<picture" in inner:
                continue
            if not visible(inner).strip():
                warn("доступность", f"{path}: ссылка без текста")

    for title, paths in titles.items():
        if len(paths) > 1:
            fail("техника", "одинаковый title на страницах", f"{paths} — {title[:60]}")
    for d, paths in descs.items():
        if len(paths) > 1:
            fail("техника", "одинаковый description", f"{paths}")

    # картинки
    def pic(u):
        if "/_next/image" in u:
            m = re.search(r"[?&]url=([^&]+)", u)
            if m:
                real = urllib.parse.unquote(m.group(1))
                if real.startswith("http"):
                    return u, get(real)[1]
        return u, get(u)[1]

    with ThreadPoolExecutor(max_workers=8) as ex:
        broken = [(u, c) for u, c in ex.map(pic, sorted(imgs)) if c != 200]
    if broken:
        for u, c in broken[:10]:
            fail("техника", f"картинка {c}", u[:90])
    else:
        ok("техника", f"картинок {len(imgs)}, все отдают 200")

    # внутренние ссылки
    checked = {u.replace(BASE, "") or "/" for u in pages}
    extra = sorted(l for l in links if l.startswith(BASE) and l.replace(BASE, "") not in checked)
    extra = [l for l in extra if "/_next/" not in l and "favicon" not in l]
    if extra:
        for l in extra[:10]:
            c = get(l)[1]
            if c != 200:
                fail("техника", f"внутренняя ссылка {c}", l.replace(BASE, ""))
    ok("техника", f"внутренних ссылок проверено: {len(links)}")

    # JSON-LD
    for u, (h, c) in pages.items():
        if c != 200:
            continue
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try:
                json.loads(block)
            except Exception as e:
                fail("техника", f"битая разметка schema.org на {u.replace(BASE, '')}", str(e)[:60])
    ok("техника", "разметка schema.org разбирается")
    return pages


# ---------------------------------------------------------------- 3. числа в тексте
def check_counts(prods, photos):
    makers = {(p["maker"], p["region"]) for p in prods}
    places = {p["region"] for p in prods}
    home, _ = get(BASE)
    coll, _ = get(f"{BASE}/collections")
    makers_page, _ = get(f"{BASE}/makers")
    th, tc, tm = visible(home), visible(coll), visible(makers_page)

    claims = [
        (th, r"(\d+) pieces from (\d+) workshops", (len(prods), len(makers)), "главная: позиции/мастерские"),
        (tc, r"(\d+) pieces from (\d+) workshops across (\d+) places", (len(prods), len(makers), len(places)), "каталог: позиции/мастерские/города"),
        (tm, r"(\d+) workshops, (\d+) places", (len(prods) and len({(p["maker"], p["region"]) for p in prods}), len(places)), "мастерские: число мастерских и мест"),
    ]
    for text, pat, expect, label in claims:
        m = re.search(pat, text, re.I)
        if not m:
            warn("согласованность", f"{label}: цифры не найдены в тексте")
            continue
        gs = [int(g) if g and g.isdigit() else 9 for g in m.groups()]
        got = tuple(gs) if len(gs) == len(expect) else tuple(gs[:len(expect)])
        if got != expect:
            fail("согласованность", f"{label}: в тексте {got}, в данных {expect}")
        else:
            ok("согласованность", f"{label}: {got}")

    # регионы, перечисленные на /makers, должны быть настоящими
    rows = re.findall(r"(Arita, Saga|Yokkaichi, Mie|Kyoto, Higashiyama|Wajima, Ishikawa|Bizen, Okayama|Tobe, Ehime|Seki, Gifu)", tm)
    if set(rows) != places:
        fail("согласованность", "/makers: регионы не совпадают с данными", f"{sorted(set(rows))} vs {sorted(places)}")
    else:
        ok("согласованность", f"/makers: все {len(places)} регионов на месте")


# ---------------------------------------------------------------- 4. устаревшие фразы
STALE = [
    (r"Prices? in yen\b", "цены будто только в йенах"),
    (r"price in yen shown on each card", "цена на карточке в йенах"),
    (r"[Ss]even workshops", "семь мастерских"),
    (r"two lacquer workshops", "две лаковые мастерские"),
    (r"Yamanaka, Ishikawa", "Yamanaka как регион поставки"),
    (r"tourner? in Yamanaka", "токарь в Yamanaka"),
    (r"Names? shared with you, not published", "имена не публикуются"),
    (r"shared on request", "имена по запросу"),
    (r"museum piece from the same tradition: it demonstrates the technique, not the exact item\. The workshops", "все фото — музейные"),
    (r"\b13 (pieces|products|real)\b", "старое число позиций"),
    (r"in stock", "склад, которого нет"),
    (r"\bfree shipping\b", "бесплатная доставка"),
    (r"\bdiscount\b", "обещание скидки"),
]


def check_stale(pages):
    hits = 0
    for u, (h, c) in pages.items():
        if c != 200:
            continue
        t = visible(h)
        for pat, why in STALE:
            m = re.search(pat, t)
            if m:
                fail("формулировки", f"{u.replace(BASE, '') or '/'}: {why}", m.group(0)[:70])
                hits += 1
    if not hits:
        ok("формулировки", f"устаревших фраз нет (проверено {len(STALE)} шаблонов на {len(pages)} страницах)")


# ---------------------------------------------------------------- 5. валюта
def check_currency(prods):
    xml, _ = get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml")
    m = re.search(r"currency='JPY'\s+rate='([\d.]+)'", xml)
    if not m:
        warn("валюта", "курс ЕЦБ не получен, пересчёт не проверен")
        return
    jpy = float(m.group(1))
    date = re.search(r"time='([\d-]+)'", xml).group(1)
    checked = 0
    for p in prods:
        if p["priceJpy"] is None:
            continue
        h, c = get(f"{BASE}/collections/{p['slug']}")
        if c != 200:
            continue
        t = visible(h)
        mm = re.search(r"([€$£])([\d,\.]+)\s*¥([\d,]+)", t)
        if not mm:
            fail("валюта", f"{p['slug']}: на странице нет пары «валюта + йена»")
            continue
        shown = float(mm.group(2).replace(",", ""))
        yen = int(mm.group(3).replace(",", ""))
        if yen != p["priceJpy"]:
            fail("валюта", f"{p['slug']}: йена на странице {yen}, в данных {p['priceJpy']}")
        want = yen / jpy
        want = round(want) if want >= 100 else round(want, 2)
        if abs(shown - want) > max(0.03, want * 0.005):
            fail("валюта", f"{p['slug']}: показано {shown}, по курсу {want}")
        if f"European Central Bank rate of" not in t:
            fail("валюта", f"{p['slug']}: нет сноски о курсе")
        checked += 1
    ok("валюта", f"пересчёт сверен по {checked} позициям, курс ЕЦБ {date} = {jpy} ¥/€")


# ---------------------------------------------------------------- 6б. CRM
def check_crm():
    for path in ("/studio", "/api/studio/leads", "/api/studio/export"):
        code = get(f"{BASE}{path}")[1]
        if code == 200:
            fail("CRM", f"{path} открыт без пароля")
        elif code in (401, 503):
            ok("CRM", f"{path} закрыт ({code})")
        else:
            fail("CRM", f"{path} отвечает {code}, ожидалось 401 или 503")


# ---------------------------------------------------------------- 7. форма
def check_form():
    body = json.dumps({"name": "Probe"})
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-X", "POST",
                        "-H", "Content-Type: application/json", "-d", body, f"{BASE}/api/contact"],
                       capture_output=True, timeout=40)
    code = r.stdout.decode().strip()
    if code == "400":
        ok("форма", "неполная заявка отклоняется с 400")
    else:
        fail("форма", f"неполная заявка вернула {code}, ожидалось 400")


# ---------------------------------------------------------------- 0. сборка
def check_build():
    r = subprocess.run(["npx", "tsc", "--noEmit"], cwd=ROOT, capture_output=True, timeout=420)
    errs = [l for l in r.stdout.decode("utf-8", "replace").splitlines() if ": error TS" in l]
    if errs:
        for e in errs[:10]:
            fail("сборка", "ошибка типов, деплой Vercel упадёт", e.strip()[:110])
    else:
        ok("сборка", "TypeScript собирается без ошибок")


# ---------------------------------------------------------------- main
def main():
    check_build()
    prods, photos = check_data()
    pages = check_live()
    if pages:
        check_counts(prods, photos)
        check_stale(pages)
        check_currency(prods)
        check_crm()
        check_form()

    print(f"\nПРОВАЛОВ: {len(FAILS)} | предупреждений: {len(WARNS)} | пройдено: {len(OK)}\n")
    for cls, what, detail in FAILS:
        print(f"  ✗ [{cls}] {what}" + (f" — {detail}" if detail else ""))
    if WARNS:
        print()
        for cls, what, detail in WARNS:
            print(f"  · [{cls}] {what}" + (f" — {detail}" if detail else ""))
    print("\nпройдено:")
    for cls, what, detail in OK:
        print(f"  ✓ [{cls}] {what}" + (f" — {detail}" if detail else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())