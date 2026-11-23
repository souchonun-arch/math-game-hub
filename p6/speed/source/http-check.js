/* HTTP 交付前檢查：三課經本機伺服器載入，驗零 console error + 資源 200 */
const puppeteer=require("puppeteer");
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const BASE="http://127.0.0.1:8765/";
const FILES=["速率基本關係.html","追及問題（速率差）.html","相遇問題（速率和）.html"];
(async()=>{
let bad=0;
for(const f of FILES){
  const b=await puppeteer.launch({executablePath:"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless:true,args:["--no-sandbox"]});
  const p=await b.newPage(); await p.setViewport({width:1280,height:900});
  const errs=[],failed=[];
  p.on("pageerror",e=>errs.push("pageerror: "+e.message));
  p.on("console",m=>{if(m.type()==="error")errs.push("console: "+m.text());});
  p.on("requestfailed",r=>failed.push(r.url()));
  p.on("response",r=>{if(r.status()>=400)failed.push(r.status()+" "+r.url());});
  await p.goto(BASE+encodeURIComponent(f),{waitUntil:"networkidle2"});
  await wait(900);
  const st=await p.evaluate(()=>({
    bz:!!window.BZ, lesson:(window.BZ&&BZ.CFG.lesson)||"",
    art:document.querySelectorAll(".art-scene .art-p").length,
    lab:!!(window.BZ&&BZ.LAB), fig:!!(window.BZ&&BZ.FIG),
    diag:(window.BZ&&BZ.DIAG.length)||0, exit:(window.BZ&&BZ.DATA.exit.length)||0,
    title:document.title
  }));
  const okAll=st.bz&&st.art===2&&st.lab&&st.fig&&st.diag===5&&st.exit===12&&errs.length===0&&failed.length===0;
  console.log((okAll?"✅":"❌")+" "+f);
  console.log("   課題: "+st.lesson+"　角色圖: "+st.art+"　診斷: "+st.diag+"題　出門票: "+st.exit+"題");
  console.log("   console errors: "+(errs.length?errs.join(" | "):"（無）"));
  console.log("   失敗請求: "+(failed.length?failed.join(" | "):"（無）"));
  if(!okAll) bad++;
  await b.close();
}
console.log(bad?("\n❌ "+bad+" 課有問題"):"\n✅ 三課全部通過 HTTP 交付前檢查");
process.exit(bad?1:0);
})();
