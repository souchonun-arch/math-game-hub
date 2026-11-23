/* 《速率單元｜像素風》實機視覺驗證：
   本機 Chrome 截關鍵畫面＋真正產生 PNG 報告卡＋六種像素圖解巡檢＋LAB 滑塊互動 */
const puppeteer = require("puppeteer");
const fs = require("fs");
const path = require("path");

const DIR = "/Users/chonunsou/WorkBuddy/互動教材開發/速率單元-像素風";
const OUT = "/tmp";
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const browser = await puppeteer.launch({
    executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    headless: true,
    args: ["--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--font-render-hinting=none"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 900, deviceScaleFactor: 1 });
  const errs = [];
  page.on("pageerror", e => errs.push("pageerror: " + e.message));
  page.on("console", m => { if (m.type() === "error") errs.push("console: " + m.text()); });

  const FILE = "file://" + path.join(DIR, "相遇問題（速率和）.html");
  await page.goto(FILE, { waitUntil: "load" });
  await wait(900);
  await page.screenshot({ path: OUT + "/speed-1-intro.png", fullPage: true });

  /* 六種像素圖解巡檢 */
  const figs = await page.evaluate(() => {
    const types = ["base", "unit", "triple", "meet", "chase", "line"];
    const out = {}; let gallery = '<div style="font:bold 20px sans-serif;padding:8px">速率單元 六種像素圖解</div>';
    types.forEach(function (t) {
      const f = t === "meet" ? { t: t, v1: 85, v2: 95, t: 10 }
        : t === "chase" ? { t: t, v1: 70, v2: 55, d: 300 }
          : t === "line" ? { t: t, L: 1800 }
            : { t: t };
      const svg = BZ.FIG.draw(f, { stage: 0 });
      out[t] = { shapes: (svg.match(/<(rect|text|path)/g) || []).length, bad: /undefined|NaN/.test(svg), len: svg.length };
      gallery += '<div style="display:inline-block;width:47%;margin:8px;border:3px solid #25243A;background:#FFFDF6;vertical-align:top">' +
        '<div style="font:bold 15px sans-serif;padding:6px;background:#2E5CA8;color:#fff">' + t + '　' + out[t].shapes + ' 個元件</div>' + svg + '</div>';
    });
    const d = document.createElement("div");
    d.id = "figGallery";
    d.style.cssText = "position:fixed;inset:0;z-index:9999;background:#F3EFE1;overflow:auto;padding:12px";
    d.innerHTML = gallery; document.body.appendChild(d);
    return out;
  });
  console.log("六種像素圖解：", JSON.stringify(figs, null, 0));
  await wait(300);
  await page.screenshot({ path: OUT + "/speed-2-figures.png", fullPage: true });
  await page.evaluate(() => { const d = document.getElementById("figGallery"); if (d) d.remove(); });

  /* 先完成診斷（未診斷時 go() 會攔截並導向診斷窗——這是正確的教學設計） */
  await page.evaluate(() => {
    BZ.UI.open("diag");
    const ans = BZ.DIAG.map(q => q.a[0]);
    document.querySelectorAll(".sc-in").forEach((inp, i) => { inp.value = ans[i]; });
    document.querySelectorAll('[data-a="ck"]').forEach(b => b.click());
  });
  await wait(300);
  await page.evaluate(() => { document.querySelector('[data-a="fin"]').click(); });
  await wait(1600);
  await page.screenshot({ path: OUT + "/speed-6-practice.png", fullPage: true });

  /* 探究頁：LAB 滑塊 */
  await page.evaluate(() => { BZ.go("explore"); });
  await wait(700);
  await page.screenshot({ path: OUT + "/speed-3-lab.png", fullPage: true });

  /* 拖動滑塊 → 相遇 */
  const labState = await page.evaluate(() => {
    const r = document.getElementById("labT");
    r.value = 10; r.dispatchEvent(new Event("input"));
    return { t: BZ.LAB.t, meet: BZ.LAB.meetTime(), readout: document.getElementById("labReadout").innerText };
  });
  console.log("LAB 相遇狀態：", JSON.stringify(labState));
  await wait(300);
  await page.screenshot({ path: OUT + "/speed-4-lab-meet.png" });

  /* 切到追及模式 */
  await page.evaluate(() => {
    document.querySelector('[data-mode="chase"]').click();
    const r = document.getElementById("labT");
    r.value = 20; r.dispatchEvent(new Event("input"));
  });
  await wait(300);
  await page.screenshot({ path: OUT + "/speed-5-lab-chase.png" });

  /* 出門票：答對一題 */
  const exitState = await page.evaluate(() => {
    BZ.UI.open("exit");
    const ids = BZ.activeIds("exit");
    const it = BZ.DATA.exit[ids[0]];
    const inputs = document.querySelectorAll(".sc-in");
    inputs.forEach((inp, i) => { inp.value = it.a[i]; });
    const btns = document.querySelectorAll('[data-act="check"]');
    if (btns[0]) btns[0].click();
    const fb = document.querySelector("#fbexit" + ids[0]);
    return { ids: ids, done: BZ.ST.exit[ids[0]].done, fb: fb ? fb.innerText.slice(0, 140) : "（無回饋）" };
  });
  console.log("出門票作答：", JSON.stringify(exitState));
  await wait(400);
  await page.screenshot({ path: OUT + "/speed-7-exit.png" });

  /* 報告卡 PNG */
  const card = await page.evaluate(() => {
    BZ.UI.open("report");
    const url = BZ.drawCard();
    return url ? url.length : 0;
  });
  console.log("PNG 報告卡 dataURL 長度：", card);
  if (card) {
    const dataUrl = await page.evaluate(() => BZ.drawCard());
    fs.writeFileSync(OUT + "/speed-8-card.png", Buffer.from(dataUrl.split(",")[1], "base64"));
  }

  /* 捲動後截圖（檢查快捷列唔遮內容） */
  await page.evaluate(() => { BZ.UI.close(); BZ.go("intro"); window.scrollTo(0, 0); });
  await wait(400);
  await page.screenshot({ path: OUT + "/speed-9-viewport.png" });

  console.log("\nconsole/page errors：", errs.length ? errs.join("\n") : "（無）");
  await browser.close();
})();
