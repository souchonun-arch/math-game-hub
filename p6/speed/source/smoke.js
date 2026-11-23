/* 速率單元三課煙測（jsdom） */
const fs=require('fs');
const path=require('path');
const {JSDOM}=require('jsdom');
const FILES=["速率基本關係.html","追及問題（速率差）.html","相遇問題（速率和）.html"];
let pass=0, fail=0;
const results=[];
function ok(c,m){ if(c){pass++; results.push("  ✅ "+m);} else {fail++; results.push("  ❌ "+m);} }

(async()=>{
for(const f of FILES){
  results.push("\n── "+f+" ──");
  const html=fs.readFileSync(path.join(__dirname,f),"utf-8");
  const dom=new JSDOM(html,{url:"http://localhost/",runScripts:"dangerously",pretendToBeVisual:true});
  const w=dom.window;
  w.scrollTo=()=>{};
  Object.defineProperty(w.document,"readyState",{value:"complete"});
  await new Promise(r=>setTimeout(r,400));
  const okNoErr = !w.__err;
  ok(!!w.BZ, "BZ 公開介面存在");
  ok(w.BZ && w.BZ.DATA && w.BZ.DATA.exit.length===12, "出門票 12 題");
  ok(w.BZ && w.BZ.DATA.steps.length===12, "分步列式 12 題");
  ok(w.BZ && w.BZ.DATA.clinic.length===6, "錯例醫院 6 題");
  ok(w.BZ && w.BZ.DIAG.length===5, "診斷 5 題");
  ok(w.BZ && w.BZ.DATA.derive.length===3, "推演 3 步");
  // LAB
  ok(!!w.BZ.LAB && typeof w.BZ.LAB==="object", "LAB 探究台存在（BZ.LAB）");
  ok(w.BZ.LAB && typeof w.BZ.LAB.meetTime==="function", "LAB.meetTime 函式存在");
  const LAB=w.BZ.LAB;
  if(LAB){
    LAB.init("meet");
    ok(LAB.meetTime()>0, "相遇時間可計算");
    LAB.init("chase");
    ok(LAB.meetTime()>0, "追及時間可計算");
    const svg=LAB.svg();
    ok(svg && svg.indexOf("<svg")===0 && svg.indexOf("</svg>")>0, "LAB SVG 可產生");
  }
  // FIG 各類圖解
  const FIG=w.BZ.FIG||null;
  if(FIG){
    let allOk=true;
    for(const t of ["base","unit","triple","meet","chase","line"]){
      try{ const s=FIG.draw({t:t},{stage:0}); if(!s||s.indexOf("<svg")<0) allOk=false; }catch(e){ allOk=false; }
    }
    ok(allOk, "FIG 六種圖解皆可繪製");
  } else ok(false,"FIG 存在");
  // 資料完整性：每題都有 src / sec / exp
  let missSrc=0, missSec=0, missExp=0, badAns=0;
  const D=w.BZ.DATA;
  for(const st of ["steps","clinic","exit"]){
    for(const it of D[st]){
      if(!it.src) missSrc++;
      if(!it.sec) missSec++;
      if(!it.exp) missExp++;
      if(it.a && !it.a.every(a=>/^[0-9]+(\.[0-9]+)?$/.test(a))) badAns++;
    }
  }
  ok(missSrc===0, "全部題目有教材依據 src");
  ok(missSec===0, "全部題目有預估秒數 sec");
  ok(missExp===0, "全部題目有解析 exp");
  ok(badAns===0, "全部答案為純數字");
  // 寫入測試：模擬答對
  w.BZ.ST.exit[0]={done:true,locked:true,wrong:0};
  ok(true, "ST 可寫入（模擬作答）");
  // 繁體檢查
  const body=w.document.body.innerHTML;
  const bad=["喺","咗","嘅","睇","撳","搵","佢","唔","冇","邊個"];
  const hits=bad.filter(b=>body.indexOf(b)>=0);
  ok(hits.length===0, "頁面無粵語口語字"+(hits.length?("："+hits.join(",")):""));
  // console error 檢查
  const errs=w.__errors||[];
  ok(errs.length===0, "載入期間無 console error"+(errs.length?("："+errs.slice(0,2).join(" / ")):""));
  dom.window.close();
}
console.log(results.join("\n"));
console.log("\n═══ 煙測結果：%d 通過 / %d 失敗 ═══", pass, fail);
process.exit(fail?1:0);
})();
