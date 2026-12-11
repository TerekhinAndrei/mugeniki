#!/usr/bin/env python3
"""Собирает дашборд-калькулятор цен из scripts/pricing.json.

Пишет ../mugeniki-pricing/index.html — один самодостаточный файл,
данные вшиты внутрь, внешних библиотек нет.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "mugeniki-pricing" / "index.html"

HTML = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mugeniki — цены и прибыль по объёму</title>
<style>
  :root{--ink:#1e1b18;--muted:#7d7469;--line:#e3dcd2;--paper:#fbf9f5;--card:#fff;
        --ok:#2f6b4f;--warn:#a8622a;--accent:#1e1b18}
  *{box-sizing:border-box}
  body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 -apple-system,"Helvetica Neue",Arial,sans-serif}
  .wrap{max-width:1180px;margin:0 auto;padding:34px 20px 70px}
  h1{font:400 2rem/1.15 Georgia,"Times New Roman",serif;margin:.2rem 0 .3rem;letter-spacing:-.01em}
  h2{font:600 .68rem/1 "Helvetica Neue",Arial,sans-serif;letter-spacing:.2em;text-transform:uppercase;
     color:var(--muted);margin:0 0 14px}
  .kicker{font:600 .64rem/1 "Helvetica Neue",Arial,sans-serif;letter-spacing:.28em;text-transform:uppercase;color:var(--muted)}
  .sub{color:var(--muted);margin:0 0 26px;max-width:70ch}
  .card{background:var(--card);border:1px solid var(--line);border-radius:3px;padding:20px 22px;margin-bottom:18px}
  .grid{display:grid;gap:18px}
  .calc{grid-template-columns:1.05fr .95fr}
  .row{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:12px}
  label{display:block;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-bottom:5px}
  select,input[type=number],input[type=text]{width:100%;padding:9px 10px;border:1px solid var(--line);
     border-radius:2px;background:#fff;font:inherit;color:var(--ink)}
  input[type=range]{width:100%}
  .f{flex:1 1 150px;min-width:130px}
  .out{display:grid;grid-template-columns:1fr 1fr;gap:12px}
  .metric{border:1px solid var(--line);border-radius:2px;padding:12px 13px;background:#fdfcfa}
  .metric .k{font-size:.68rem;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}
  .metric .v{font:600 1.32rem/1.25 Georgia,serif;margin-top:4px}
  .metric .s{font-size:.76rem;color:var(--muted);margin-top:2px}
  .big{grid-column:span 2}
  .big .v{font-size:1.7rem}
  .pills{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}
  .pill{border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 13px;font-size:.82rem;cursor:pointer}
  .pill[aria-pressed=true]{background:var(--accent);color:#fff;border-color:var(--accent)}
  table{width:100%;border-collapse:collapse;font-size:.8rem}
  th{text-align:right;font:600 .64rem/1.2 "Helvetica Neue",Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;
     color:var(--muted);padding:0 8px 9px;border-bottom:1px solid var(--ink);vertical-align:bottom}
  th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){text-align:left}
  td{padding:9px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;
     font-variant-numeric:tabular-nums}
  tr:hover td{background:#fdfbf7}
  .badge{display:inline-block;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;padding:2px 6px;border-radius:2px;margin-left:6px}
  .b-ok{background:#e7f1ea;color:var(--ok)}
  .b-warn{background:#f7ece1;color:var(--warn)}
  .scroll{max-height:520px;overflow:auto;border:1px solid var(--line);border-radius:3px;background:#fff}
  .scroll table{font-size:.78rem}
  .scroll thead th{position:sticky;top:0;background:#fff;z-index:1}
  .note{font-size:.8rem;color:var(--muted);max-width:88ch}
  .note b{color:var(--ink)}
  svg{width:100%;height:auto;display:block}
  .legend{display:flex;gap:18px;font-size:.78rem;color:var(--muted);margin-top:8px}
  .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;vertical-align:middle}
  @media(max-width:820px){.calc{grid-template-columns:1fr}.out{grid-template-columns:1fr}.big{grid-column:span 1}
    h1{font-size:1.5rem}.wrap{padding:22px 14px 60px}}
</style>
</head>
<body>
<div class="wrap">
  <p class="kicker">Mugeniki · внутренний расчёт</p>
  <h1>Цена и прибыль по объёму</h1>
  <p class="sub">Считает по подтверждённым условиям мастерских: Saji 45 %, Maruyoshi 50 %, Bizen 70 % цены без налога,
  Taya 70 %, Tōa — прайс EXW. Где мастерская ещё не назвала цену, стоит коридор и пометка «не подтверждено».</p>

  <div class="grid calc">
    <div class="card">
      <h2>Калькулятор</h2>
      <div class="row">
        <div class="f"><label>Мастерская</label><select id="maker"></select></div>
        <div class="f"><label>Позиция</label><select id="item"></select></div>
      </div>
      <div class="row">
        <div class="f"><label>Количество, шт</label><input type="number" id="qty" value="250" min="1" step="10"></div>
        <div class="f"><label>&nbsp;</label><input type="range" id="qrange" min="1" max="100" value="62"></div>
      </div>
      <div class="pills" id="policies"></div>
      <div class="row">
        <div class="f"><label>Курс ¥/€</label><input type="number" id="fx" step="0.01"></div>
        <div class="f"><label>Фрахт €/м³</label><input type="number" id="freight" step="5"></div>
        <div class="f"><label>Фикс партии €</label><input type="number" id="fixed" step="50"></div>
      </div>
      <div class="row">
        <div class="f"><label>Упаковка €</label><input type="number" id="pack" step="0.1"></div>
        <div class="f"><label>Бой, %</label><input type="number" id="brk" step="0.5"></div>
        <div class="f"><label>Финансы, %</label><input type="number" id="fin" step="0.5"></div>
        <div class="f"><label>Наценка ×</label><input type="number" id="mult" step="0.05"></div>
      </div>
      <p class="note" id="basis"></p>
    </div>

    <div class="card">
      <h2>Результат</h2>
      <div class="out">
        <div class="metric"><div class="k">Цена клиенту за штуку</div><div class="v" id="mPrice">—</div><div class="s" id="mPriceSub"></div></div>
        <div class="metric"><div class="k">Наша прибыль со штуки</div><div class="v" id="mProfit">—</div><div class="s" id="mMargin"></div></div>
        <div class="metric"><div class="k">Сумма заказа</div><div class="v" id="mOrder">—</div><div class="s" id="mOrderSub"></div></div>
        <div class="metric"><div class="k">Наша прибыль с заказа</div><div class="v" id="mOrderProfit">—</div><div class="s" id="mOrderProfitSub"></div></div>
        <div class="metric big"><div class="k">Наших денег до отгрузки</div><div class="v" id="mCash">—</div><div class="s" id="mCashSub"></div></div>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>Как меняется с количеством</h2>
    <svg id="chart" viewBox="0 0 900 300" preserveAspectRatio="none" role="img" aria-label="График цены и прибыли по количеству"></svg>
    <div class="legend">
      <span><i class="dot" style="background:#1e1b18"></i>цена за штуку</span>
      <span><i class="dot" style="background:#a8622a"></i>наша прибыль со штуки</span>
      <span><i class="dot" style="background:#2f6b4f"></i>прибыль с заказа</span>
    </div>
    <p class="note">До 250 штук цена почти вся уходит в фикс партии: 800 € делятся на количество. Поэтому мелкий заказ
    либо дорогой, либо мы отдаём доставку отдельной строкой.</p>
  </div>

  <div class="card">
    <h2>Все позиции при текущей политике</h2>
    <div class="scroll"><table id="tbl"><thead></thead><tbody></tbody></table></div>
    <p class="note" style="margin-top:12px">
      <span class="badge b-ok">подтверждено</span> цена мастерской есть в письме ·
      <span class="badge b-warn">не подтверждено</span> считаем по коридору 45–60 %, клиенту не фиксируем.
    </p>
  </div>

  <div class="card">
    <h2>Допущения</h2>
    <p class="note" id="assumptions"></p>
  </div>
</div>
<script>
const D = __DATA__;
const $ = id => document.getElementById(id);
const fmt = v => v==null ? "—" : "€" + v.toLocaleString("ru-RU",{minimumFractionDigits:2,maximumFractionDigits:2});
const TIERS = D.tiers;

const S = {policy:"P1", fx:D.fx, freight:D.logistics.freight,
           fixed:D.logistics.origin+D.logistics.dest, pack:D.logistics.packaging,
           brk:D.logistics.breakage*100, fin:D.logistics.finance*100, mult:1.6,
           maker:null, item:null, qty:250};

function exwOf(it){
  if(it.exw==null) return null;
  if(it.basis.startsWith("EXW")) return it.exw;              // прайс уже в €
  if(it.basis.includes("без налога")){
    const share = it.basis.includes("70")?0.70:0.52;
    return it.retailJpy/1.1*share/S.fx;
  }
  const m = it.basis.match(/(\\d+)\\s*%/);
  const share = m ? (+m[1])/100 : 0.52;
  return it.retailJpy*share/S.fx;
}
function landed(it,q,ship=true){
  const e = exwOf(it); if(e==null) return null;
  let v = e;
  if(ship) v += it.vol*S.freight + S.fixed/q + S.pack;
  return v*(1+S.brk/100)*(1+S.fin/100);
}
function price(L){ return L*S.mult; }

function makerList(){ return [...new Set(D.items.map(i=>i.maker))]; }
function itemsOf(m){ return D.items.filter(i=>i.maker===m); }

function fillMakers(){
  $("maker").innerHTML = makerList().map(m=>`<option>${m}</option>`).join("");
  S.maker = makerList()[0]; fillItems();
}
function fillItems(){
  $("item").innerHTML = itemsOf(S.maker).map(i=>`<option value="${i.slug}">${i.name}</option>`).join("");
  S.item = itemsOf(S.maker)[0].slug; render();
}
function cur(){ return D.items.find(i=>i.slug===S.item); }

function renderPolicies(){
  $("policies").innerHTML = D.policies.map(p=>
    `<button class="pill" data-p="${p.id}" aria-pressed="${p.id===S.policy}">${p.id} · ${p.name}</button>`).join("");
  [...document.querySelectorAll(".pill")].forEach(b=>b.onclick=()=>{
    S.policy=b.dataset.p;
    const p=D.policies.find(x=>x.id===S.policy);
    S.mult = p.multiplier || 1.6;
    $("mult").value = S.mult;
    renderPolicies(); render();
  });
}

function render(){
  const it = cur(); if(!it) return;
  const L = landed(it,S.qty);
  $("basis").innerHTML = `<b>База себестоимости:</b> ${it.basis}. Объём ${it.vol} м³/шт (${it.volWhy}).`+
    (it.confirmed? "" : " <b>Цена мастерской не подтверждена — это ориентир.</b>");
  if(L==null){
    ["mPrice","mProfit","mOrder","mOrderProfit","mCash"].forEach(i=>$(i).textContent="—");
    $("mPriceSub").textContent="мастерская не назвала цену";
    return;
  }
  const P = price(L), prof = P-L, order = P*S.qty, orderProf = prof*S.qty;
  const p = D.policies.find(x=>x.id===S.policy);
  $("mPrice").textContent = fmt(P);
  $("mPriceSub").textContent = `landed ${fmt(L)} · политика ${p.id}`;
  $("mProfit").textContent = fmt(prof);
  $("mMargin").textContent = `маржа ${(prof/P*100).toFixed(1)} %`;
  $("mOrder").textContent = fmt(order);
  $("mOrderSub").textContent = `${S.qty} шт × ${fmt(P)}`;
  $("mOrderProfit").textContent = fmt(orderProf);
  $("mOrderProfitSub").textContent = p.id==="P3" ? `комиссия ${(D.policies[2].commission*100).toFixed(0)} % от заказа` : "после себестоимости";
  const cash = p.id==="P1" ? 0 : orderProf*0 + (L*S.qty);
  $("mCash").textContent = fmt(cash);
  $("mCashSub").textContent = p.id==="P1"
    ? "клиент платит вперёд — своих денег не нужно"
    : "мы покупаем товар сами: это и есть нужный оборотный капитал";
  chart(it); table();
}

function chart(it){
  const W=900,H=300,pad={l:52,r:16,t:14,b:28};
  const pts=[]; for(let i=0;i<=44;i++){ const q=Math.round(Math.exp(Math.log(30)+ (Math.log(1900)-Math.log(30))*i/44)); pts.push(q); }
  const rows = pts.map(q=>{ const L=landed(it,q); return {q,L,P:L==null?null:price(L),prof:L==null?null:(price(L)-L),op:L==null?null:(price(L)-L)*q}; });
  const maxP = Math.max(...rows.map(r=>r.P||0))*1.05;
  const maxOP = Math.max(...rows.map(r=>r.op||0))*1.05;
  const x = q => pad.l + (Math.log(q)-Math.log(30))/(Math.log(1900)-Math.log(30))*(W-pad.l-pad.r);
  const yP = v => H-pad.b - v/maxP*(H-pad.t-pad.b);
  const yO = v => H-pad.b - v/maxOP*(H-pad.t-pad.b);
  const line = (f,yf,c) => `<polyline fill="none" stroke="${c}" stroke-width="2" points="${rows.map(r=>x(r.q)+","+yf(f(r))).join(" ")}"/>`;
  const ticks=[30,100,250,500,1000,1900];
  let g="";
  ticks.forEach(t=>{ g+=`<line x1="${x(t)}" y1="${pad.t}" x2="${x(t)}" y2="${H-pad.b}" stroke="#eee7dc"/>`+
    `<text x="${x(t)}" y="${H-9}" font-size="11" fill="#7d7469" text-anchor="middle">${t}</text>`; });
  for(let i=0;i<=4;i++){ const v=maxP*i/4; g+=`<line x1="${pad.l}" y1="${yP(v)}" x2="${W-pad.r}" y2="${yP(v)}" stroke="#eee7dc"/>`+
    `<text x="${pad.l-8}" y="${yP(v)+4}" font-size="11" fill="#7d7469" text-anchor="end">€${v.toFixed(0)}</text>`; }
  $("chart").innerHTML = g + line(r=>r.P,yP,"#1e1b18") + line(r=>r.prof,yP,"#a8622a") + line(r=>r.op,yO,"#2f6b4f")
    + `<text x="${pad.l}" y="${pad.t+2}" font-size="11" fill="#7d7469">зелёная линия — прибыль с заказа (своя шкала)</text>`;
}

function table(){
  const th = ["Мастерская","Позиция","Розница ¥","EXW €",...TIERS.map(t=>"Цена "+t+" шт"),...TIERS.map(t=>"Наш € "+t)];
  document.querySelector("#tbl thead").innerHTML = "<tr>"+th.map(h=>`<th>${h}</th>`).join("")+"</tr>";
  const rows = D.items.filter(i=>i.exw!=null).map(it=>{
    const cells = TIERS.map(q=>{ const L=landed(it,q); const P=L==null?null:price(L); return P==null?"—":fmt(P); });
    const profs = TIERS.map(q=>{ const L=landed(it,q); return L==null?"—":fmt(price(L)-L); });
    const badge = it.confirmed ? '<span class="badge b-ok">подтв.</span>' : '<span class="badge b-warn">коридор</span>';
    return `<tr><td>${it.maker}</td><td>${it.name}${badge}</td><td>${it.retailJpy??"—"}</td><td>${fmt(exwOf(it))}</td>`+
           cells.map(c=>`<td>${c}</td>`).join("") + profs.map(c=>`<td>${c}</td>`).join("") + `</tr>`;
  });
  document.querySelector("#tbl tbody").innerHTML = rows.join("");
}

// события
$("maker").onchange = e => { S.maker=e.target.value; fillItems(); };
$("item").onchange = e => { S.item=e.target.value; render(); };
$("qty").oninput = e => { S.qty=Math.max(1,+e.target.value||1); render(); };
$("qrange").oninput = e => { const q=Math.round(Math.exp(Math.log(30)+(Math.log(1900)-Math.log(30))*e.target.value/100));
  S.qty=q; $("qty").value=q; render(); };
["fx","freight","fixed","pack","brk","fin","mult"].forEach(id=>{
  const map={fx:"fx",freight:"freight",fixed:"fixed",pack:"pack",brk:"brk",fin:"fin",mult:"mult"};
  $(id).oninput = e => { S[map[id]] = +e.target.value; render(); };
});

$("fx").value=S.fx; $("freight").value=S.freight; $("fixed").value=S.fixed;
$("pack").value=S.pack; $("brk").value=S.brk; $("fin").value=S.fin; $("mult").value=S.mult;
$("assumptions").innerHTML = `Курс <b>${D.fx} ¥/€</b> (ЕЦБ). Фрахт <b>${D.logistics.freight} €/м³</b>,
  фикс партии <b>${D.logistics.origin+D.logistics.dest} €</b>, упаковка <b>${D.logistics.packaging} €</b>,
  бой <b>${(D.logistics.breakage*100).toFixed(0)} %</b>, финансы <b>${(D.logistics.finance*100).toFixed(1)} %</b>,
  пошлина <b>0 %</b> по EPA ЕС—Япония с заявлением о происхождении (без него 5–12 % на керамику).
  Объём в м³ на штуку — правило по типу позиции, при реальных габаритах коробки уточняется.`;
fillMakers(); renderPolicies(); render();
</script>
</body>
</html>
"""


def main():
    data = json.loads((HERE / "pricing.json").read_text(encoding="utf-8"))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(HTML.replace("__DATA__", json.dumps(data, ensure_ascii=False)), encoding="utf-8")
    print("dashboard:", OUT, OUT.stat().st_size, "байт")


if __name__ == "__main__":
    main()
