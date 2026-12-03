import json, os, re, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "MugenikiCatalogueBot/1.0 (contact: contact@mugeneki.com)"
OUT = "public/catalogue"

# slug -> (search term, must-match words in the file title)
WANTED = [
    ("konoha-round-donburi", "Arita ware bowl porcelain", ["bowl"]),
    ("kohanako-round-donburi", "Kakiemon floral bowl Arita", ["bowl"]),
    ("kanure-mug", "Arita cups and saucers porcelain", ["cup"]),
    ("hana-musubi-bowl", "Arita ware dish Quail Design", ["dish"]),
    ("sanbo-naburi-bowl", "Arita bowl enameling Peabody", ["bowl"]),
    ("rinka-plate-large", "Arita charger VOC emblem", ["charger", "dish"]),
    ("kikuzaki-oval-plates", "Arita dish Prunus Bamboo", ["dish"]),
    ("rib-hakkaku-plate", "Decagonal plate Tiger Tree Arita", ["plate", "dish"]),
    ("shinogi-soba-cup", "Arita dish Rooster Design", ["dish"]),
    ("shochikubai-small-dish-set", "Imari dish cranes", ["dish"]),
    ("kashogama-tea-bowls", "Shino chawan tea bowl", ["chawan", "bowl"]),
    ("kashogama-mizusashi", "mizusashi water jar Japanese", ["jar", "mizusashi"]),
    ("kashogama-hotel-tableware", "Kyoto ware square dishes Edo", ["dish"]),
    ("dessert-cup-large", "Arita ware cup porcelain", ["cup"]),
    ("saji-manpuku-donabe", "clay pot Japanese cooking", ["pot", "nabe", "donabe"]),
    ("saji-yamabuki-rice-pot", "rice cooker Japanese ceramic", ["pot", "rice", "cooker"]),
    ("saji-ikki-sanyaku", "Japanese earthenware pot lid", ["pot", "nabe", "donabe", "bowl"]),
    ("saji-hagama-donabe", "Japanese rice pot iron", ["pot", "rice", "nabe", "donabe"]),
    ("saji-an-kyusu", "teapot Japanese ceramic", ["pot", "teapot", "kyusu"]),
    ("saji-ohitsu-white", "rice bowl Japanese ceramic", ["bowl", "rice"]),
    ("saji-caldera-pot", "earthenware pot cooking table", ["pot"]),
    ("maruyoshi-tsuyatsuya-rice-pot", "clay pot rice Japan", ["pot", "rice", "nabe", "donabe"]),
    ("maruyoshi-manmaru-ohitsu", "rice bowl Japanese lacquer", ["bowl", "rice"]),
    ("maruyoshi-tsuyatsuya-rice-bowl", "Japanese rice bowl porcelain", ["bowl", "rice"]),
    ("maruyoshi-mazemaze-bowl", "Japanese small bowl ceramic", ["bowl"]),
    ("maruyoshi-benry-teapot-hira", "Japanese teapot ceramic kyusu", ["teapot", "kyusu", "pot"]),
    ("maruyoshi-ippuku-bowl", "Japanese tea bowl cup", ["bowl", "cup", "chawan"]),
    ("bizen-guinomi-medium", "sake cup stoneware Japanese", ["sake", "cup", "guinomi"]),
    ("bizen-guinomi-small", "sake cup ceramic Japanese", ["sake", "cup", "guinomi"]),
    ("bizen-round-plate-5sun", "Bizen ware plate", ["plate", "dish", "Bizen"]),
    ("bizen-flower-plate", "Bizen ware dish", ["dish", "plate", "Bizen"]),
    ("bizen-hibi-spoon", "Japanese ceramic spoon", ["spoon"]),
    ("kagetsu-inaho-white-2gou", "Japanese cooking pot ceramic", ["pot", "nabe", "donabe"]),
    ("kagetsu-inaho-white-3gou", "Japanese pot clay cooking", ["pot", "nabe", "donabe"]),
    ("kagetsu-inaho-white-4gou", "Japanese earthenware pot", ["pot", "nabe", "donabe"]),
    ("taya-hibi-soup-bowl", "Wajima lacquer bowl", ["bowl", "lacquer"]),
    ("taya-lacquer-spoon", "lacquer spoon Japan lacquerware", ["spoon"]),
    ("taya-saigetsu-deep-bowl", "Japanese lacquer bowl urushi", ["bowl", "lacquer"]),
    ("baizan-jimoto-mug", "Japanese mug cup ceramic", ["mug", "cup"]),
    ("baizan-karakusa-mug", "Japanese mug porcelain", ["mug", "cup"]),
    ("toa-kitchen-shears", "shears tailors scissors", ["shears", "scissors"]),
    ("toa-washou-scissors", "scissors Edo period Japan", ["scissors"]),
    ("toa-kitchen-scissors-tdk-9", "scissors museum Japan metal", ["scissors"]),
    ("toa-santoku-aus8", "Japanese santoku knife", ["knife", "santoku"]),
]

GOOD_LICENSE = ("cc0", "public domain", "cc by 3.0", "cc by 4.0", "cc by-sa 4.0", "cc by-sa 3.0")

# заведомо неподходящие кадры: другая традиция, бытовые фото, гравюры
BAD_TITLE = ("agma", "tripod and pot", "geisha playing", "samgyeopsal", "uke-e", "woodblock")


def api(params):
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def clean(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def search(term, limit=14):
    data = api({
        "action": "query",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {term}",
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|extmetadata",
        "iiurlwidth": "1400",
    })
    out = []
    for page in (data.get("query", {}).get("pages", {}) or {}).values():
        ii = (page.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        out.append({
            "title": page.get("title"),
            "thumb": ii.get("thumburl"),
            "page": ii.get("descriptionurl"),
            "w": ii.get("width"),
            "h": ii.get("height"),
            "license": clean(meta.get("LicenseShortName", {}).get("value")),
            "licenseUrl": clean(meta.get("LicenseUrl", {}).get("value")),
            "artist": clean(meta.get("Artist", {}).get("value")) or "Unknown",
            "credit": clean(meta.get("Credit", {}).get("value")),
        })
    return out


def download(url, path, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            if len(data) < 8000:
                raise RuntimeError(f"small file {len(data)}")
            with open(path, "wb") as f:
                f.write(data)
            return len(data)
        except Exception as e:
            last = e
            time.sleep(2.5)
    raise last


os.makedirs(OUT, exist_ok=True)
result = {}
if os.path.exists("src/data/photos.json"):
    with open("src/data/photos.json") as f:
        result = json.load(f)
used = {v.get("title") for v in result.values() if v.get("title")}

for slug, term, must in WANTED:
    if slug in result:
        print(f"{slug}: фото уже есть, пропускаю", flush=True)
        continue
    candidates = []
    for c in search(term):
        lic = (c.get("license") or "").lower()
        title = (c.get("title") or "")
        if not any(lic.startswith(g) or g in lic for g in GOOD_LICENSE):
            continue
        if title in used:
            continue
        if any(b in title.lower() for b in BAD_TITLE):
            continue
        if must and not any(m.lower() in title.lower() for m in must):
            continue
        if (c.get("w") or 0) < 800:
            continue
        candidates.append(c)
    if not candidates:
        print(f"{slug}: NO CANDIDATE for {term}", flush=True)
        continue
    cand = candidates[0]
    used.add(cand["title"])
    path = f"{OUT}/{slug}.jpg"
    try:
        size = download(cand["thumb"], path)
    except Exception as e:
        print(f"{slug}: download failed {e}", flush=True)
        continue
    cand["local"] = f"/catalogue/{slug}.jpg"
    cand["bytes"] = size
    result[slug] = cand
    print(f"{slug}: {size // 1024} KB | {cand['license']} | {cand['artist'][:40]} | {cand['title'][:60]}", flush=True)
    time.sleep(0.6)

with open("src/data/photos.json", "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print(f"\n{len(result)}/{len(WANTED)} downloaded -> src/data/photos.json")