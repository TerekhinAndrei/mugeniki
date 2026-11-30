#!/usr/bin/env python3
"""Одностраничник к встрече с 佐治陶器: цена → landed cost на 300/600/1000.

Считает по той же модели, что и build_economics_all.py:
EXW = розница × 掛け率 45 % (названа мастерской 24.11.2026),
landed = (EXW + фрахт + фикс. расходы партии / шт + упаковка) × (1 + бой + финансирование),
оптовая = landed / 0,625, полка = оптовая × 2.
"""
from pathlib import Path

JPY_EUR = 0.005702
FREIGHT_M3 = 180.0
ORIGIN_FIXED, DEST_FIXED = 450.0, 350.0
PACKAGING = 2.20
BREAKAGE, FINANCE = 0.02, 0.015
GROSS_WHOLESALE = 0.625
SAJI_SHARE = 0.45

ITEMS = [
    # slug, иероглифы, английское имя, розница ¥, объём м³/шт, склад
    ("saji-ohitsu-white", "おひつ白", "Ohitsu rice tub, white", 2400, 0.0040, True),
    ("saji-manpuku-donabe", "土鍋 萬福", "Manpuku donabe 8 gou", 3740, 0.0040, True),
    ("saji-hagama-donabe", "羽釜の土鍋", "Hagama donabe", 11000, 0.0040, False),
    ("saji-yamabuki-rice-pot", "山吹ごはん鍋", "Yamabuki rice pot", 12000, 0.0040, False),
    ("saji-ikki-sanyaku", "一器三役", "Ikki-sanyaku pot, three uses", 12100, 0.0040, False),
    ("saji-an-kyusu", "萬古急須【庵】", "Banko teapot An", 15000, 0.0020, False),
    ("saji-caldera-pot", "スペイン風土鍋 CALDERA", "Caldera Spanish-style pot", 33000, 0.0040, False),
]


def landed(exw: float, vol: float, qty: int) -> float:
    v = exw + FREIGHT_M3 * vol + (ORIGIN_FIXED + DEST_FIXED) / qty + PACKAGING
    return v * (1 + BREAKAGE + FINANCE)


def money(x: float) -> str:
    return f"€{x:,.2f}".replace(",", " ")


rows = []
for slug, ja, en, retail, vol, stock in ITEMS:
    exw_yen = retail * SAJI_SHARE
    exw = exw_yen * JPY_EUR
    land = {q: landed(exw, vol, q) for q in (300, 600, 1000)}
    ws = land[600] / GROSS_WHOLESALE
    rows.append(dict(slug=slug, ja=ja, en=en, retail=retail, exw_yen=exw_yen, exw=exw,
                     land=land, ws=ws, shelf=ws * 2, stock=stock))

body = "\n".join(
    f"""      <tr>
        <td><span class="ja">{r['ja']}</span><br><span class="en">{r['en']}</span></td>
        <td class="num">¥{r['retail']:,}</td>
        <td class="num">¥{r['exw_yen']:,.0f}</td>
        <td class="num">{money(r['exw'])}</td>
        <td class="num">{money(r['land'][300])}</td>
        <td class="num strong">{money(r['land'][600])}</td>
        <td class="num">{money(r['land'][1000])}</td>
        <td class="num">{money(r['ws'])}</td>
        <td class="num">{money(r['shelf'])}</td>
      </tr>"""
    for r in rows
)

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>佐治陶器 — landed cost on three volumes</title>
<style>
  :root {{ --ink:#1f1b17; --muted:#7b7268; --line:#e2dbd1; --paper:#fbf9f5; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink);
        font-family:Georgia,"Times New Roman",serif; line-height:1.55; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:56px 32px 72px; }}
  .kicker {{ font-family:"Helvetica Neue",Arial,sans-serif; font-size:.66rem; letter-spacing:.28em;
            text-transform:uppercase; color:var(--muted); }}
  h1 {{ font-size:2.05rem; font-weight:400; margin:.5rem 0 .2rem; letter-spacing:-.01em; }}
  .sub {{ color:var(--muted); font-size:.95rem; margin-bottom:2.4rem; }}
  table {{ width:100%; border-collapse:collapse; font-family:"Helvetica Neue",Arial,sans-serif;
           font-size:.78rem; margin-top:1rem; }}
  th {{ text-align:left; font-weight:600; font-size:.6rem; letter-spacing:.14em; text-transform:uppercase;
        color:var(--muted); padding:0 8px 10px; border-bottom:1px solid var(--ink); vertical-align:bottom; }}
  td {{ padding:11px 8px; border-bottom:1px solid var(--line); vertical-align:top; }}
  td.num {{ text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }}
  .strong {{ font-weight:600; }}
  .ja {{ font-size:.92rem; }}
  .en {{ color:var(--muted); font-size:.74rem; }}
  .cols {{ display:grid; grid-template-columns:1fr 1fr; gap:34px; margin-top:3rem; }}
  h2 {{ font-size:.68rem; font-family:"Helvetica Neue",Arial,sans-serif; letter-spacing:.2em;
       text-transform:uppercase; color:var(--muted); font-weight:600; margin:0 0 .8rem; }}
  ul {{ margin:0; padding-left:18px; font-size:.9rem; }}
  li {{ margin-bottom:.5rem; }}
  .note {{ margin-top:2.6rem; font-size:.78rem; color:var(--muted); border-top:1px solid var(--line);
          padding-top:1.2rem; }}
  .ask {{ background:#fff; border:1px solid var(--line); padding:22px 24px; }}
  @media print {{ body {{ background:#fff; }} .wrap {{ padding:24px; }} }}
</style>
</head>
<body>
<div class="wrap">
  <p class="kicker">Mugeniki · meeting note · 4 December 2026</p>
  <h1>佐治陶器 (Saji Tōki) — landed cost on 300 / 600 / 1 000 pieces</h1>
  <p class="sub">Yokkaichi Banko ware · ex-works at the 45 % share the workshop named · freight 180 €/m³, batch handling 800 €, packaging 2.20 €, 2 % breakage, 1.5 % finance</p>

  <table>
    <thead>
      <tr>
        <th>Piece</th><th class="num">Japan retail</th><th class="num">EXW 45 %</th>
        <th class="num">EXW, €</th><th class="num">Landed 300</th><th class="num">Landed 600</th>
        <th class="num">Landed 1 000</th><th class="num">Our wholesale</th><th class="num">Shelf, retail</th>
      </tr>
    </thead>
    <tbody>
{body}
    </tbody>
  </table>

  <div class="cols">
    <div class="ask">
      <h2>What we ask at the meeting</h2>
      <ul>
        <li>Written EXW offer for these seven pieces, with the 掛け率 confirmed (45 % is what we were told on 24.11).</li>
        <li>Volume steps 300 / 600 / 1 000 — how far the unit price moves at each.</li>
        <li>Which pieces are in stock (7 days) and which are made to order (about 3 months).</li>
        <li>Minimum first order — we understand ¥30 000 ex-works.</li>
        <li>Food-contact documents for the EU: declaration of compliance, test reports, glaze composition.</li>
        <li>Carton dimensions and gross weight per piece, so freight is not a guess.</li>
        <li>Packaging without plastic, and whether a private carton with our mark is possible.</li>
        <li>Payment terms and who issues the export documents.</li>
      </ul>
    </div>
    <div>
      <h2>How to read the numbers</h2>
      <ul>
        <li>Landed cost is what the piece costs us in Rotterdam or Hamburg, duty 0 % assumed for ceramics — to be confirmed by HS code before the first shipment.</li>
        <li>Our wholesale is landed ÷ 0.625, shelf is wholesale × 2 — the usual European tableware step.</li>
        <li>The four small pieces carry the fixed batch cost well; the CALDERA pot at 300 pieces is the one place where volume really matters.</li>
        <li>Nothing here is a purchase order. We buy only against a confirmed customer order.</li>
      </ul>
      <h2 style="margin-top:2rem">Source and date</h2>
      <ul>
        <li>Japan retail: sajitouki.shop-pro.jp, read 24.11.2026, tax included.</li>
        <li>45 % ex-works share: 佐治陶器 letter of 24.11.2026 — under revision, the offer on 4.12 replaces it.</li>
        <li>Rate 1 JPY = 0.005702 EUR (ECB, 18.11.2026).</li>
      </ul>
    </div>
  </div>

  <p class="note">Mugeniki · andrei@terekhindt.com · mugeneki.com — prepared 30.11.2026 for the online meeting with 中村 沙耶香, General Manager, Overseas Sales.</p>
</div>
</body>
</html>
"""

out = Path(__file__).resolve().parents[2] / "mugeniki-saji-razbor.html"
out.write_text(html, encoding="utf-8")
print(f"готово: {out} ({out.stat().st_size} байт)")
for r in rows:
    print(f"{r['ja'][:12]:14} EXW {money(r['exw']):8} landed600 {money(r['land'][600]):8} опт {money(r['ws']):8} полка {money(r['shelf'])}")