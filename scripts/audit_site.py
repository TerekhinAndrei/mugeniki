import re, json, subprocess, html as htmllib, os, concurrent.futures as cf
from urllib.parse import urljoin, urlparse

BASE = "https://mugeneki.com"

def get(url, timeout=40):
    r = subprocess.run(["curl", "-sL", "-o", "-", "-w", "\n@@%{http_code}", "--max-time", "30", url],
                       capture_output=True, timeout=timeout)
    body = r.stdout.decode("utf-8", "replace")
    if "\n@@" in body[-8:]:
        body, code = body.rsplit("\n@@", 1)
        return body, int(code.strip())
    return body, 0

html, code = get(BASE + "/sitemap.xml")
urls = re.findall(r"<loc>([^<]+)</loc>", html)
print("sitemap:", len(urls), "адресов, ответ", code)

checks = {}
def audit(u):
    h, c = get(u)
    out = {"status": c, "size": len(h)}
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    out["title"] = re.sub(r"\s+", " ", t.group(1)).strip() if t else ""
    out["h1"] = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    out["desc"] = bool(re.search(r'name="description"', h))
    out["canon"] = re.search(r'rel="canonical" href="([^"]+)"', h)
    out["canon"] = out["canon"].group(1) if out["canon"] else ""
    raw = re.findall(r'<img[^>]+src="([^"]+)"', h)
    out["imgs"] = [htmllib.unescape(x) for x in raw]
    out["links"] = sorted(set(re.findall(r'href="(/[^"#]*)"', h)))
    out["text"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))
    out["noindex"] = bool(re.search(r'noindex', h))
    return u, out

with cf.ThreadPoolExecutor(max_workers=8) as ex:
    res = dict(ex.map(audit, urls))

# 1. HTTP статусы
bad = [(u, d["status"]) for u, d in res.items() if d["status"] != 200]
print("\n== НЕ 200 ==", bad or "нет")

# 2. заголовки, h1, description
for u, d in res.items():
    probs = []
    if not d["title"]: probs.append("нет title")
    if len(d["h1"]) != 1: probs.append(f"h1×{len(d['h1'])}")
    if not d["desc"]: probs.append("нет description")
    if probs: print("META", u.replace(BASE, ""), "|", ", ".join(probs))

# 3. повторяющиеся title
from collections import Counter
tc = Counter(d["title"] for d in res.values())
dup = {k: v for k, v in tc.items() if v > 1 and k}
print("\n== одинаковые title ==", dup or "нет")

# 4. битые внутренние ссылки
all_links = set()
for d in res.values():
    all_links |= set(d["links"])
missing = sorted(l for l in all_links if l not in {urlparse(u).path for u in res})
print("\n== ссылки вне sitemap ==", len(missing))
def probe(p):
    _, c = get(BASE + p)
    return p, c
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for p, c in ex.map(probe, missing[:40]):
        if c != 200: print("  БИТАЯ", p, c)

# 5. битые картинки
imgs = set()
for d in res.values():
    imgs |= set(d["imgs"])
def pic(p):
    if p.startswith("/_next/image"):
        m = re.search(r"[?&]url=([^&]+)", p)
        real = "/" + htmllib.unescape(htmllib.unescape(m.group(1))).lstrip("/") if m else p
        _, c = get(BASE + real)
        return p, c
    _, c = get(BASE + p)
    return p, c
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    broken = [(p, c) for p, c in ex.map(pic, sorted(imgs)) if c != 200]
print("\n== картинок:", len(imgs), "| битых:", len(broken))
for p, c in broken[:15]: print("  ", p, c)

os.makedirs("cache/scratch", exist_ok=True)
json.dump({u: {k: v for k, v in d.items() if k != "text"} for u, d in res.items()},
          open("cache/scratch/audit.json", "w"), ensure_ascii=False)
with open("cache/scratch/audit_text.json", "w") as f:
    json.dump({u: d["text"] for u, d in res.items()}, f, ensure_ascii=False)
print("\nсохранено cache/scratch/audit.json")