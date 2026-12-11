"""Генерирует src/data/products.ts из scripts/catalog_data.py.

Единственный источник данных каталога — catalog_data.CATALOG. Правки вносятся
там, этот скрипт только перекладывает их в TypeScript для сайта.

Цены опта берутся из scripts/pricing_model.py — единственного источника
расчёта: подтверждённые условия мастерских плюс логистика.
"""
import json
import pathlib

from catalog_data import CATALOG
import pricing_model as pm
from pricing_model import build as build_pricing

PRICING = {row["slug"]: row for row in build_pricing()["items"]}

FIELDS = [
    ("slug", "slug"), ("name", "name"), ("nameJa", "nameJa"),
    ("maker", "maker"), ("makerJa", "makerJa"),
    ("region", "region"), ("regionJa", "regionJa"),
    ("technique", "technique"), ("category", "category"), ("use", "use"),
    ("size", "size"), ("priceJpy", "priceJpy"), ("priceNote", "priceNote"),
    ("moq", "moq"), ("leadTime", "leadTime"), ("exportStatus", "exportStatus"),
    ("source", "source"), ("sourceLabel", "sourceLabel"),
    ("checked", "checked"), ("swatch", "swatch"), ("notes", "notes"),
    ("confirmed", "confirmed"), ("wholesale", "wholesale"),
    ("exwEur", "exwEur"), ("vol", "vol"), ("singleNote", "singleNote"), ("minOrder", "minOrder"),
]

HEAD = '''export type Product = {
  slug: string;
  name: string;
  nameJa: string;
  maker: string;
  makerJa: string;
  region: string;
  regionJa: string;
  technique: string;
  category: "Tableware" | "Tea" | "Lacquerware" | "Blades" | "Gifting";
  use: string;
  size: string;
  priceJpy: number | null;
  priceNote: string;
  moq: string;
  leadTime: string;
  exportStatus: string;
  source: string;
  sourceLabel: string;
  checked: string;
  swatch: string;
  notes: string;
  /** true — цена мастерской подтверждена письмом, false — считаем по коридору. */
  confirmed: boolean;
  /** Наша оптовая цена за штуку по объёмам, политика «предоплата, под заказ». */
  wholesale: { at250: number | null; at500: number | null; at1000: number | null } | null;
  /** Себестоимость мастерской в евро на штуку (EXW). */
  exwEur: number | null;
  /** Объём места в м³ на штуку. */
  vol: number | null;
  /** Английская строка для карточки: как мастерская берёт штучные заказы. */
  singleNote: string | null;
  /** Минимальное количество, которое берёт мастерская. */
  minOrder: number | null;
};

/**
 * Every price below is published by the workshop itself in Japan, read on the
 * date in `checked`. Most are shop prices with consumption tax included. Where
 * a workshop has given us its own trade sheet, the price is that sheet's
 * ex-works figure and `priceNote` says so. No wholesale or export price is
 * derived here: those are quoted per order. Where a workshop publishes no
 * price, the field is null and the card says so instead of guessing.
 *
 * `wholesale` is our own quotation, computed in scripts/pricing_model.py from
 * the workshop's confirmed share of retail plus freight and handling. It is
 * shown only where the workshop has named its price; elsewhere it is null and
 * the page says the price is on request.
 */
export const products: Product[] = [
'''

TAIL = '''];

/**
 * Числа расчёта цены — те же, что в модели: scripts/pricing_model.py.
 * Страница считает цену из них в браузере, поэтому видно, как она падает с объёмом.
 */
export const pricing = {
  fx: __FX__,
  fxDate: "__FXDATE__",
  freight: __FREIGHT__,
  fixed: __FIXED__,
  packaging: __PACK__,
  breakage: __BREAK__,
  finance: __FIN__,
  duty: __DUTY__,
  margin: 1.6,
};

export const collections = Array.from(
  new Map(products.map((p) => [p.category, products.filter((x) => x.category === p.category)])).entries()
).map(([name, items]) => ({ name, items }));

export function getProduct(slug: string) {
  return products.find((p) => p.slug === slug);
}

export function formatYen(v: number | null) {
  if (v === null) return "Price on request";
  return `¥${v.toLocaleString("en-US")}`;
}
'''


def ts_value(key, value):
    if key == "priceJpy":
        return "null" if value is None else str(value)
    return json.dumps(value, ensure_ascii=False)


SINGLE_EN = {
    "yes": "The workshop supplies single pieces.",
    "sample": "A single piece comes as a paid sample, at the price shown.",
    "fee": "Small quantities are accepted; below the workshop's packing threshold a packing fee is added.",
    "shop": "Sold piece by piece in the workshop's own shop in Japan; wholesale terms are not confirmed yet.",
    "unknown": "Single-piece terms are not confirmed yet.",
}


def single_note(row):
    s = row.get("single")
    if not s:
        return None
    if s.get("status") == "no":
        q = s.get("minQty") or row.get("minOrder")
        return f"The workshop takes orders from {q} pieces." if q else SINGLE_EN["unknown"]
    return SINGLE_EN.get(s.get("status") or "unknown", SINGLE_EN["unknown"])


def priced(p):
    """Добавляет к позиции каталога себестоимость, нашу оптовую цену и условия поштучной работы."""
    row = PRICING.get(p["slug"])
    if not row:
        return {**p, "confirmed": False, "wholesale": None,
                "exwEur": None, "vol": None, "singleNote": None, "minOrder": None}
    t = row["tiers"]
    def at(q):
        v = t.get(str(q)) or t.get(q)
        return None if not v else round(v["P1"], 2)
    return {**p,
            "confirmed": bool(row["confirmed"]),
            "wholesale": None if row["exw"] is None else {"at250": at(250), "at500": at(500), "at1000": at(1000)},
            "exwEur": None if row["exw"] is None else round(row["exw"], 4),
            "vol": row["vol"],
            "singleNote": single_note(row),
            "minOrder": row["minOrder"]}


blocks = []
for p in CATALOG:
    p = priced(p)
    lines = ["  {"]
    for key, _ in FIELDS:
        lines.append(f"    {key}: {ts_value(key, p.get(key))},")
    lines.append("  },")
    blocks.append("\n".join(lines))

tail = (TAIL.replace("__FX__", str(pm.FX_EUR_JPY)).replace("__FXDATE__", "10.12.2026")
            .replace("__FREIGHT__", str(pm.FREIGHT_M3))
            .replace("__FIXED__", str(pm.ORIGIN_FIXED + pm.DEST_FIXED))
            .replace("__PACK__", str(pm.PACKAGING))
            .replace("__BREAK__", str(pm.BREAKAGE))
            .replace("__FIN__", str(pm.FINANCE))
            .replace("__DUTY__", str(pm.DUTY)))
out = pathlib.Path("src/data/products.ts")
out.write_text(HEAD + "\n".join(blocks) + "\n" + tail, encoding="utf-8")

with_price = sum(1 for p in CATALOG if p.get("priceJpy"))
print(f"saved {out}: {len(CATALOG)} товаров, из них с ценой {with_price}")
print("мастерские:", sorted({p["maker"] for p in CATALOG}))
