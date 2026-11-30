"""Аудит живого сайта mugeneki.com: код ответа и ключевые тексты по всем страницам sitemap."""
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog_data import CATALOG  # noqa: E402

BASE = "https://mugeneki.com"
UA = "MugenikiAudit/2.0"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read().decode("utf-8", "replace")


def yens(n):
    return f"{n:,}"


PAGE_CHECKS = {
    "/": [
        "Ceramics, lacquerware and blades",
        "priced as the workshops publish them",
        "44 pieces",
    ],
    "/collections": [
        "SAJITOUKI",
        "EXW Japan",
        "Availability",
    ],
    "/wholesale": [
        "eleven cents a piece",
        "twenty-three for the knife",
        "Landed",
    ],
    "/makers": ["Seki", "Arita"],
    "/crafts": ["Arita", "Kyoto"],
    "/hospitality": ["hotel"],
    "/engraving": ["Seki", "engrav"],
    "/restoration": ["kintsugi"],
    "/contact": [],
}


def main():
    status, sm = get(f"{BASE}/sitemap.xml")
    urls = re.findall(r"<loc>([^<]+)</loc>", sm)
    print(f"sitemap: HTTP {status}, страниц {len(urls)}\n")

    rows, problems, product_missing = [], [], []
    by_slug = {p["slug"]: p for p in CATALOG}

    for u in urls:
        path = u.replace(BASE, "") or "/"
        try:
            code, html = get(u)
        except urllib.error.HTTPError as e:
            rows.append((path, e.code, "—", ["HTTP " + str(e.code)]))
            problems.append(f"{path} → HTTP {e.code}")
            continue
        misses = []
        checks = []
        if path in PAGE_CHECKS:
            checks = PAGE_CHECKS[path]
        elif path.startswith("/collections/"):
            slug = path.split("/")[-1]
            p = by_slug.get(slug)
            if p:
                checks = ["Availability and export", p["nameJa"].split()[0]]
                if p.get("priceJpy"):
                    checks.append("¥" + yens(p["priceJpy"]))
                    checks.append("Price in Japan, ex-works" if (p.get("priceNote") or "").startswith("EXW")
                                  else "Price in Japan")
            if slug in ("toa-kitchen-shears", "toa-santoku-aus8"):
                checks += ["quotation No. 3 of 25.11.2026", "MADE IN SEKI JAPAN"]
        else:
            checks = []
        for c in checks:
            if c.lower() not in html.lower():
                misses.append(c)
                if path.startswith("/collections/"):
                    product_missing.append((path, c))
        title = re.search(r"<title>(.*?)</title>", html, re.S)
        label = (title.group(1).strip()[:60] if title else "—")
        rows.append((path, code, label, misses))
        if code != 200:
            problems.append(f"{path} → HTTP {code}")

    bad = [r for r in rows if r[2] != "—" and r[1] != 200 or r[3]]
    print(f"{'страница':40} {'код':>4}  чего не нашли")
    for path, code, _label, misses in rows:
        mark = "OK" if not misses else "НЕТ: " + ", ".join(misses)
        print(f"{path:40} {code:>4}  {mark}")

    print(f"\nстраниц проверено: {len(rows)}; с замечаниями: {len(bad)}")
    if problems:
        print("HTTP-проблемы:", *problems, sep="\n  ")
    if product_missing:
        print("пропуски в карточках:", *[f"{p}: {c}" for p, c in product_missing], sep="\n  ")

    out = Path(__file__).resolve().parents[2] / "cache/scratch"
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit_live.json").write_text(
        json.dumps([{"url": r[0], "code": r[1], "title": r[2], "missing": r[3]} for r in rows],
                   ensure_ascii=False, indent=1), encoding="utf-8")
    print("детали:", out / "audit_live.json")


if __name__ == "__main__":
    main()
