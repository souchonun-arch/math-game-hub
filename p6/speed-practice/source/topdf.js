/* 列印 PDF + 截圖目測 */
const puppeteer=require("puppeteer");
const path=require("path");
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const DIR="/Users/chonunsou/WorkBuddy/互動教材開發/速率拓展練習";
(async()=>{
const b=await puppeteer.launch({executablePath:"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless:true,args:["--no-sandbox"]});
for(const [src,out] of [["練習紙.html","練習紙.pdf"],["答案小冊子.html","答案小冊子.pdf"]]){
  const p=await b.newPage();
  await p.goto("file://"+path.join(DIR,src),{waitUntil:"networkidle2"});
  await wait(600);
  // margin 由 CSS @page 控制，唔好再喺 pdf() 傳，否則會疊加令每頁溢出
  await p.pdf({path:path.join(DIR,out),format:"A4",printBackground:true,
    preferCSSPageSize:true});
  console.log("✅ "+out);
  await p.close();
}
// 截圖目測：練習紙第 1 頁、第 15 頁；答案第 1 頁
const p=await b.newPage();
await p.setViewport({width:850,height:1200,deviceScaleFactor:2});
await p.goto("file://"+path.join(DIR,"練習紙.html"),{waitUntil:"networkidle2"});
await wait(600);
await p.screenshot({path:"/tmp/prac-1.png"});
await p.evaluate(()=>{ window.scrollTo(0, 1123*14); });  // 第 15 頁
await wait(400);
await p.screenshot({path:"/tmp/prac-15.png"});
const p2=await b.newPage();
await p2.setViewport({width:850,height:1200,deviceScaleFactor:2});
await p2.goto("file://"+path.join(DIR,"答案小冊子.html"),{waitUntil:"networkidle2"});
await wait(600);
await p2.screenshot({path:"/tmp/ans-1.png"});
await b.close();
console.log("✅ 截圖完成");
})();
