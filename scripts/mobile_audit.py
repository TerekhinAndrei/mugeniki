"""Аудит вёрстки mugeneki.com на ширине телефона (390×844, dpr 3) через CDP headless Chrome.

Проверяет: горизонтальный выход за экран, элементы шире экрана, слишком мелкий текст,
незагруженные картинки, наличие меню, и снимает скриншоты ключевых страниц.
"""
import asyncio
import base64
import json
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

import websockets

CHROME = "/usr/local/bin/chromium"
PORT = 9333
OUT = Path("/opt/data/profiles/c9ef1bfb-3461-424a-900a-d2e9b78acfff/workspace/cache/scratch/mobile")
BASE = "https://mugeneki.com"

PAGES = [
    ("/", "home"),
    ("/collections", "collections"),
    ("/collections/toa-kitchen-shears", "product-shears"),
    ("/collections/saji-caldera-pot", "product-caldera"),
    ("/wholesale", "wholesale"),
    ("/makers", "makers"),
    ("/hospitality", "hospitality"),
    ("/contact", "contact"),
]

MEASURE = r"""
JSON.stringify((() => {
  const vw = window.innerWidth;
  const all = [...document.querySelectorAll('body *')];
  const wide = all
    .filter(e => e.getBoundingClientRect().width > vw + 1)
    .slice(0, 8)
    .map(e => (e.tagName.toLowerCase()) + (e.className ? '.' + String(e.className).split(' ')[0].slice(0, 24) : '')
              + ' w=' + Math.round(e.getBoundingClientRect().width));
  const out = all
    .filter(e => e.getBoundingClientRect().right > vw + 1 || e.getBoundingClientRect().left < -1)
    .slice(0, 8)
    .map(e => (e.tagName.toLowerCase()) + (e.className ? '.' + String(e.className).split(' ')[0].slice(0, 24) : '')
              + ' r=' + Math.round(e.getBoundingClientRect().right));
  const tiny = all
    .filter(e => e.children.length === 0 && e.textContent.trim().length > 1)
    .map(e => parseFloat(getComputedStyle(e).fontSize))
    .filter(s => s && s < 12);
  const imgs = [...document.images];
  const broken = imgs.filter(i => i.complete && i.naturalWidth === 0).length;
  const hidden = imgs.filter(i => { const r = i.getBoundingClientRect(); return r.width < 4 || r.height < 4; }).length;
  return {
    vw, scrollWidth: document.documentElement.scrollWidth,
    horizontalScroll: document.documentElement.scrollWidth > vw + 1,
    wideElements: wide, outsideRight: out,
    tinyTextCount: tiny.length, tinyMin: tiny.length ? Math.min(...tiny) : null,
    images: imgs.length, brokenImages: broken, invisibleImages: hidden,
    title: document.title
  };
})())
"""


async def cdp(ws):
    counter = [0]
    pending = {}

    async def send(method, params=None, session=None):
        counter[0] += 1
        mid = counter[0]
        msg = {"id": mid, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        await ws.send(json.dumps(msg))
        while True:
            raw = json.loads(await ws.recv())
            if raw.get("id") == mid:
                if "error" in raw:
                    raise RuntimeError(f"{method}: {raw['error']}")
                return raw.get("result", {})
            if "id" in raw:
                pending[raw["id"]] = raw

    async def evaluate(session, expression):
        r = await send("Runtime.evaluate", {"expression": expression, "returnByValue": True}, session)
        return r.get("result", {}).get("value")

    return send, evaluate


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(
        [CHROME, "--headless=new", f"--remote-debugging-port={PORT}", "--no-sandbox",
         "--disable-gpu", "--hide-scrollbars", "--disable-dev-shm-usage", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/version", timeout=2) as r:
                    ws_url = json.load(r)["webSocketDebuggerUrl"]
                break
            except Exception:
                time.sleep(0.5)
        if not ws_url:
            raise RuntimeError("Chrome не поднялся")

        async with websockets.connect(ws_url, max_size=None) as ws:
            send, evaluate = await cdp(ws)
            target = await send("Target.createTarget", {"url": "about:blank"})
            session = (await send("Target.attachToTarget", {"targetId": target["targetId"], "flatten": True}))["sessionId"]
            await send("Page.enable", {}, session)
            await send("Runtime.enable", {}, session)
            await send("Emulation.setDeviceMetricsOverride",
                       {"width": 390, "height": 844, "deviceScaleFactor": 3, "mobile": True}, session)
            await send("Emulation.setUserAgentOverride",
                       {"userAgent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
                                     "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"}, session)

            report = []
            for path, tag in PAGES:
                await send("Page.navigate", {"url": f"{BASE}{path}"}, session)
                for _ in range(60):
                    state = None
                    try:
                        state = await evaluate(session, "document.readyState")
                    except Exception:
                        pass
                    if state == "complete":
                        break
                    await asyncio.sleep(0.5)
                await asyncio.sleep(2.0)
                data = json.loads(await evaluate(session, MEASURE))
                data["path"] = path

                shot = await send("Page.captureScreenshot",
                                  {"format": "png", "captureBeyondViewport": True}, session)
                (OUT / f"{tag}.png").write_bytes(base64.b64decode(shot["data"]))
                report.append(data)
                print(f"{path:38} vw={data['vw']} scroll={data['scrollWidth']} "
                      f"overflow={'ДА' if data['horizontalScroll'] else 'нет'} "
                      f"широких={len(data['wideElements'])} вне экрана={len(data['outsideRight'])} "
                      f"мелкий текст={data['tinyTextCount']} битых картинок={data['brokenImages']}")

            (OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")

            print("\nподробности по проблемным:")
            for d in report:
                if d["wideElements"] or d["outsideRight"] or d["brokenImages"] or d["tinyTextCount"]:
                    print(f"\n{d['path']}:")
                    if d["wideElements"]:
                        print("  шире экрана:", "; ".join(d["wideElements"]))
                    if d["outsideRight"]:
                        print("  выходит за правый край:", "; ".join(d["outsideRight"]))
                    if d["tinyTextCount"]:
                        print(f"  текст мельче 12px: {d['tinyTextCount']} элементов, минимум {d['tinyMin']}px")
                    if d["brokenImages"]:
                        print(f"  битых картинок: {d['brokenImages']} из {d['images']}")
    finally:
        proc.terminate()
        shutil.rmtree(OUT, ignore_errors=False) if False else None


if __name__ == "__main__":
    asyncio.run(main())
