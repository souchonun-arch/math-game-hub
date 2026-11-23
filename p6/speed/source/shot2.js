/* 相遇時刻關鍵畫面 */
const puppeteer=require("puppeteer"); const path=require("path");
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const DIR="/Users/chonunsou/WorkBuddy/互動教材開發/速率單元-像素風";
(async()=>{
const b=await puppeteer.launch({executablePath:"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless:true,args:["--no-sandbox","--allow-file-access-from-files"]});
const p=await b.newPage(); await p.setViewport({width:1280,height:900});
await p.goto("file://"+path.join(DIR,"相遇問題（速率和）.html"),{waitUntil:"load"});
await wait(800);
// 完成診斷
await p.evaluate(()=>{ BZ.UI.open("diag");
  const a=BZ.DIAG.map(q=>q.a[0]);
  document.querySelectorAll(".sc-in").forEach((inp,i)=>{inp.value=a[i];});
  document.querySelectorAll('[data-a="ck"]').forEach(x=>x.click()); });
await wait(300);
await p.evaluate(()=>{document.querySelector('[data-a="fin"]').click();});
await wait(1500);
await p.evaluate(()=>{ BZ.go("explore"); }); await wait(600);
// 一鍵跳到相遇時刻
await p.evaluate(()=>{ LAB.gotoMeet(); }); await wait(400);
await p.screenshot({path:"/tmp/speed-A-meetmoment.png"});
// 追及模式
await p.evaluate(()=>{ document.querySelector('[data-mode="chase"]').click(); }); await wait(400);
await p.evaluate(()=>{ LAB.gotoMeet(); }); await wait(400);
await p.screenshot({path:"/tmp/speed-B-chasemoment.png"});
console.log("chase meet time:", await p.evaluate(()=>LAB.meetTime()));
await b.close();
})();
