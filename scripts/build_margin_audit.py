#!/usr/bin/env python3
"""Проверка цен каталога и маржи: одна страница для владельца.

Базы EXW: 東亜 — прайс мастерской; 佐治 — 掛け率 45 %; 田谷 — 70 % от розницы;
остальные — допущение 50 % (коридор 40–60 %), это помечено в таблице.
Landed = (EXW + фрахт 180 €/м³ × объём + 800 €/партия ÷ шт + упаковка 2,20 €) × 1,035.
Опт = landed / 0,625 (маржа 37,5 % от опта). Полка = опт × 2.
"""
import re
from pathlib import Path

JPY_EUR = 0.005731
FREIGHT_M3 = 180.0
FIXED = 800.0
PACKAGING = 2.20
BREAKAGE, FINANCE = 0.02, 0.015
GROSS_WHOLESALE = 0.625
VOLUME = {"Tableware": 0.0040, "Tea": 0.0020, "Lacquerware": 0.0015,
          "Blades": 0.0010, "Gifting": 0.0030}

SHARE = {"Saji Tōki": (0.45, "掛け率 45 %, письмо 24.11.2026"),
         "Taya Shikkiten": (0.70, "70 % от розницы, письмо 27.11.2026"),
         "Tōa Scissors": (1.00, "прайс EXW мастерской, 24.11.2026")}
DEFAULT_SHARE = (0.50, "допущение 50 % (коридор 40–60 %)")

src = Path(__file__).resolve().parents[1] / "src" / "data" / "products.ts"
text = src.read_text(encoding="utf-8")

items = []
for m in re.finditer(r'\{\s*slug:\s*"([^"]+)"([\s\S]*?)\n  \}', text):
    b = m.group(2)
    g = lambda k: (re.search(rf'{k}:\s*"([^"]*)"', b) or [None, ""])[1]
    pj = re.search(r"priceJpy:\s*(\d+|null)", b)
    price = int(pj.group(1)) if pj and pj.group(1) != "null" else None
    maker = g("maker")
    share, basis = SHARE.get(maker, DEFAULT_SHARE)
    cat = g("category")
    vol = VOLUME.get(cat, 0.003)
    row = dict(slug=m.group(1), name=g("name"), nameJa=g("nameJa"), maker=maker,
               cat=cat, price=price, share=share, basis=basis, vol=vol,
               exw_price=(g("priceNote") or "").startswith("EXW"))
    if price:
        exw = price * share * JPY_EUR
        land = (exw + FREIGHT_M3 * vol + FIXED / 600 + PACKAGING) * (1 + BREAKAGE + FINANCE)
        ws = land / GROSS_WHOLESALE
        row.update(exw=exw, land=land, ws=ws, margin=ws - land, margin_pct=1 - GROSS_WHOLESALE,
                   shelf=ws * 2, retail_eur=price * JPY_EUR)
    items.append(row)

priced = [r for r in items if r.get("land")]
by_maker = {}
for r in priced:
    by_maker.setdefault(r["maker"], []).append(r)

money = lambda x: f"€{x:,.2f}".replace(",", " ")


def table(rows):
    out = []
    for r in rows:
        out.append(
            f"""      <tr>
        <td><span class="ja">{r['nameJa']}</span><br><span class="en">{r['name']}</span></td>
        <td class="num">{'¥'+format(r['price'],',') if r['price'] else '—'}</td>
        <td class="num">{money(r['retail_eur'])}</td>
        <td class="num">{money(r['exw'])}</td>
        <td class="num">{money(r['land'])}</td>
        <td class="num strong">{money(r['ws'])}</td>
        <td class="num">{money(r['shelf'])}</td>
        <td class="num">{r['margin_pct']*100:.0f} %</td>
        <td class="tiny">{r['basis']}</td>
      </tr>"""
        )
    return "\n".join(out)


order = ["Saji Tōki", "Taya Shikkiten", "Tōa Scissors", "Kōyōgama", "Maruyoshi Tōki",
         "Gorobee-gama", "Kagetsu", "Baizan-gama", "Kashogama"]
sections = []
for maker in order:
    rows = by_maker.get(maker)
    if not rows:
        continue
    avg = sum(r["margin"] for r in rows) / len(rows)
    sections.append(
        f"""  <h2>{maker} <span class="hint">{rows[0]['basis']}</span></h2>
  <table>
    <thead><tr><th>Позиция</th><th class="num">Цена в Японии</th><th class="num">то же в €</th>
      <th class="num">EXW</th><th class="num">Landed 600</th><th class="num">Наш опт</th>
      <th class="num">Полка</th><th class="num">Маржа</th><th>База</th></tr></thead>
    <tbody>
{table(rows)}
    </tbody>
  </table>
  <p class="avg">Средняя маржа по мастерской: {money(avg)} с предмета при 600 шт.</p>"""
    )

taya_shelf = [r for r in by_maker.get("Taya Shikkiten", [])]
taya_max = max((r["shelf"] for r in taya_shelf), default=0)

html = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mugeniki — проверка цен и маржи</title>
<style>
  :root {{ --ink:#1f1b17; --muted:#7b7268; --line:#e2dbd1; --paper:#fbf9f5; --red:#8c3a2b; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink); font-family:Georgia,serif; line-height:1.55; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:52px 26px 80px; }}
  .kicker {{ font-family:"Helvetica Neue",Arial,sans-serif; font-size:.62rem; letter-spacing:.28em;
            text-transform:uppercase; color:var(--muted); }}
  h1 {{ font-size:1.9rem; font-weight:400; margin:.5rem 0 .3rem; }}
  .sub {{ color:var(--muted); font-size:.92rem; margin-bottom:2rem; max-width:70ch; }}
  h2 {{ font-size:1.05rem; font-weight:400; margin:2.4rem 0 .2rem; border-bottom:1px solid var(--ink); padding-bottom:.4rem; }}
  .hint {{ font-size:.66rem; font-family:"Helvetica Neue",Arial,sans-serif; letter-spacing:.06em;
           color:var(--muted); text-transform:none; }}
  table {{ width:100%; border-collapse:collapse; font-family:"Helvetica Neue",Arial,sans-serif; font-size:.74rem; margin-top:.8rem; }}
  th {{ text-align:left; font-size:.58rem; letter-spacing:.12em; text-transform:uppercase; color:var(--muted);
        font-weight:600; padding:0 6px 8px; border-bottom:1px solid var(--line); vertical-align:bottom; }}
  td {{ padding:8px 6px; border-bottom:1px solid var(--line); vertical-align:top; }}
  td.num {{ text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }}
  .strong {{ font-weight:600; }}
  .ja {{ font-size:.86rem; }}
  .en {{ color:var(--muted); font-size:.7rem; }}
  .tiny {{ font-size:.62rem; color:var(--muted); }}
  .avg {{ font-size:.78rem; color:var(--muted); margin:.6rem 0 0; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; margin:1.6rem 0 0; }}
  .card {{ background:#fff; border:1px solid var(--line); padding:16px 18px; }}
  .card b {{ display:block; font-family:"Helvetica Neue",Arial,sans-serif; font-size:1.5rem; font-weight:400; margin-bottom:.2rem; }}
  .card span {{ font-size:.72rem; color:var(--muted); font-family:"Helvetica Neue",Arial,sans-serif; }}
  .bad {{ color:var(--red); }}
  ul {{ font-size:.88rem; }}
  li {{ margin-bottom:.45rem; }}
  .note {{ margin-top:2.4rem; font-size:.76rem; color:var(--muted); border-top:1px solid var(--line); padding-top:1rem; }}
</style></head>
<body><div class="wrap">
  <p class="kicker">Mugeniki · проверка каталога · 30.11.2026</p>
  <h1>Цены, фото и маржа по 44 позициям</h1>
  <p class="sub">Что сверено с сайтами мастерских, где ошибки, что даёт наценка при 600 штуках в партии и во что превращается полка в евро.</p>

  <div class="cards">
    <div class="card"><b>37,5 %</b><span>маржа на опте при схеме «опт = landed ÷ 0,625»</span></div>
    <div class="card"><b>€3,21</b><span>маржа с самого дешёвого предмета каталога — 火襷スプーン, 五郎辺衛窯</span></div>
    <div class="card"><b>{money(taya_max)}</b><span>полка у 輪島塗 歳月 — вот главная проблема в ценах</span></div>
    <div class="card"><b>2</b><span>ошибки в ценах, найденные сверкой, — исправлены</span></div>
  </div>

  <h2>Что нашлось</h2>
  <ul>
    <li><b class="bad">土鍋 萬福 (佐治陶器)</b>: в каталоге стояло ¥3 740, а на странице товара такого варианта нет — 6号 стоит ¥5 500, 8号 ¥9 000, 9号 ¥11 000. Исправлено на ¥5 500 с размерами в карточке.</li>
    <li><b class="bad">デザートカップＬ (皓洋窯)</b>: ¥2 750 в каталоге против ¥2 800 на странице магазина. Исправлено на ¥2 800.</li>
    <li><b>Проверено и совпало</b>: 田谷漆器店 3 позиции (¥11 000 / ¥33 000 / ¥44 000) и 華月 3 позиции (¥19 800 / ¥24 200 / ¥33 000) — сверено по данным магазинов, совпадение точное. 佐治陶器 一器三役 ¥12 100, 羽釜の土鍋 ¥11 000, おひつ白 ¥2 400 (大 ¥3 600) — совпало.</li>
    <li><b>Не сверено</b>: 丸吉陶器, 五郎辺衛窯, 梅山窯 — их магазины собирают страницу скриптом, цену из кода не вытащить. Цены взяты с карточек при первом сборе (24–25.11), повторно не подтверждены.</li>
    <li><b>Фото</b>: 25 из 44 позиций с настоящими снимками мастерских, 19 — на цветных плашках (丸吉 6, 五郎辺衛 5, 東亜 4, 佐治 2, 梅山窯 2).</li>
  </ul>

  <h2>Маржа: как устроена наценка</h2>
  <ul>
    <li>Оптовая цена считается как landed ÷ 0,625 — это 60 % наценки на landed и 37,5 % маржи от нашей продажной. В этой марже уже сидят фрахт, обработка партии, упаковка, бой и финансирование, но ещё нет наших накладных: образцы, реклама, поездки, переводы, менеджмент.</li>
    <li>Полка = опт × 2 даёт рознице 50 % — обычный шаг для посуды в Европе, но для отелей и корпоративных подарков его можно ставить выше, там цена не сравнивается с соседней полкой.</li>
    <li>Одна и та же схема даёт совершенно разные деньги: おひつ白 приносит €6,48 с предмета, чайник 萬古急須 €26,44, лаковые 田谷 — €85–112. Самый слабый предмет каталога — спуно 火襷 у 五郎辺衛窯: €3,21.</li>
  </ul>

{chr(10).join(sections)}

  <h2>Вывод по марже</h2>
  <ul>
    <li><b>37,5 % — на нижней границе нормы для посредника</b>, который берёт на себя фрахт, таможню, бой и замену. В деньгах это так: 600 штук одной дешёвой позиции 佐治 (おひつ白) дают €3 900 валовой прибыли, 600 штук микса по линейке 佐治 — около €14 000. С рекламой €1 500–2 000 в месяц микс окупается, одиночная дешёвая позиция — нет. Разумно ставить опт = landed ÷ 0,55 (45 % маржи) для дешёвых предметов и держать 0,625 там, где мы боремся за объём.</li>
    <li><b>田谷 при 70 % от розницы в Европу по такой цене не проходит</b>: полка €451 за 汁椀 и €597 за 歳月 — это уже не посуда, а коллекционный предмет. Либо договариваться о 55–60 % от розницы (полка падает до €340–370), либо держать 田谷 только в корпоративных подарках и HoReCa-проектах, где цену не сравнивают с полкой.</li>
    <li><b>東亜 — самая здоровая база</b>: прайс EXW известен точно, landed предсказуем, маржа €6,22–23,66 с предмета, полка €33–126 — ровно тот коридор, который ждут отели и магазины.</li>
    <li><b>У пяти мастерских база EXW — допущение 50 %</b>. Пока её не подтвердили, любые расчёты по ним — сценарий, а не цена. Это первое, что надо спросить у 丸吉, 五郎辺衛, 皓洋窯, 梅山窯, 華月.</li>
  </ul>

  <p class="note">Курс 1 JPY = 0,005731 EUR (open.er-api, ЕЦБ, 30.11.2026). Объёмы упаковки — допущение по категориям. Пошлина ЕС на керамику принята 0 %, требует проверки по коду ТН ВЭД. Цены в йенах — розница Японии с налогом, кроме 東亜, где это EXW.</p>
</div></body></html>
"""

out = Path(__file__).resolve().parents[2] / "mugeniki-ceny-i-marzha.html"
out.write_text(html, encoding="utf-8")
print(f"готово: {out} ({out.stat().st_size} байт), позиций с ценой: {len(priced)}")
for maker in order:
    rows = by_maker.get(maker)
    if rows:
        print(f"  {maker:16} {len(rows):2} поз. | средняя маржа {money(sum(r['margin'] for r in rows)/len(rows))}")