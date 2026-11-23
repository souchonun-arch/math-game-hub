/* 課後功課 + 錯題重練 + 總結卡 */
const puppeteer=require("puppeteer"); const path=require("path");
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const DIR="/Users/chonunsou/WorkBuddy/互動教材開發/速率單元-像素風";
(async()=>{
const b=await puppeteer.launch({executablePath:"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless:true,args:["--no-sandbox","--allow-file-access-from-files"]});
const p=await b.newPage(); await p.setViewport({width:1280,height:900});
const errs=[]; p.on("pageerror",e=>errs.push(e.message));
p.on("console",m=>{if(m.type()==="error")errs.push(m.text());});
await p.goto("file://"+path.join(DIR,"相遇問題（速率和）.html"),{waitUntil:"load"});
await wait(800);
// 診斷：故意答錯兩題 → ★ 層
await p.evaluate(()=>{ BZ.UI.open("diag");
  const a=BZ.DIAG.map(q=>q.a[0]);
  document.querySelectorAll(".sc-in").forEach((inp,i)=>{inp.value = i<2 ? "999" : a[i];});
  document.querySelectorAll('[data-a="ck"]').forEach(x=>x.click()); });
await wait(400);
await p.evaluate(()=>{document.querySelector('[data-a="fin"]').click();});
await wait(1500);
// 出門票：故意答錯 → 進入錯題本
const wrongRes = await p.evaluate(()=>{
  BZ.UI.open("exit");
  const ids=BZ.activeIds("exit");
  const it=BZ.DATA.exit[ids[0]];
  document.querySelectorAll(".sc-in").forEach((inp,i)=>{inp.value="999";});
  document.querySelectorAll('[data-act="check"]')[0].click();
  return { level:BZ.level, wrongBook:BZ.ST.wrongBook.length, ids };
});
console.log("答錯後：", JSON.stringify(wrongRes));
await wait(400);
await p.screenshot({path:"/tmp/speed-C-wrong.png"});
// 錯題重練
const redoRes = await p.evaluate(()=>{
  BZ.UI.open("redo");
  const n=document.querySelectorAll("#mBody .sc-item").length;
  return { redoItems:n, pending:BZ.ST.wrongBook.filter(w=>!w.fixed).length };
});
console.log("錯題重練：", JSON.stringify(redoRes));
await wait(300);
await p.screenshot({path:"/tmp/speed-D-redo.png"});
// 課後功課
await p.evaluate(()=>{ BZ.UI.open("homework"); }); await wait(400);
await p.screenshot({path:"/tmp/speed-E-homework.png"});
// 總結卡
await p.evaluate(()=>{ BZ.UI.open("summary"); }); await wait(400);
await p.screenshot({path:"/tmp/speed-F-summary.png"});
console.log("errors:", errs.length?errs.join(" | "):"（無）");
await b.close();
})();
