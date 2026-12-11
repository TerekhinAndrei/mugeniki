#!/usr/bin/env python3
"""Mugeniki — единая модель цен.

Источник данных: scripts/catalog_data.py (каталог) + подтверждённые письмами
условия мастерских (см. CONFIRMED ниже, с датой и цитатой).

Считает по одной формуле:
    EXW € = база мастерской
    landed = (EXW + фрахт×объём + фикс.партии/шт + упаковка) × (1 + бой) × (1 + финансы) × (1 + пошлина)
    цена клиенту = landed × множитель политики
    наша прибыль = цена − landed

Политики:
    P1 «предоплата, под заказ»  множитель 1.60 (маржа 37.5 %)
    P2 «со склада в ЕС»         множитель 2.00 (маржа 50 %)
    P3 «брокер, без товара»     комиссия 12 % от суммы заказа

Запуск: python3 scripts/pricing_model.py
Пишет:  scripts/pricing.json, scripts/mugeniki-ceny.xlsx,
        ../mugeniki-pricing/data.js
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_DASH = ROOT.parent / "mugeniki-pricing"

# ---------------------------------------------------------------- курс и логистика
FX_EUR_JPY = 174.98          # ECB, 2026-12-10 (было 174.85 на 18.11.2026)
JPY_PER_EUR = 1 / FX_EUR_JPY

FREIGHT_M3 = 180.0           # A2: sea LCL Япония→ЕС, середина коридора 120–250 €/м³
ORIGIN_FIXED = 450.0         # A3: забор в Японии + экспортная декларация
DEST_FIXED = 350.0           # A4: растаможка в ЕС + доставка по стране
PACKAGING = 2.20             # A5: брендированная коробка + японская бумага
BREAKAGE = 0.02              # A6: бой и резерв качества
FINANCE = 0.015              # A7: деньги, курс, оборотка (при предоплате почти ноль)
DUTY = 0.0                   # A8: пошлина по EPA ЕС—Япония с заявлением о происхождении

POLICIES = [
    dict(id="P1", name="Предоплата, под заказ", multiplier=1.60, commission=None,
         note="Клиент платит 100 % вперёд, мастерская делает 2–3 мес. Наших денег 0."),
    dict(id="P2", name="Со склада в ЕС", multiplier=2.00, commission=None,
         note="Мы держим склад и отгружаем за 48 ч: маржа выше, но нужны деньги и место."),
    dict(id="P3", name="Брокер, без товара", multiplier=None, commission=0.12,
         note="Мы сводим клиента и мастерскую, товар не покупаем: 12 % от суммы заказа."),
]

TIERS = [30, 100, 250, 500, 1000, 1900]

# Готовность мастерской работать поштучно. Только то, что сказано письмом.
# status: yes — берёт штучно; fee — берёт, но добавляет упаковочный сбор;
#         sample — единичная штука только как платный образец;
#         no — есть минимальный лот; shop — поштучно продаёт в своём магазине в Японии,
#         условие опта не подтверждено; unknown — не подтверждено.
SINGLE = {
    "Saji Tōki": dict(status="sample", minQty=1,
                      note="Единичную штуку мастерская даёт как платный образец по цене сделки (письмо 04.12.2026)."),
    "Maruyoshi Tōki": dict(status="yes", minQty=1,
                           note="Минимального лота нет; на экспорт просят коробками (письмо 03.12.2026)."),
    "Gorobee-gama": dict(status="fee", minQty=1,
                         note="Мелкие партии принимают, но ниже порога добавляют упаковочный сбор (письмо 01.12.2026)."),
    "Taya Shikkiten": dict(status="no", minQty=20,
                           note="Минимальный заказ 20 штук (письмо 23.11.2026)."),
    "Tōa Scissors": dict(status="yes", minQty=1,
                         note="Цены даны поштучно (прайс 24.11.2026), минимальный лот по позиции."),
    "Kōyōgama": dict(status="shop", minQty=1,
                     note="В своём магазине продаёт поштучно со склада; условие опта ещё не подтверждено."),
    "Kagetsu": dict(status="unknown", minQty=None, note="Условие поштучной работы не подтверждено."),
    "Baizan-gama": dict(status="unknown", minQty=None, note="Условие поштучной работы не подтверждено."),
}

# ---------------------------------------------------------------- подтверждённые условия
# basis: "share" — доля от японской розницы (с налогом);
#        "share_ex_tax" — доля от цены без налога;
#        "exw" — прямой EXW-прайс в йенах за штуку.
CONFIRMED = {
    "Saji Tōki": dict(basis="share", value=0.45, date="24.11.2026", payment="оплата до производства",
                      moq="по позиции", lead="2–3 мес",
                      quote="掛け率45%（11月24日に提示）", source="佐治陶器, письмо 24.11.2026"),
    "Maruyoshi Tōki": dict(basis="share", value=0.50, value_b="0.45", date="03.12.2026",
                           payment="前入金, оплата вперёд", moq="без MOQ, коробками", lead="по позиции",
                           quote="「まいもん」は掛率50％、「太樹」(TAIKI) は45％、お支払は前入金",
                           source="丸芳陶器 info@maruyoshi-touki.com"),
    "Gorobee-gama": dict(basis="share_ex_tax", value=0.70, date="01.12.2026",
                         payment="по договорённости", moq="от коробки", lead="по позиции",
                         quote="ECサイトの税抜き価格に対し70％（梱包費込み）", source="備前焼, письмо"),
    "Taya Shikkiten": dict(basis="share", value=0.70, date="23.11.2026", payment="по договорённости",
                           moq="20 шт", lead="2–3 мес",
                           quote="価格は小売価格の70％にて納入、最低注文数は20から",
                           source="田谷漆器店, письмо 23.11.2026"),
    "Tōa Scissors": dict(basis="exw", value=None, date="24.11.2026", payment="оплата до отгрузки",
                         moq="по позиции", lead="2–4 нед",
                         quote="EXW прайс из письма: кухонные ножницы ¥1 800, TDK-9 ¥1 100, сантоку AUS8 ¥6 000",
                         source="関の刃物, прайс-лист 24.11.2026"),
}

# мастерские, у которых условия ещё не подтверждены: считаем по коридору
CORRIDOR = dict(low=0.45, mid=0.52, high=0.60,
                note="Ориентир по отрасли: мастерская отдаёт 45–60 % розницы. До письма цену клиенту не фиксируем.")

# объём м³ на штуку: правило по типу позиции (A9, допущение)
VOL_RULES = [
    ("donabe", 0.0080), ("rice-pot", 0.0080), ("ohitsu", 0.0060), ("rice-bowl", 0.0030),
    ("teapot", 0.0030), ("mug", 0.0015), ("cup", 0.0015), ("guinomi", 0.0010),
    ("soba-choko", 0.0008), ("spoon", 0.0004), ("scissors", 0.0008), ("shears", 0.0012),
    ("santoku", 0.0006), ("knife", 0.0006), ("bowl", 0.0030), ("plate", 0.0020),
    ("dish", 0.0020), ("pot", 0.0060),
]


def volume_for(slug: str, category: str) -> tuple[float, str]:
    for key, vol in VOL_RULES:
        if key in slug:
            return vol, key
    return (0.0030 if category in ("Tableware", "Gifting") else 0.0015), "по категории"


def load_catalog():
    spec = importlib.util.spec_from_file_location("catalog_data", HERE / "catalog_data.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CATALOG


def exw_eur(item, corridor="mid"):
    """Себестоимость мастерской в € на штуку и как она получена."""
    maker = item["maker"]
    retail = item.get("priceJpy")
    c = CONFIRMED.get(maker)
    if c and c["basis"] == "exw":
        if retail:                      # прайс уже в йенах EXW
            return retail * JPY_PER_EUR, "EXW-прайс мастерской"
        return None, "цена не опубликована мастерской"
    if retail is None:
        return None, "цена не опубликована магазином"
    if c and c["basis"] == "share":
        return retail * c["value"] * JPY_PER_EUR, f"подтверждено: {int(c['value']*100)} % розницы"
    if c and c["basis"] == "share_ex_tax":
        return retail / 1.1 * c["value"] * JPY_PER_EUR, f"подтверждено: {int(c['value']*100)} % цены без налога"
    share = {"low": CORRIDOR["low"], "mid": CORRIDOR["mid"], "high": CORRIDOR["high"]}[corridor]
    return retail * share * JPY_PER_EUR, f"коридор: {int(share*100)} % розницы (не подтверждено)"


def landed(exw, vol, qty, with_shipping=True):
    v = exw
    if with_shipping:
        v += vol * FREIGHT_M3 + (ORIGIN_FIXED + DEST_FIXED) / qty + PACKAGING
    return v * (1 + BREAKAGE) * (1 + FINANCE) * (1 + DUTY)


def build(corridor="mid"):
    items = []
    for it in load_catalog():
        vol, why = volume_for(it["slug"], it["category"])
        exw, basis = exw_eur(it, corridor)
        single = SINGLE.get(it["maker"], dict(status="unknown", minQty=None,
                                              note="Условие поштучной работы не подтверждено."))
        row = dict(slug=it["slug"], name=it["name"], nameJa=it["nameJa"], maker=it["maker"],
                   makerJa=it["makerJa"], category=it["category"], region=it["region"],
                   retailJpy=it.get("priceJpy"), vol=vol, volWhy=why, exw=exw, basis=basis,
                   confirmed=it["maker"] in CONFIRMED, tiers={}, moq=it.get("moq"),
                   single=single, minOrder=single["minQty"],
                   leadTime=it.get("leadTime"), exportStatus=it.get("exportStatus"))
        for q in TIERS:
            if exw is None:
                row["tiers"][q] = None
                continue
            L = landed(exw, vol, q)
            L_ns = landed(exw, vol, q, with_shipping=False)
            p1 = L * 1.60
            p2 = L * 2.00
            row["tiers"][q] = dict(
                landed=round(L, 2), landedNoShip=round(L_ns, 2),
                P1=round(p1, 2), P1profit=round(p1 - L, 2), P1margin=round((p1 - L) / p1, 4),
                P2=round(p2, 2), P2profit=round(p2 - L, 2), P2margin=round((p2 - L) / p2, 4),
                P3commission=round(p1 * 0.12, 2),
                orderValueP1=round(p1 * q, 2), orderValueP2=round(p2 * q, 2),
                orderProfitP1=round((p1 - L) * q, 2), orderProfitP2=round((p2 - L) * q, 2),
            )
        items.append(row)
    return dict(fx=FX_EUR_JPY, tiers=TIERS, policies=POLICIES,
                logistics=dict(freight=FREIGHT_M3, origin=ORIGIN_FIXED, dest=DEST_FIXED,
                               packaging=PACKAGING, breakage=BREAKAGE, finance=FINANCE, duty=DUTY),
                confirmed={k: {kk: vv for kk, vv in v.items()} for k, v in CONFIRMED.items()},
                corridor=CORRIDOR, items=items)


def write_xlsx(data):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError:
        print("openpyxl нет — xlsx пропущен")
        return None
    wb = Workbook()
    bold = Font(bold=True)

    ws = wb.active
    ws.title = "Цены по объёмам"
    head = ["Мастерская", "Позиция", "Розница ¥", "База себестоимости", "EXW €", "Объём м³"]
    for q in TIERS:
        head += [f"landed {q}", f"P1 {q}", f"наша €/шт {q}"]
    ws.append(head)
    for c in ws[1]:
        c.font = bold
    for it in data["items"]:
        row = [it["maker"], it["name"], it["retailJpy"], it["basis"], it["exw"], it["vol"]]
        for q in TIERS:
            t = it["tiers"][q]
            row += [t["landed"], t["P1"], t["P1profit"]] if t else [None, None, None]
        ws.append([round(x, 2) if isinstance(x, float) else x for x in row])
    ws.freeze_panes = "C2"

    ws2 = wb.create_sheet("Сделка")
    ws2.append(["Мастерская", "Позиция", "Кол-во", "Политика", "Цена клиенту €/шт",
                "Сумма заказа €", "Наша прибыль €", "Наших денег до отгрузки €"])
    for c in ws2[1]:
        c.font = bold
    for it in data["items"]:
        if it["exw"] is None:
            continue
        for q in (30, 100, 250, 500):
            t = it["tiers"][q]
            for pid in ("P1", "P2"):
                ws2.append([it["maker"], it["name"], q, pid, t[pid],
                            t["orderValue" + pid], t["orderProfit" + pid], 0 if pid == "P1" else t["orderValue" + pid]])

    ws3 = wb.create_sheet("Условия мастерских")
    ws3.append(["Мастерская", "Основа", "Дата", "Оплата", "MOQ", "Срок", "Цитата"])
    for c in ws3[1]:
        c.font = bold
    for maker, c in CONFIRMED.items():
        ws3.append([maker, f'{c["basis"]} {c["value"] if c["value"] else ""}', c["date"], c["payment"],
                    c["moq"], c["lead"], c["quote"]])
    ws3.append(["Kōyōgama, Kagetsu, Baizan-gama", "коридор 45–60 %", "—", "—", "—", "—", CORRIDOR["note"]])

    ws4 = wb.create_sheet("Допущения")
    for k, v in [("Курс JPY/EUR", FX_EUR_JPY), ("Фрахт €/м³", FREIGHT_M3), ("Япония, фикс", ORIGIN_FIXED),
                 ("ЕС, фикс", DEST_FIXED), ("Упаковка €", PACKAGING), ("Бой", BREAKAGE),
                 ("Финансы", FINANCE), ("Пошлина", DUTY)]:
        ws4.append([k, v])
    ws4.append(["Объёмы м³", "правило: " + ", ".join(f"{k}={v}" for k, v in VOL_RULES)])

    path = HERE / "mugeniki-ceny.xlsx"
    wb.save(path)
    return path


def write_json(data):
    p = HERE / "pricing.json"
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_DASH.mkdir(exist_ok=True)
    (OUT_DASH / "data.js").write_text("window.MUGENIKI_PRICING = "
                                      + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    return p


if __name__ == "__main__":
    d = build()
    print(f"курс {d['fx']} ¥/€, позиций {len(d['items'])}, "
          f"подтверждённых мастерских {sum(1 for i in d['items'] if i['confirmed'])} позиций")
    p = write_json(d)
    x = write_xlsx(d)
    print("json:", p)
    print("xlsx:", x)
    for it in d["items"]:
        if it["exw"]:
            t = it["tiers"][250]
            print(f'{it["maker"]:16} {it["name"][:30]:32} exw {it["exw"]:7.2f} '
                  f'landed250 {t["landed"]:7.2f} P1 {t["P1"]:7.2f} наш {t["P1profit"]:6.2f} | {it["basis"]}')
