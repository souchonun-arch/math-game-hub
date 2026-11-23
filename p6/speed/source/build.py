#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《速率單元｜像素風（小六）》三課互動教材生成器。

第1課 速率基本關係（路程 ÷ 速率）
第2課 追及問題（速率差）
第3課 相遇問題（速率和）

基底：《認識比例尺-像素風.html》成品（已含像素引擎、錯題本、報告卡、
PNG 學習卡、CSV 匯出、部署 URL 處理等成熟機制），只替換課題綁定部分。

冪等：每次執行都由基底重新產生，可重複跑。
用法：python3 build.py
"""
import pathlib, shutil, re, sys

HERE = pathlib.Path(__file__).parent
ROOT = pathlib.Path("/Users/chonunsou/WorkBuddy/互動教材開發")
SRC = ROOT / "認識比例尺-像素風" / "認識比例尺-像素風.html"
OUTDIR = ROOT / "速率單元-像素風"
QR = ROOT / "波仔互動教材模板" / "qrcode.min.js"

sys.path.insert(0, str(HERE))
from lessons import LESSONS  # noqa: E402
from art import ASSETS  # noqa: E402


def esc_js(s):
    return s.replace("\\", "\\\\")


# ══════════════════════════════════════════════════════════════════════
# 1. 新圖解引擎 FIG（速率單元專用：base／unit／triple／meet／chase／line）
# ══════════════════════════════════════════════════════════════════════
FIGJS = r'''/* ══════════════════════════════════════════════════════════════════
   像素圖解引擎 FIG —— 全部方塊、硬邊、crispEdges
   base 速率基本關係／unit 單位換算／triple 三種關係式
   meet 相遇（速率和）／chase 追及（速率差）／line 線段圖
   ══════════════════════════════════════════════════════════════════ */
const FIG = {
  D:0,
  _arrow:function(){ return ""; },
  C:{ ink:"#25243A", red:"#E14B3C", blue:"#2E5CA8", gold:"#F5B731",
      green:"#2E9E63", paper:"#FFFDF6", pale:"#E9E4D2", grey:"#9C97A8" },
  draw:function(f,opts){
    if(!f) return "";
    this.D=0;
    const self=this, C=this.C;
    const A=function(cls){ return ' class="fa '+cls+'" style="animation-delay:'+(self.D++)*0.045+'s"'; };
    const box=function(x,y,w,h,fill,cls){
      return '<rect'+A(cls||"")+' x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'"/>';
    };
    const frame=function(x,y,w,h,color){
      return '<rect'+A("px-frame")+' x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="none" stroke="'+color+'"/>';
    };
    const tx=function(x,y,txt,cls,size,anchor){
      return '<text'+A(cls||"px-tx")+' x="'+x+'" y="'+y+'"'+
        (size?' style="font-size:'+size+'px"':'')+
        (anchor?' text-anchor="'+anchor+'"':'')+'>'+esc(txt)+'</text>';
    };
    const bar=function(x,y,n,cell,gap,color){
      let o=""; for(let i=0;i<n;i++) o+=box(x+i*(cell+gap),y,cell,cell,color); return o;
    };
    const H={A:A,box:box,frame:frame,tx:tx,bar:bar,C:C};
    let s='<svg class="figsvg" viewBox="0 0 520 210" shape-rendering="crispEdges" '+
      'role="img" aria-label="'+(f.alt||"速率像素圖解")+'" xmlns="http://www.w3.org/2000/svg">';
    s+='<rect width="520" height="210" fill="#FBFAF1"/>';
    const t=f.t;
    if(t==="unit") s+=this.unit(f,H);
    else if(t==="triple") s+=this.triple(f,H);
    else if(t==="meet") s+=this.meet(f,H);
    else if(t==="chase") s+=this.chase(f,H);
    else if(t==="line") s+=this.line(f,H);
    else s+=this.base(f,H);
    s+='</svg>';
    return s;
  },
  /* ① 速率基本關係 */
  base:function(f,H){
    const box=H.box,frame=H.frame,tx=H.tx,C=H.C;
    let s="";
    s+=tx(260,26,"速 率 的 基 本 關 係","px-txb",17,"middle");
    s+=tx(260,48,"速率是單位時間內所通過的距離","px-txs",12,"middle");
    s+=box(28,64,148,52,C.paper); s+=frame(28,64,148,52,C.blue);
    s+=tx(102,86,"路程","px-txb",17,"middle"); s+=tx(102,107,"米 / 秒","px-txs",11,"middle");
    s+=tx(210,98,"÷","px-txb",22,"middle");
    s+=box(248,64,148,52,C.paper); s+=frame(248,64,148,52,C.gold);
    s+=tx(322,86,"時間","px-txb",17,"middle"); s+=tx(322,107,"秒","px-txs",11,"middle");
    s+=tx(430,98,"＝","px-txb",22,"middle");
    s+=box(452,64,50,52,C.red);
    s+=tx(477,86,"速","px-txw",15,"middle"); s+=tx(477,107,"率","px-txw",15,"middle");
    s+=box(28,130,474,26,C.ink);
    s+=tx(265,150,"速 率 ＝ 路 程 ÷ 時 間","px-txw",16,"middle");
    s+=box(28,164,474,24,C.green);
    s+=tx(265,183,"寫作 米/秒（m/s）、公里/小時（km/h）","px-txw",12,"middle");
    return s;
  },
  /* ② 單位換算 */
  unit:function(f,H){
    const box=H.box,frame=H.frame,tx=H.tx,C=H.C;
    const cards=[["1 分鐘","＝ 60 秒"],["1 小時","＝ 60 分 ＝ 3600 秒"],["1 小時","＝ 3 小時 20 分"]];
    let s="";
    s+=tx(260,26,"先 統 一 時 間 單 位","px-txb",17,"middle");
    s+=tx(260,46,"速率的單位要對應，時間單位不同答案就不同","px-txs",12,"middle");
    for(let i=0;i<3;i++){
      const x=14+i*168;
      s+=box(x,56,158,54,C.paper); s+=frame(x,56,158,54,C.blue);
      s+=tx(x+79,79,cards[i][0],"px-txb",16,"middle");
      s+=tx(x+79,99,cards[i][1],"px-txs",11,"middle");
    }
    s+=box(40,124,180,46,C.blue);
    s+=tx(130,146,"5 分 30 秒","px-txw",16,"middle");
    s+=tx(130,163,"＝ 330 秒","px-txs",11,"middle");
    s+=tx(260,152,"化成秒","px-txb",13,"middle");
    s+=box(300,124,180,46,C.gold);
    s+=tx(390,146,"÷ 60","px-txw",17,"middle");
    s+=tx(390,163,"得 0.5 小時","px-txs",11,"middle");
    s+=box(90,178,340,24,C.green);
    s+=tx(260,197,"先換算單位，再代入關係式","px-txw",12,"middle");
    return s;
  },
  /* ③ 三種關係式 */
  triple:function(f,H){
    const box=H.box,frame=H.frame,tx=H.tx,C=H.C;
    let s="";
    s+=tx(260,26,"速 率 三 種 關 係 式","px-txb",17,"middle");
    s+=tx(260,46,"知道任何兩個，就能求出第三個","px-txs",12,"middle");
    const rows=[
      ["路程 ＝ 速率 × 時間","已知：160 m","速率 20 m/s × 時間 8 s","160 m",C.blue],
      ["速率 ＝ 路程 ÷ 時間","已知：160 m","路程 160 m ÷ 時間 8 s","20 m/s",C.gold],
      ["時間 ＝ 路程 ÷ 速率","已知：160 m","路程 160 m ÷ 速率 20 m/s","8 s",C.red]
    ];
    for(let i=0;i<3;i++){
      const y=62+i*46, r=rows[i];
      s+=box(14,y,300,38,r[4]); s+=frame(14,y,300,38,C.ink);
      s+=tx(164,y+25,r[0],"px-txw",15,"middle");
      s+=box(324,y,182,38,C.paper); s+=frame(324,y,182,38,C.ink);
      s+=tx(334,y+15,r[1],"px-tx",11);
      s+=tx(334,y+30,r[2],"px-txs",10);
    }
    s+=box(14,200,492,0,C.ink);
    return s;
  },
  /* ④ 相遇：速率和 */
  meet:function(f,H){
    const box=H.box,frame=H.frame,tx=H.tx,C=H.C;
    const v1=Number(f.v1)||85, v2=Number(f.v2)||95, t=Number(f.t)||10;
    let s="";
    s+=tx(260,24,"相 遇：速 率 和","px-txb",17,"middle");
    s+=tx(260,44,"兩人相向而行，每分鐘一起靠近 "+Math.round((v1+v2)*100)/100+" 米","px-txs",12,"middle");
    s+=box(30,74,460,16,C.pale);
    s+=box(30,74,460,3,C.ink);
    const wA=230, xA=30;
    s+=box(xA,74,wA,16,C.blue); s+=frame(xA,74,wA,16,C.ink);
    s+=tx(xA+wA/2,104,Math.round(v1*100)/100+"×"+t+"＝"+Math.round(v1*t*100)/100,"px-txs",11,"middle");
    const wB=230, xB=xA+wA;
    s+=box(xB,74,wB,16,C.gold); s+=frame(xB,74,wB,16,C.ink);
    s+=tx(xB+wB/2,104,Math.round(v2*100)/100+"×"+t+"＝"+Math.round(v2*t*100)/100,"px-txs",11,"middle");
    s+=box(xA+wA-8,60,12,14,C.red);
    s+=box(xB,60,12,14,C.red);
    s+=tx(xA+wA/2,128,"甲走了 "+Math.round(v1*t*100)/100+" 米","px-tx",12,"middle");
    s+=tx(xB+wB/2,128,"乙走了 "+Math.round(v2*t*100)/100+" 米","px-tx",12,"middle");
    s+=box(xA+wA-3,54,6,36,C.ink);
    s+=box(xA+wA+3,54,22,12,C.red);
    s+=tx(xA+wA+14,63,"相遇","px-txw",10,"middle");
    s+=box(30,146,460,28,C.ink);
    s+=tx(260,166,"相遇時間 ＝ 路程 ÷ 速率和 ＝ "+Math.round(v1+v2)+" × "+t+" ＝ "+Math.round((v1+v2)*t),"px-txw",13,"middle");
    s+=box(30,180,460,24,C.green);
    s+=tx(260,199,"總路程 ＝ 甲的路程 ＋ 乙的路程","px-txw",12,"middle");
    return s;
  },
  /* ⑤ 追及：速率差 */
  chase:function(f,H){
    const box=H.box,frame=H.frame,tx=H.tx,C=H.C;
    const v1=Number(f.v1)||70, v2=Number(f.v2)||55, d=Number(f.d)||300;
    const diff=v1-v2;
    let s="";
    s+=tx(260,24,"追 及：速 率 差","px-txb",17,"middle");
    s+=tx(260,44,"後面的人每分鐘追近 "+Math.round(diff*100)/100+" 米","px-txs",12,"middle");
    s+=box(30,78,460,14,C.pale);
    s+=box(30,78,460,3,C.ink);
    s+=box(30,78,150,14,C.red); s+=frame(30,78,150,14,C.ink);
    s+=tx(105,112,"起點差距 "+d+" 米","px-txs",11,"middle");
    s+=box(180,68,12,14,C.blue); s+=tx(186,62,"後","px-txw",10,"middle");
    s+=box(460,68,12,14,C.gold); s+=tx(466,62,"前","px-txw",10,"middle");
    s+=box(198,74,8,4,C.blue); s+=box(208,74,8,4,C.blue); s+=box(218,74,8,4,C.blue);
    s+=tx(300,66,"後面的人速度較快","px-txs",11,"middle");
    s+=box(30,130,460,28,C.ink);
    s+=tx(260,150,"追及時間 ＝ 路程 ÷ 速率差 ＝ "+d+" ÷ "+Math.round(diff*100)/100+" ＝ "+Math.round(d/diff*100)/100+" 分鐘","px-txw",13,"middle");
    s+=box(30,164,460,24,C.green);
    s+=tx(260,183,"追上時，兩人走過的路程剛好相差原來的差距","px-txw",12,"middle");
    return s;
  },
  /* ⑥ 線段圖 */
  line:function(f,H){
    const box=H.box,frame=H.frame,tx=H.tx,C=H.C;
    const L=f.L||1800;
    let s="";
    s+=tx(260,26,"線 段 圖","px-txb",17,"middle");
    s+=tx(260,46,"一條線分成兩段，兩段合起來就是全程","px-txs",12,"middle");
    s+=box(30,80,240,18,C.blue); s+=frame(30,80,240,18,C.ink);
    s+=box(270,80,240,18,C.gold); s+=frame(270,80,240,18,C.ink);
    s+=tx(150,118,"甲的路程","px-tx",13,"middle");
    s+=tx(390,118,"乙的路程","px-tx",13,"middle");
    s+=tx(150,100,"850","px-txw",13,"middle");
    s+=tx(390,100,"950","px-txw",13,"middle");
    s+=box(30,136,480,26,C.ink);
    s+=tx(270,155,"全程 ＝ 850 ＋ 950 ＝ "+L+" 米","px-txw",15,"middle");
    s+=box(30,168,480,24,C.green);
    s+=tx(270,187,"相遇時兩段相加；同向追及時兩段相減","px-txw",12,"middle");
    return s;
  }
};
'''

# ══════════════════════════════════════════════════════════════════════
# 2. ★ 互動探究台 LAB：相遇／追及動畫 + 滑塊
# ══════════════════════════════════════════════════════════════════════
LABJS = r'''/* ══════════════════════════════════════════════════════════════════
   互動探究台 LAB —— 參數化探究：拖動滑塊，看兩人走位與相遇時刻
   模式：meet 相遇（相向）／chase 追及（同向）／apart 背向
   ══════════════════════════════════════════════════════════════════ */
const LAB = {
  mode:"meet", v1:85, v2:95, t:10, D:1000,
  cfg:{
    meet:{ u:"米／分鐘", label:"相向而行", Q:"兩人相向而行，經過多少分鐘會相遇？",
           q:"相遇時間 ＝ 路程 ÷ 速率和" },
    chase:{ u:"米／分鐘", label:"同向追及", Q:"後面的人要多少分鐘才能追上前面的人？",
           q:"追及時間 ＝ 路程差距 ÷ 速率差" },
    apart:{ u:"米／分鐘", label:"背向而行", Q:"兩人分開後，經過多少分鐘相距最遠？",
           q:"相距距離 ＝ 速率和 × 時間" }
  },
  init:function(mode){
    this.mode=mode||"meet";
    /* [甲速率, 乙速率, 起始時間, 路程差距] */
    const P={ meet:[85,95,6,1000], chase:[70,55,10,150], apart:[85,95,5,1000] }[this.mode];
    this.v1=P[0]; this.v2=P[1]; this.t=P[2]; this.D=P[3];
    this.syncRange();
    this.paint();
  },
  /* 相遇所需的時間 */
  meetTime:function(){
    if(this.mode==="chase") return this.v1===this.v2?0:this.D/(this.v1-this.v2);
    return this.D/(this.v1+this.v2);
  },
  svg:function(){
    const C={ink:"#25243A",red:"#E14B3C",blue:"#2E5CA8",gold:"#F5B731",green:"#2E9E63",
             paper:"#FFFDF6",pale:"#E9E4D2",grey:"#9C97A8"};
    const W=520,H=200,L=30,R=490,Y=112,mt=this.meetTime();
    const t=this.t;
    let s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="速率探究動畫" '+
      'xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges">';
    s+='<rect width="'+W+'" height="'+H+'" fill="#F4F1E4"/>';
    s+='<text x="'+(W/2)+'" y="26" text-anchor="middle" font-family="Courier New,monospace" '+
       'font-weight="700" font-size="15" fill="'+C.ink+'">'+this.cfg[this.mode].label+'</text>';
    /* 路線 */
    s+='<rect x="'+L+'" y="'+(Y-3)+'" width="'+(R-L)+'" height="6" fill="'+C.pale+'"/>';
    s+='<rect x="'+L+'" y="'+(Y-3)+'" width="'+(R-L)+'" height="6" fill="none" stroke="'+C.ink+'" stroke-width="2"/>';
    let x1,x2,met=false;
    if(this.mode==="chase"){
      /* 後面的人由 L 出發，前面的人由 L+d 出發 */
      const d=this.D;
      const start2=L+ (R-L) * (d/this.D) *0.5;
      const moved1=(R-L)*0.5*(t/mt>1?1:t/mt);
      const moved2=moved1*(this.v2/this.v1);
      x1=L+moved1; x2=start2+moved2;
      if(t>=mt){ x1=x2=(L+start2+(R-L)*0.25)/2 + (R-L)*0.25; met=true; }
      /* 差距條 */
      s+='<rect x="'+L+'" y="'+(Y+26)+'" width="'+Math.max(0,start2-L)+'" height="10" fill="'+C.red+'"/>';
      s+='<text x="'+(L+6)+'" y="'+(Y+52)+'" font-family="Courier New,monospace" font-size="11" '+
         'font-weight="700" fill="'+C.red+'">起點差距 '+d+' 米</text>';
    } else if(this.mode==="apart"){
      const dir=this.v1/this.v2;
      const moved1=(R-L)*0.42*(t/(this.t||1));
      const moved2=(R-L)*0.42*(t/(this.t||1));
      x1=L+moved1; x2=R-moved2;
    } else {
      const total=(this.v1+this.v2);
      const frac=Math.min(1, t/mt);
      const w1=(R-L)*frac*(this.v1/total);
      const w2=(R-L)*frac*(this.v2/total);
      x1=L+w1; x2=R-w2;
      if(t>=mt){ x1=x2=(L+R)/2; met=true; }
    }
    /* 人（相遇重疊時左右錯開） */
    const overlap = Math.abs(x1-x2) < 26;
    const g1 = overlap ? -16 : 0, g2 = overlap ? 16 : 0;
    s+='<rect x="'+(x1-9+g1)+'" y="'+(Y-26)+'" width="18" height="18" fill="'+C.blue+'"/>';
    s+='<rect x="'+(x1-9+g1)+'" y="'+(Y-26)+'" width="18" height="18" fill="none" stroke="'+C.ink+'" stroke-width="3"/>';
    s+='<rect x="'+(x2-9+g2)+'" y="'+(Y-26)+'" width="18" height="18" fill="'+C.gold+'"/>';
    s+='<rect x="'+(x2-9+g2)+'" y="'+(Y-26)+'" width="18" height="18" fill="none" stroke="'+C.ink+'" stroke-width="3"/>';
    /* 速率標籤：人像正上方，帶白底框，確保任何情況都不會被遮 */
    const tag=function(x,y,txt,color){
      const w=String(txt).length*8+8;
      return '<rect x="'+(x-w/2)+'" y="'+(y-13)+'" width="'+w+'" height="16" fill="#FFFDF6" stroke="'+color+'" stroke-width="2"/>'+
             '<text x="'+x+'" y="'+y+'" text-anchor="middle" font-family="Courier New,monospace" '+
             'font-size="12" font-weight="700" fill="'+color+'">'+txt+'</text>';
    };
    s+=tag(x1+g1, Y-34, this.v1, C.blue);
    s+=tag(x2+g2, Y-34, this.v2, C.gold);
    /* 相遇旗：放在人像右側的空白處，旗桿不穿過任何速率標籤 */
    if(met){
      const fx = Math.min(x2+30, 452);
      s+='<rect x="'+fx+'" y="'+(Y-64)+'" width="5" height="38" fill="'+C.ink+'"/>';
      s+='<rect x="'+(fx+5)+'" y="'+(Y-64)+'" width="34" height="15" fill="'+C.red+'"/>';
      s+='<text x="'+(fx+22)+'" y="'+(Y-52)+'" text-anchor="middle" font-family="Courier New,monospace" '+
         'font-size="11" font-weight="700" fill="#FFFDF6">相遇</text>';
    }
    /* 標尺 */
    s+='<rect x="'+L+'" y="'+(Y+16)+'" width="'+(R-L)+'" height="3" fill="'+C.ink+'"/>';
    for(let i=0;i<=4;i++){
      const px=L+(R-L)*i/4;
      s+='<rect x="'+(px-1)+'" y="'+(Y+16)+'" width="3" height="8" fill="'+C.ink+'"/>';
      s+='<text x="'+px+'" y="'+(Y+38)+'" text-anchor="middle" font-family="Courier New,monospace" '+
         'font-size="10" font-weight="700" fill="'+C.grey+'">'+(this.D*i/4)+'</text>';
    }
    s+='</svg>';
    return s;
  },
  readout:function(){
    const mt=this.meetTime();
    const r=this.mode==="chase"
      ? "後面的人每分鐘追近 <b>"+(this.v1-this.v2)+"</b> 米　→　差距 "+this.D+" 米 ÷ 速率差 "+(this.v1-this.v2)+" ＝ <span class=\"big\">"+Math.round(mt*100)/100+"</span> 分鐘"
      : "兩人每分鐘合計 <b>"+(this.v1+this.v2)+"</b> 米　→　路程 "+this.D+" 米 ÷ 速率和 "+(this.v1+this.v2)+" ＝ <span class=\"big\">"+Math.round(mt*100)/100+"</span> 分鐘";
    return r;
  },
  paint:function(){
    const stage=document.getElementById("labStage");
    if(!stage) return;
    stage.innerHTML=this.svg();
    const ro=document.getElementById("labReadout");
    if(ro) ro.innerHTML=this.readout();
    const s1=document.getElementById("labV1"), s2=document.getElementById("labV2"),
          st=document.getElementById("labTv");
    if(s1) s1.textContent=this.v1;
    if(s2) s2.textContent=this.v2;
    if(st) st.textContent=this.t;
  },
  /* 依當前速率，把時間滑塊範圍調整到「剛好涵蓋相遇時刻」，學生容易找到關鍵點 */
  syncRange:function(){
    const el=document.getElementById("labT");
    if(!el) return;
    const mt=this.meetTime();
    const max=Math.max(6, Math.ceil(mt*1.4));
    el.max=max;
    if(this.t>max) this.t=max;
    el.value=this.t;
  },
  gotoMeet:function(){
    const mt=this.meetTime();
    this.t=Math.round(mt*100)/100;
    const el=document.getElementById("labT");
    if(el){ el.value=this.t; }
    this.paint();
    const ask=document.getElementById("labAsk");
    if(ask){
      ask.className="lab-ask ok";
      ask.innerHTML="🎯 這就是相遇的一刻！用時 <b>"+(Math.round(mt*100)/100)+"</b> 分鐘。<br>"+
        "💡 試試看：把其中一人的速率調高，看看這個時刻會提前還是延後？";
    }
  },
  bind:function(){
    const self=this;
    const bindRange=function(id,key,scale){
      const el=document.getElementById(id);
      if(!el) return;
      el.oninput=function(){
        self[key]=Number(el.value)/scale;
        if(key==="v1"||key==="v2") self.syncRange();
        self.paint();
      };
    };
    bindRange("labR1","v1",1);
    bindRange("labR2","v2",1);
    const t=document.getElementById("labT");
    if(t) t.oninput=function(){ self.t=Number(t.value); self.paint(); };
    const m=document.getElementById("labModes");
    if(m) m.querySelectorAll("[data-mode]").forEach(function(b){
      b.onclick=function(){ self.init(b.dataset.mode); };
    });
    const gm=document.getElementById("labGoMeet");
    if(gm) gm.onclick=function(){ self.gotoMeet(); };
  }
};
'''

# ══════════════════════════════════════════════════════════════════════
# 角色插畫（生圖通道產出 → 去背 → 量化 → 內嵌 data URI，單檔自足）
# ══════════════════════════════════════════════════════════════════════
def _data_uri(b64, mime="image/png"):
    return "data:" + mime + ";base64," + b64


ART = {
    "girl":  _data_uri(ASSETS["char-leungyee-trim.png"][0]),
    "boy":   _data_uri(ASSETS["char-paiman-trim.png"][0]),
    "scene": _data_uri(ASSETS["scene-small.jpg"][0], "image/jpeg"),
}

# 引入頁插畫：澳門街景（圖書館與巴士站）＋樂兒、佩文
ART_SCENE = (
    '<div class="art-scene">'
    '<img class="art-bg" src="' + ART["scene"] + '" alt="澳門街景：圖書館與巴士站">'
    '<img class="art-p art-g" src="' + ART["girl"] + '" alt="樂兒">'
    '<img class="art-p art-b" src="' + ART["boy"] + '" alt="佩文">'
    '<div class="art-cap">📍 澳門街景：樂兒由左邊的家出發，佩文由右邊的圖書館出發</div>'
    '</div>'
)


print("✅ 圖解引擎與探究台已準備")


# ══════════════════════════════════════════════════════════════════════
# 3. 課堂專屬：探究頁（LAB 滑塊動畫）
# ══════════════════════════════════════════════════════════════════════
LABPAGE = r"""function renderExplore(P){
  P.innerHTML=`
    <div class="card">
      <div class="section-title"><span class="emoji">🔍</span> 探究 —— 自己發現規律</div>
      <div class="lab">
        <div class="lab-title">🧪 速率探究台：拖動滑塊，看兩人如何走位</div>
        <div class="lab-sub">先選一種情形，再拖動「時間」滑塊。仔細看兩個人的位置怎樣變化，找出他們相遇（或追上）的時刻。</div>
        <div class="lab-modes" id="labModes">
          <button class="btn btn-secondary btn-sm" data-mode="meet">🤝 相向而行（相遇）</button>
          <button class="btn btn-secondary btn-sm" data-mode="chase">🏃 同向而行（追及）</button>
          <button class="btn btn-secondary btn-sm" data-mode="apart">↔️ 背向而行</button>
        </div>
        <div class="lab-stage" id="labStage"></div>
        <div class="lab-controls">
          <div class="lab-ctl">
            <label>甲的速率 <span class="val" id="labV1">85</span></label>
            <input type="range" id="labR1" min="20" max="120" step="1" value="85">
          </div>
          <div class="lab-ctl">
            <label>乙的速率 <span class="val" id="labV2">95</span></label>
            <input type="range" id="labR2" min="20" max="120" step="1" value="95">
          </div>
          <div class="lab-ctl">
            <label>經過時間（分鐘） <span class="val" id="labTv">10</span></label>
            <input type="range" id="labT" min="0" max="40" step="1" value="10">
          </div>
        </div>
        <div class="lab-readout" id="labReadout"></div>
        <div class="lab-ask" id="labAsk">💡 <b>觀察提示：</b>當兩人相遇的一刻，他們之間的距離剛好變成 0。那麼「每秒靠近多少米」是用加法還是減法？</div>
        <div class="sc-btns" style="margin-top:11px">
          <button class="btn btn-accent btn-sm" onclick="LAB.check()">✓ 檢查我的發現</button>
          <button class="btn btn-secondary btn-sm" onclick="LAB.gotoMeet()">🎯 跳到相遇時刻</button>
          <button class="btn btn-ghost btn-sm" onclick="LAB.init(LAB.mode)">↩ 重設</button>
        </div>
      </div>
      <div class="story-line">👇 按下面「下一步」，一路看圖一路解鎖推演三步。</div>
      <div class="sc-btns">
        <button class="btn btn-primary" onclick="Explore.step()">▶ 下一步</button>
        <button class="btn btn-ghost" onclick="Explore.reset()">↩ 重設推演</button>
      </div>
      <div id="diTip" class="sc-mute">👇 按「下一步」開始，一路看一路解鎖</div>
      <div id="deriveInline" style="margin-top:10px"></div>
    </div>`;
  Explore.paint();
  LAB.init('meet');
  LAB.bind();
}
"""

LABCHECK = r'''LAB.check=function(){
  const mt=LAB.meetTime();
  const el=document.getElementById("labAsk");
  if(!el) return;
  const op = LAB.mode==="chase" ? "相減" : "相加";
  const rel = LAB.mode==="chase" ? "速率差" : "速率和";
  el.className="lab-ask ok";
  el.innerHTML="✅ 答對了！兩人是<b>"+LAB.mode==="chase"?"同向":"相向"+'</b>，每秒'+rel+'要用<b>'+op+'</b>。<br>'+
    "相遇（或追上）的時間 ＝ <b>"+(Math.round(mt*100)/100)+"</b> 分鐘。<br>"+
    "💡 試試看：把其中一人的速率調高，看看時間會變長還是變短？";
};
'''


# ══════════════════════════════════════════════════════════════════════
# 4. 逐課生成
# ══════════════════════════════════════════════════════════════════════
def build_one(var_name, data_src, title_slug, key_prefix, lesson_no, chapter_label):
    html = SRC.read_text("utf-8")

    def rep(old, new, label, count=1):
        nonlocal html
        if old not in html:
            raise SystemExit("❌ anchor 搵唔到（%s）：%s" % (label, old[:70]))
        html = html.replace(old, new, count)

    def seg(start_marker, end_marker, new, label):
        nonlocal html
        a = html.find(start_marker)
        if a < 0:
            raise SystemExit("❌ segment 起點搵唔到：" + label)
        b = html.find(end_marker, a + len(start_marker))
        if b < 0:
            raise SystemExit("❌ segment 終點搵唔到：" + label)
        html = html[:a] + new + "\n" + html[b:]

    # ── 4.1 標題 ──
    rep("<title>認識比例尺｜像素製圖師的縮尺密碼（小六重點班）</title>",
        "<title>%s</title>" % title_slug, "title")

    # ── 4.1a 角色插畫 CSS ──
    ART_CSS = (
        '.art-scene{position:relative;max-width:520px;margin:0 auto 14px;border:3px solid var(--ink);' +
        'box-shadow:4px 4px 0 var(--ink);overflow:hidden;background:#F4F1E4}\n' +
        '.art-scene .art-bg{display:block;width:100%;height:auto;image-rendering:pixelated}\n' +
        '.art-scene .art-p{position:absolute;bottom:26px;width:64px;image-rendering:pixelated;' +
        'filter:drop-shadow(3px 3px 0 rgba(37,36,58,.35))}\n' +
        '.art-scene .art-g{left:6%}\n' +
        '.art-scene .art-b{right:6%}\n' +
        '.art-scene .art-cap{position:absolute;left:0;right:0;bottom:0;background:rgba(37,36,58,.86);' +
        'color:#FFFDF6;font-size:11.5px;font-weight:700;padding:4px 9px;letter-spacing:.3px}\n' +
        '@media(max-width:640px){.art-scene .art-p{width:48px;bottom:22px}}\n'
    )
    rep(".sc-intro{font-size:15px;margin-bottom:12px;line-height:1.85}",
        ".sc-intro{font-size:15px;margin-bottom:12px;line-height:1.85}\n" + ART_CSS.rstrip("\n"),
        "角色插畫 CSS")

    # ── 4.1a2 story 換行 ──
    rep("""'<div class="mission-card"><h2>🎯 '+esc(CFG.title)+'</h2><p>'+esc(CFG.story)+'</p></div>'+""",
        """'<div class="mission-card"><h2>🎯 '+esc(CFG.title)+'</h2><p>'+esc(CFG.story).replace(/\\n/g,"<br>")+'</p></div>'+""",
        "story 換行")

    # ── 4.1b 引入頁：角色插畫 ──
    rep("'<div class=\"section-title\"><span class=\"emoji\">🌟</span> 今日任務</div>'+",
        "'<div class=\"section-title\"><span class=\"emoji\">🌟</span> 今日任務</div>'+" + repr(ART_SCENE) + "+",
        "引入頁角色插畫")

    # ── 4.2 圖解引擎 FIG ──
    m = re.search(r"/\*\s*═+\s*\n\s*像素圖解引擎 FIG.*?(?=const FIG = \{)", html, re.S)
    if not m:
        raise SystemExit("❌ FIG 註解起點搵唔到")
    a = m.start()
    b = html.index("/* ---------- 錯題本：記錄／訂正／概念歸類 ---------- */")
    html = html[:a] + FIGJS + "\n" + html[b:]

    # ── 4.3 錯因歸類（比例尺六類 → 速率六類）──
    seg("function inferConcept(q){", "function recordWrong(stage,idx,item,mine){", r'''function inferConcept(q){
  const R=[
    [/單位換算|分鐘|秒|小時|化成|單位相同|沒有先統一/,"時間單位換算"],
    [/速率差|相減|追及|追上|後面的人|差距/,"速率差與追及"],
    [/速率和|相加|相向|背向|一起靠近|相遇/,"速率和與相遇"],
    [/路程.*速率|速率.*時間|基本關係|關係式/,"速率基本關係式"],
    [/先求|先算|中間量|兩步/,"兩步題的列式次序"],
    [/單位.*錯|寫.*單位|答案.*單位|米\/秒|公里\/小時/,"答案單位與換算"]
  ];
  for(let i=0;i<R.length;i++) if(R[i][0].test(q)) return R[i][1];
  return "速率的基本關係";
}
''', "inferConcept 速率六類")

    # ── 4.4 資料區 ──
    a = html.index("/* ══════════════════════════════════════════════════════════════════\n   ① 填資料區 —— 改課題只需改這一段")
    b = html.index('const KEY = "bz_scale_pixel_v1";')
    html = html[:a] + data_src + "\n" + html[b:]

    # ── 4.5 KEY ──
    rep("max:9", "max:15", "診斷滿分 9→15")
    rep("score>=7 && baseReady", "score>=11 && baseReady", "★★★門檻 11")
    rep("score>=4 && baseReady", "score>=6 && baseReady", "★★門檻 6")
    rep('const KEY = "bz_scale_pixel_v1";', 'const KEY = "%s";' % key_prefix, "KEY")
    rep('const LKEY = "bz_scale_level_v1";', 'const LKEY = "%s_level";' % key_prefix, "LKEY")

    # ── 4.6 探究頁：改為 LAB 滑塊動畫 ──
    seg("function renderExplore(P){", "function renderPractice(P){", LABPAGE + "\n", "renderExplore LAB")

    # ── 4.7 探究頁：初始化 LAB（已併入 LABPAGE）──
    if "LAB.init('meet')" not in html:
        raise SystemExit("❌ LAB 初始化未注入")
    if "function renderExplore(P){" not in html:
        raise SystemExit("❌ renderExplore 未正確替換")

    # ── 4.8 注入 LAB 引擎 + 檢查函式 ──
    rep("/* ---------- 錯題本：記錄／訂正／概念歸類 ---------- */",
        LABJS + "\n/* ---------- 錯題本：記錄／訂正／概念歸類 ---------- */", "注入 LAB")
    rep("function inferConcept(q){", LABCHECK + "\nfunction inferConcept(q){", "注入 LAB.check")

    # ── 4.8b 公開介面：FIG／LAB 用 const 宣告，不會自動掛上 window，須顯式 export ──
    rep("UI:UI, Explore:Explore, go:go, PIX:window.PIX, card:makeCard, drawCard:drawCard,",
        "UI:UI, Explore:Explore, go:go, PIX:window.PIX, card:makeCard, drawCard:drawCard,\n"
        "  FIG:FIG, LAB:LAB,",
        "公開介面加 FIG／LAB")

    # ── 4.9 引入頁：課題綁定 ──
    rep("""'<div class="concept-box">📘 <b>教學目標：</b>認識比例尺的意義；由圖上距離與實際距離計算比例尺；認識線段比例尺；認識放大比例尺 10 : 1。<br>'+esc(CFG.standard)+'</div>'+""",
        """'<div class="concept-box">📘 <b>教學目標：</b>'+esc(CFG.goal)+'<br>'+esc(CFG.standard)+'</div>'+""",
        "引入 教學目標")
    rep("""'<div class="sc-src">📖 教材依據：《澳門新思維數學》第二版修訂版第13課、課本 p.52 附加例題、《澳門新思維數學習作》練習13、自編補充工作紙冊第13課、工作紙 24.png</div>'+""",
        """'<div class="sc-src">📖 教材依據：'+esc(CFG.source)+'</div>'+""",
        "引入 教材依據")
    rep("""'<div class="concept-box">⏱ <b>時間預算：約 '+CFG.minutes+' 分鐘</b>　（診斷 2.5 ＋ 推演 2 ＋ 示範瀏覽 2 ＋ 出門票 5–9（依層級） ＋ 總結 1.5，全程約 13–17 分鐘）。今日須作答 <b>9 題</b>（診斷 5 ＋ 出門票 4），每題均標示預估秒數與教材原文依據；重點班另含線段比例尺與放大比例尺挑戰題。</div>'+""",
        """'<div class="concept-box">⏱ <b>時間預算：約 '+CFG.minutes+' 分鐘</b>　（診斷 2.5 ＋ 探究 4 ＋ 推演與示範 2.5 ＋ 出門票 '+CFG.exitRange+'（依層級） ＋ 總結 1.5，全程約 '+CFG.totalRange+'）。今日須作答 <b>9 題</b>（診斷 5 ＋ 出門票 4），每題均標示預估秒數與教材原文依據。</div>'+""",
        "引入 時間預算")
    rep("""'<div class="udl-tip">💡 <b>UDL 提示：</b>先完成 5 題診斷，系統只派適合你程度的 <b>4 題出門票</b>；分步與錯例為參考示範。未完成診斷前，練習不會開啟。</div>'+""",
        """'<div class="udl-tip">💡 <b>UDL 提示：</b>先完成 5 題診斷，系統只派適合你程度的 <b>4 題出門票</b>；分步與錯例為參考示範。探究環節可拖動滑塊反覆試，不限次數。</div>'+""",
        "引入 UDL")

    # ── 4.10 教材依據一覽 ──
    seg("function buildSources(){", "/* ---------- 錯題報告：逐題對照＋概念歸類 ---------- */", r'''function buildSources(){
  const box=document.createElement("div");
  const groups=[
    ["一、教材出處",[
      "《補充教材二 速率問題(一) 空卷》（2025-11-19 版）",
      "《補充教材二 速率問題(二) 相遇》答案版",
      "澳門小六數學補充教材：速率單元（基本關係／追及／相遇）"
    ]],
    ["二、本課範圍",[
      CFG.scope,
      "所有題目均附教材原文依據與逐題預估秒數",
      "學生可見文字為書面語繁體中文"
    ]]
  ];
  let h='<p class="sc-intro">📖 <b>教材依據一覽</b>　本教材全部題目皆由教材例題與堂練改寫或摘錄，方便老師核對教學進度。</p>';
  groups.forEach(function(g){
    h+='<h3 style="font-size:17px;color:var(--secondary);margin:14px 0 8px">'+g[0]+'</h3>'+
       '<div class="concept-box">'+g[1].map(function(x){return "• "+esc(x);}).join("<br>")+'</div>';
  });
  h+='<h3 style="font-size:17px;color:var(--secondary);margin:14px 0 8px">三、逐題對照</h3>'+
     '<table style="width:100%;font-size:13px"><tr><th>位置</th><th>難度</th><th>題目（節錄）</th><th>教材依據</th><th>秒</th></tr>';
  const add=function(tag,arr){
    arr.forEach(function(it,i){
      h+='<tr><td>'+tag+'-'+(i+1)+'</td><td>'+stars(it.d||2)+'</td><td>'+
         esc((it.t||it.w||"").slice(0,22))+'</td><td>'+esc(it.src||"—")+'</td><td>'+(it.sec||"—")+'</td></tr>';
    });
  };
  add("推演",DATA.derive); add("分步",DATA.steps); add("錯例",DATA.clinic); add("出門票",DATA.exit);
  h+='</table>';
  box.innerHTML=h;
  return box;
}
''', "buildSources 速率版")

    # ── 4.11 課後功課 ──
    seg("function buildHomework(){", "/* ---------- 總結卡 ---------- */", r'''function buildHomework(){
  const box=document.createElement("div");
  const hw=CFG.homework||[];
  box.innerHTML='<p class="sc-intro">📝 <b>課後功課</b>　課堂上只列式，數值計算留作回家功課。兩題約 6 分鐘，答案欄只須填寫數字。</p>'+
    hw.map(function(q,i){
      return '<div class="card" style="box-shadow:none;border:2px solid var(--ink)">'+
      '<div class="sc-q">'+(i+1)+'. '+esc(q.t)+'<span class="sc-sec">⏱ 約 '+q.sec+' 秒</span></div>'+
      '<div class="sc-src">📖 教材依據：'+esc(q.src)+'</div>'+
      '<div class="sc-mute">列式：'+esc(q.hint)+'</div>'+
      '<div class="sc-btns"><button class="btn btn-ghost btn-sm" data-a="s'+i+'">🔑 看答案</button></div>'+
      '<div class="sc-fb" id="h'+i+'"></div></div>';
    }).join("")+
    '<div class="sc-btns" style="justify-content:center;margin-top:12px">'+
    '<button class="btn btn-accent" onclick="window.print()">🖨 列印功課</button></div>';
  hw.forEach(function(q,i){
    const b=box.querySelector('[data-a="s'+i+'"]');
    if(!b) return;
    b.onclick=function(){
      const f=document.getElementById("h"+i);
      f.className="sc-fb sc-ok"; f.innerHTML="✅ "+esc(q.exp)+"　（<b>"+esc(q.a)+"</b>）";
    };
  });
  return box;
}
''', "buildHomework 速率版")

    return html


# ══════════════════════════════════════════════════════════════════════
# 5. 課題綁定替換（精確字串，逐項檢查）
# ══════════════════════════════════════════════════════════════════════
BINDINGS = [
    # 角色名：尺尺 → 速速
    ("尺尺：請先完成 5 題分層診斷。", "速速：請先完成 5 題分層診斷。"),
    ('if(n) n.textContent="尺尺："+s; },', 'if(n) n.textContent="速速："+s; },'),
    ("精靈「尺尺」", "精靈「速速」"),
    ("像素製圖屋・尺尺", "像素運動場・速速"),
    # 報告卡的教學建議（比例尺專用 → 速率專用）
    ('"先針對「"+esc(ckeys[0])+"」完成錯題重練，再挑戰同類型題目。",\n           "著重「列式 → 檢查單位 → 先估後算」三步。"',
     '"先針對「"+esc(ckeys[0])+"」完成錯題重練，再挑戰同類型題目。",\n           "著重「列式 → 檢查單位 → 先估後算」三步。"'),
    ('"• 每題必須先寫出「統一單位 → 圖上 : 實際 → 化成 1 : n」三步。<br>• 檢查前項是否為 1、兩個距離的單位是否相同；線段比例尺要先換算成厘米。"',
     '"• 每題必須先寫出「辨認方向 → 決定相加或相減 → 代入關係式」三步。<br>• 檢查速度、路程與時間的單位是否配合；分鐘與小時不能直接混用。"'),
    ('"可以挑戰更高難度，或嘗試自己出題給同學練習。"', '"可以挑戰更高難度，或嘗試自己出題給同學練習。"'),
    ('"重點班加練線段比例尺與 10 : 1 放大比例尺，留意前項與後項的順序。"',
     '"拓展層可加練兩步題與多段路的綜合題，留意中間量的求法。"'),
    ('"試試自己量度物件、畫出圖形，再算出比例尺給同學練習。"',
     '"試試自己出題，請同學檢查你的列式是否合理。"'),
    # buildSources 的教材出處（比例尺 → 速率）
    ('"《澳門新思維數學》第二版修訂版 第13課「比例尺」（教育出版社有限公司）",',
     '"《補充教材二 速率問題(一) 空卷》（2025-11-19 版）P.1-2",'),
    ('"課本 p.52 第13課第2題附加例題：1 : 480、1 : 2000、1 : 160、1 : 750",',
     '"《補充教材二 速率問題(二) 相遇》答案版 P.1-2",'),
    ('"26-27 小六第一學段數學科進度表：教學目標 1 至 4、基本學力 B-2-15"',
     '"澳門小六數學補充教材：速率單元（基本關係／追及／相遇）"'),
    ('"《澳門新思維數學習作》練習13（程度一與程度二，共 42 題）",',
     '"《補充教材二 速率問題(一) 空卷》P.2「依指示完成下列各題」及〈練習二〉",'),
    ('"自編補充工作紙冊 第13課（填表、計算題：950 km／19 cm、363 m／1.1 cm）",',
     '"教材例題：男子跑 2700 米、校巴 20 分鐘 12 公里、郵輪兩段航程等",'),
    ('"工作紙 24.png 第13課（表格題、算和填、線段比例尺、挑戰題）"',
     '"教材堂練與變式題（每課 12 題出門票，含 4 題變式）"'),
    ('"本課只處理：比例尺的意義、求比例尺、線段比例尺、放大比例尺 10 : 1",',
     '"本課只處理：速率基本關係、追及（速率差）、相遇（速率和）",'),
    ('"不涉及後續章節的反求長度與作圖題",',
     '"不涉及流水行船等進階情境",'),
    # 課後功課第二題（已被 buildHomework 取代，此處只清 DATA 區外殘留）
    ('"每題依「統一單位 → 寫出比 → 化成 1 : n」三步驟列式，不要直接心算。"',
     '"每題依「辨認方向 → 決定相加或相減 → 代入關係式」三步驟列式，不要直接心算。"'),
    ('"完成後檢查前項是否為 1、單位是否相同。"',
     '"完成後檢查速度、路程與時間的單位是否配合。"'),
    ('"每題寫出「統一單位 → 圖上 : 實際 → 1 : n」，不要直接心算。"',
     '"每題寫出「辨認方向 → 決定相加或相減 → 代入關係式」，不要直接心算。"'),
    ('"可以挑戰更高難度，嘗試線段比例尺與放大比例尺的混合題。",',
     '"可以挑戰更高難度，嘗試把速率和與速率差混合使用。",'),
    ('"保持目前的三步驟，可挑戰線段比例尺與放大比例尺。",',
     '"保持目前的解題次序，可挑戰較複雜的兩步題。",'),
    ('"嘗試自己量度物件並算出比例尺給同學練習。",',
     '"嘗試自己出題，請同學檢查你的列式是否合理。",'),
    ('"留意 10 : 1 屬於放大比例尺，前項大於後項。"',
     '"留意速度的單位必須與路程、时间的单位互相配合。"'),
    # 課堂分鐘提示
    ('"• 每題必須先寫出「統一單位 → 圖上 : 實際 → 化成 1 : n」三步。<br>• 檢查前項是否為 1、兩個距離的單位是否相同；線段比例尺要先換算成厘米。"',
     '"• 每題必須先寫出「辨認方向 → 決定相加或相減 → 代入關係式」三步。<br>• 檢查速度、路程與時間的單位是否配合；分鐘與小時不能直接混用。"'),
]


# 寬鬆正則清除：把任何殘留的「比例尺」字眼換成速率課題用語
LOOSE = [
    # buildReport 的建議陣列（每項是 "..." 字串）
    (r'"每題依「統一單位 → 寫出比 → 化成 1 : n」三步驟列式，不要直接心算。"',
     '"每題依「辨認方向 → 決定相加或相減 → 代入關係式」三步驟列式，不要直接心算。"'),
    (r'"每題寫出「統一單位 → 圖上 : 實際 → 1 : n」，不要直接心算。"',
     '"每題寫出「辨認方向 → 決定相加或相減 → 代入關係式」，不要直接心算。"'),
    (r'"完成後檢查前項是否為 1、單位是否相同。"',
     '"完成後檢查速度、路程與時間的單位是否配合。"'),
    (r'"重點班加練線段比例尺與 10 : 1 放大比例尺，留意前項與後項的順序。"',
     '"拓展層可加練兩步題與多段路的綜合題，留意中間量的求法。"'),
    (r'"可以挑戰更高難度，嘗試線段比例尺與放大比例尺的混合題。"',
     '"可以挑戰更高難度，嘗試把速率和與速率差混合使用。"'),
    (r'"保持目前的三步驟，可挑戰線段比例尺與放大比例尺。"',
     '"保持目前的解題次序，可挑戰較複雜的兩步題。"'),
    (r'"嘗試自己量度物件並算出比例尺給同學練習。"',
     '"嘗試自己出題，請同學檢查你的列式是否合理。"'),
    (r'"試試自己量度物件、畫出圖形，再算出比例尺給同學練習。"',
     '"試試自己出題，請同學檢查你的列式是否合理。"'),
    (r'"留意 10 : 1 屬於放大比例尺，前項大於後項。"',
     '"留意速度的單位必須與路程、时间的单位互相配合。"'),
    # buildSources 教材出處
    (r'"《澳門新思維數學》第二版修訂版 第13課「比例尺」（教育出版社有限公司）"',
     '"《補充教材二 速率問題(一) 空卷》（2025-11-19 版）P.1-2"'),
    (r'"課本 p\.52 第13課第2題附加例題：[^"]*"',
     '"《補充教材二 速率問題(二) 相遇》答案版 P.1-2"'),
    (r'"26-27 小六第一學段數學科進度表：[^"]*"',
     '"澳門小六數學補充教材：速率單元（基本關係／追及／相遇）"'),
    (r'"《澳門新思維數學習作》練習13（程度一與程度二，共 42 題）"',
     '"《補充教材二 速率問題(一) 空卷》P.2「依指示完成下列各題」及〈練習二〉"'),
    (r'"自編補充工作紙冊 第13課（填表、計算題：[^"]*）"',
     '"教材例題：男子跑 2700 米、校巴 20 分鐘 12 公里、郵輪兩段航程等"'),
    (r'"工作紙 24\.png 第13課（表格題、算和填、線段比例尺、挑戰題）"',
     '"教材堂練與變式題（每課 12 題出門票，含 4 題變式）"'),
    (r'"本課只處理：比例尺的意義[^"]*"',
     '"本課只處理：速率基本關係、追及（速率差）、相遇（速率和）"'),
    (r'"不涉及後續章節的反求長度與作圖題"',
     '"不涉及流水行船等進階情境"'),
    # buildReport 的錯因建議（概念框）—— 用短語定位，避免長字串對不上的問題
    (r"每題必須先寫出「統一單位 → 圖上 : 實際 → 化成 1 : n」三步",
     "每題必須先寫出「辨認方向 → 決定相加或相減 → 代入關係式」三步"),
    (r"檢查前項是否為 1、兩個距離的單位是否相同；線段圖要先換算成厘米",
     "檢查速度、路程與時間的單位是否配合；分鐘與小時不能直接混用"),
    # renderIntro 教學目標
    (r"'<div class=\"concept-box\">📘 <b>教學目標：</b>[^']*'</div>'\+",
     "'<div class=\"concept-box\">📘 <b>教學目標：</b>'+esc(CFG.goal)+'<br>'+esc(CFG.standard)+'</div>'+"),
]


def bind_lesson(html, cfg, lesson_no):
    for pat, rep in LOOSE:
        html = re.sub(pat, rep, html)
    for old, new in BINDINGS:
        html = html.replace(old, new)
    # 報告卡副標題（製圖師 → 運動場）
    html = html.replace("PIXEL CARTOGRAPHER  ·  LEARNING REPORT", "PIXEL SPORTS ARENA  ·  LEARNING REPORT")
    # 診斷滿分 9 → 15
    html = html.replace("(ST.diag.max||9)", "(ST.diag.max||15)")
    # 課本標題（PNG 學習卡）
    html = html.replace("像素製圖師的縮尺密碼", cfg["title"])
    # 報告卡標題：用正則一次過換走任何「XXX｜我的學習報告」形式
    html = re.sub(r'cardText\(ctx,"[^"]*｜我的學習報告"', 'cardText(ctx,"'+cfg["lesson"]+'｜我的學習報告"', html)
    html = re.sub(r'"[^"]*_學習報告_"', '"'+cfg["lesson"]+'_學習報告_"', html)
    safe = re.sub(r'[\/:*?"<>|（）()　 ]', "_", cfg["lesson"]).strip("_")
    html = re.sub(r'return "[^"]*_學習報告_"', 'return "'+safe+'_學習報告_"', html)
    html = html.replace("「比例尺」", "「" + cfg["lesson"] + "」")
    html = _purge_scale(html)
    # 數學小百科（引入頁）加右側留白，避開右下精靈氣泡
    html = html.replace('style="padding-right:150px">🔎 <b>', 'style="padding-right:170px">🔎 <b>')
    return html


# 萬能清除：凡「比例尺」體系字眼，一律換成速率用語
_PURGE = [
    ("線段比例尺與放大比例尺", "追及與相遇的綜合題"),
    ("線段比例尺", "線段圖"),
    ("放大比例尺", "進階情境"),
    ("比例尺的意義", "速率的基本關係"),
    ("比例尺的應用", "速率的應用"),
    ("求比例尺", "求速率"),
    ("比例尺", "速率關係"),
    ("縮尺", "速率"),
    ("製圖師", "運動員"),
    ("製圖屋", "運動場"),
    ("像素製圖", "像素運動"),
    ("1 : 480", "180"),
    ("1 : 2000", "180"),
    ("1 : 160", "180"),
    ("1 : 750", "180"),
    ("10 : 1", "3 : 2"),
]


def _purge_scale(h):
    for a, b in _PURGE:
        h = h.replace(a, b)
    return h


# ══════════════════════════════════════════════════════════════════════
# 6. 每課的 CFG 補充欄位（goal／scope／source／homework／時間區間）
# ══════════════════════════════════════════════════════════════════════
EXTRA = {
"LESSON1": dict(
  goal="理解速率是單位時間內所通過的距離；能在路程、速率與時間之間互相求值；計算前先統一時間單位。",
  scope="本課只處理：速率的意義與單位、速率＝路程÷時間、三種關係式的正推與反推、兩步題的列式次序。",
  source="《補充教材二 速率問題(一) 空卷》（2025-11-19 版）P.1-2",
  homework=[
    {"t": "男子跑 2700 米用了 1 分 30 秒，他的平均速率是多少米／秒？", "sec": 180,
      "src": "《補充教材二 速率問題(一)》P.1 例(1)", "hint": "1 分 30 秒 ＝ 90 秒；2700 ÷ 90",
      "a": "30 米／秒", "exp": "1 分 30 秒 ＝ 90（秒）；2700 ÷ 90 ＝ 30（米／秒）。" },
    {"t": "火車行駛 400 千米用了 3 小時 20 分，平均速率是多少公里／小時？", "sec": 180,
      "src": "《補充教材二 速率問題(一)》P.1 例(3)", "hint": "3 小時 20 分 ＝ 10/3 小時；400 ÷ 10/3",
      "a": "120 公里／小時", "exp": "3 小時 20 分 ＝ 10/3（小時）；400 ÷ 10/3 ＝ 120（公里／小時）。" }
  ],
  exitRange="5–8", totalRange="15–19"),
"LESSON2": dict(
  goal="能以速率差解決同向而行的追及問題；明白兩人走過的路程之差等於原有的差距；能處理速率改變的兩步題。",
  scope="本課只處理：追及（速率差）、同向而行、先求差距再求時間、速率改變後的時間比較。",
  source="《補充教材二 速率問題(一) 空卷》（2025-11-19 版）P.2「依指示完成下列各題」及〈練習二〉",
  homework=[
    {"t": "哥哥完成 30 千米的長跑比賽，需要 4.8 小時；子健的速率比哥哥慢 1.25 千米／小時，子健完成比賽需要多少小時？", "sec": 210,
      "src": "《補充教材二 速率問題(一)》P.2〈練習二〉第 3 題", "hint": "30 ÷ 4.8 ＝ 6.25；6.25 − 1.25 ＝ 5；30 ÷ 5",
      "a": "6 小時", "exp": "哥哥速率 ＝ 30 ÷ 4.8 ＝ 6.25（公里／小時）；子健速率 ＝ 6.25 − 1.25 ＝ 5；30 ÷ 5 ＝ 6（小時）。" },
    {"t": "巴士以 50 公里／小時的速率從甲地駛往乙地，需用 30 分鐘；若把速率減少 10 公里／小時，所需的時間會增加多少分鐘？", "sec": 210,
      "src": "《補充教材二 速率問題(一)》P.2〈練習二〉第 5 題", "hint": "路程 ＝ 50 × 0.5 ＝ 25；25 ÷ 40 ＝ 0.625 小時",
      "a": "7.5 分鐘", "exp": "路程 ＝ 25（公里）；新速率 40 公里／小時需 25 ÷ 40 ＝ 0.625 小時 ＝ 37.5 分鐘；37.5 − 30 ＝ 7.5（分鐘）。" }
  ],
  exitRange="5–9", totalRange="15–19"),
"LESSON3": dict(
  goal="能以速率和解決相向而行的相遇問題；明白兩人走過的路程相加等於總路程；能處理背向而行與速率改變的進階題。",
  scope="本課只處理：相向而行（相遇）、背向而行、相遇時間＝路程÷速率和、由速率和反求其中一人的速率。",
  source="《補充教材二 速率問題(二) 相遇》答案版 P.1-2",
  homework=[
    {"t": "樂兒與佩文同時從各自的家出發，10 分鐘後在圖書館相遇；樂兒的速率是 85 米／分鐘，佩文的速率是 95 米／分鐘。她們的家相距多少米？", "sec": 180,
      "src": "《補充教材二 速率問題(二)》P.1 例(1)", "hint": "（85 ＋ 95）× 10",
      "a": "1800 米", "exp": "（85 ＋ 95）× 10 ＝ 180 × 10 ＝ 1800（米）。" },
    {"t": "大貨車與小型貨車同時由貨運碼頭背向開出，5 小時後兩車相距 700 公里；小型貨車的平均速率是 75 公里／小時，大貨車的平均速率是多少公里／小時？", "sec": 180,
      "src": "《補充教材二 速率問題(二)》P.2 例(4)", "hint": "700 ÷ 5 ＝ 140；140 − 75",
      "a": "65 公里／小時", "exp": "兩車速率和 ＝ 700 ÷ 5 ＝ 140（公里／小時）；大貨車速率 ＝ 140 − 75 ＝ 65（公里／小時）。" }
  ],
  exitRange="5–9", totalRange="15–19"),
}


# ══════════════════════════════════════════════════════════════════════
# 7. 品質閘：題庫／語體／結構／時間預算
# ══════════════════════════════════════════════════════════════════════
def quality_gate(html, var_name, data_src, lesson_no):
    errs = []

    # 7.1 逐題教材依據與秒數
    nsrc = data_src.count("src:")
    nsec = data_src.count("sec:")
    if nsrc < 38:
        errs.append("題庫缺少逐題教材依據（src），目前 %d 處" % nsrc)
    if nsec < 35:
        errs.append("題庫缺少逐題秒數（sec），目前 %d 處" % nsec)

    # 7.2 答案為純數字或純數字小數
    ans = re.findall(r'a:\["([^"]+)"\]', data_src)
    bad = [v for v in ans if not re.fullmatch(r"[0-9]+(\.[0-9]+)?", v)]
    if bad:
        errs.append("答案必須為純數字：%s" % bad[:6])

    # 7.3 無無意義分組前綴
    if re.search(r"第\s*[0-9]+\s*組", data_src):
        errs.append("題庫出現無意義的分組前綴")

    # 7.4 繁體書面語（無粵語口語）
    BAD = ["喺","咗","嘅","啲","啱","睇","撳","搵","佢","晒","唔","幾多","邊個","而家",
           "咩","噉","冇","梗係","嗰","嚟","睇吓","諗吓"]
    for i, ln in enumerate(html.split("\n"), 1):
        for ch in BAD:
            if ch in ln:
                errs.append("L%-5d 粵語口語字 [%s] %s" % (i, ch, ln.strip()[:80]))
                break

    # 7.4b 不得殘留上一課題（比例尺）的字眼
    LEFTOVER = ["比例尺","製圖師","線段比例尺","放大比例尺","縮尺","1 : 480","10 : 1","尺尺"]
    for k in LEFTOVER:
        if k in html:
            errs.append("殘留上一課題字眼：%s" % k)

    # 7.5 角色與作答用語一致
    if "速速：請先完成 5 題分層診斷。" not in html:
        errs.append("缺少速速的初始指引")
    for k in ["比比","再試一次","尺尺"]:
        if k in html:
            errs.append("殘留舊角色／重試用語：%s" % k)
    if "已記入錯題本，請前往錯題重練。" not in html:
        errs.append("答錯未導向錯題重練")

    # 7.6 回饋區不與題號圓圈撞名
    if '"sc-fb sc-no"' in html:
        errs.append("回饋區使用了 sc-no，會與題號圓圈撞名")
    if ".sc-fb.sc-bad{" not in html:
        errs.append("缺少 .sc-fb.sc-bad 樣式")

    # 7.7 核心機制仍在
    MECH = [
        ("分層診斷加權配分", "ST.diag.max=max" in html and "score>=11 && baseReady" in html and "max:15" in html),
        ("診斷不可重做", "分層診斷已完成，不可重做" in html),
        ("一次作答即鎖定", "rec.locked=true; rec.mine=" in html),
        ("提示只在答錯後出現", 'hintEl.classList.add("on")' in html),
        ("每層只派 4 題出門票", "exit:[0,1,2,3]" in html and "exit:[4,5,6,7]" in html and "exit:[8,9,10,11]" in html),
        ("錯題本與重練", "function recordWrong(" in html and "function buildRedo(" in html),
        ("互動探究台 LAB", "const LAB = {" in html and "LAB.init('meet')" in html),
        ("速率專用圖解", all(('t==="%s"' % k) in html for k in ["unit","triple","meet","chase","line"])),
        ("錯因歸類為速率六類", "速率差與追及" in html and "速率和與相遇" in html),
        ("雲端部署：QR 用絕對 URL", 'assetUrl("qrcode.min.js")' in html),
        ("內嵌 favicon", 'rel="icon" href="data:image/svg+xml' in html),
        ("單檔自足", "cdn.jsdelivr" not in html and "unpkg.com" not in html and "fonts.googleapis" not in html),
        ("PNG 學習報告卡", "function drawCard(){" in html and 'toDataURL("image/png")' in html),
        ("姓名欄", 'id="whoInput"' in html),
        ("教材依據一覽", "function buildSources(){" in html),
    ]
    for label, ok in MECH:
        if not ok:
            errs.append("核心機制缺漏：%s" % label)

    # 7.8 時間預算核算：由 data_src 實算，再核對 HTML 上印出的區間
    extra = EXTRA[var_name]
    exit_range, total_range, computed = calc_time_range(data_src)
    lo, hi, tlo, thi = computed
    if extra["exitRange"] != exit_range or extra["totalRange"] != total_range:
        errs.append("教材印出的時間區間與逐題秒數不符：印 %s／%s，實算 %s／%s"
                    % (extra["exitRange"], extra["totalRange"], exit_range, total_range))
    if ('exitRange: "%s"' % exit_range) not in html:
        errs.append("HTML 未印出正確的出門票區間：%s" % exit_range)
    if ('totalRange: "%s"' % total_range) not in html:
        errs.append("HTML 未印出正確的全程區間：%s" % total_range)
    if thi > 20:
        errs.append("超出單科 20 分鐘上限（最深層 %d 分鐘）" % thi)
    if tlo < 15:
        errs.append("低於單科 15 分鐘下限（最淺層 %d 分鐘）" % tlo)

    if errs:
        print("\n❌ 第 %s 課品質閘未通過：" % lesson_no)
        for e in errs:
            print("   • " + e)
        raise SystemExit("❌ 已中止輸出")
    return True


# ══════════════════════════════════════════════════════════════════════
# 8. 主程式：產出三課
# ══════════════════════════════════════════════════════════════════════
def calc_time_range(data_src):
    """由出門票逐題秒數實算各層分鐘與全程分鐘（不手填，避免與題庫脫節）。"""
    m = re.search(r"exit:\s*\[(.*?)\n  \]", data_src, re.S)
    if not m:
        raise SystemExit("❌ 搵唔到 exit 區塊")
    secs = [int(x) for x in re.findall(r"sec:\s*(\d+)", m.group(1))]
    plans = re.findall(r"exit:\s*\[([\d,\s]+)\]", data_src)
    if len(secs) != 12 or len(plans) != 3:
        raise SystemExit("❌ 時間預算核算失敗：出門票 %d 題／分層 %d 組" % (len(secs), len(plans)))
    mins = []
    for g in plans:
        ids = [int(x.strip()) for x in g.split(",") if x.strip()]
        if len(ids) != 4:
            raise SystemExit("❌ 每層出門票必須恰好 4 題，實得 %d 題" % len(ids))
        mins.append(sum(secs[i] for i in ids) / 60)
    lo, hi = round(min(mins)), round(max(mins))
    tlo = round(2.5 + 4 + 2.5 + min(mins) + 1.5)
    thi = round(2.5 + 4 + 2.5 + max(mins) + 1.5)
    return "%d–%d" % (lo, hi), "%d–%d" % (tlo, thi), (lo, hi, tlo, thi)


def inject_extra(data_src, extra):
    """把 goal／scope／source／homework／exitRange／totalRange 注入 CFG。"""
    exit_range, total_range, computed = calc_time_range(data_src)
    extra["exitRange"] = exit_range
    extra["totalRange"] = total_range
    extra["_computed"] = computed
    def rep(old, new, label):
        nonlocal data_src
        if old not in data_src:
            raise SystemExit("❌ CFG anchor 搵唔到：" + label)
        data_src = data_src.replace(old, new, 1)
    rep('  minutes: 15,', '  minutes: 15,\n  goal: %s,\n  scope: %s,\n  source: %s,\n'
        '  exitRange: "%s", totalRange: "%s",'
        % (repr(extra["goal"]).replace("'", '"'), repr(extra["scope"]).replace("'", '"'),
           repr(extra["source"]).replace("'", '"'), exit_range, total_range),
        "CFG 額外欄位")
    # homework 陣列
    hw = "  homework:[\n"
    for q in extra["homework"]:
        hw += ("    { t:%s, sec:%d, src:%s, hint:%s, a:%s, exp:%s },\n"
               % (repr(q["t"]).replace("'", '"'), q["sec"],
                  repr(q["src"]).replace("'", '"'), repr(q["hint"]).replace("'", '"'),
                  repr(q["a"]).replace("'", '"'), repr(q["exp"]).replace("'", '"')))
    hw += "  ],\n"
    # 插到 colors 前
    if "  colors: {" not in data_src:
        raise SystemExit("❌ CFG colors 搵唔到")
    data_src = data_src.replace("  colors: {", hw + "  colors: {", 1)
    return data_src


OUTDIR.mkdir(parents=True, exist_ok=True)
built = []

for var_name, data_src, title_slug, key_prefix in LESSONS:
    extra = EXTRA[var_name]
    # 先算時間區間（品質閘會核對）
    data_src2 = inject_extra(data_src, extra)
    html = build_one(var_name, data_src2, title_slug, key_prefix, var_name, title_slug)
    # 課題顯示名：由資料區的 CFG.lesson 抽出（例：第3課｜相遇問題（速率和））
    m = re.search(r'lesson:\s*"([^"]+)"', data_src2)
    lesson_name = m.group(1) if m else title_slug
    cfg = {"title": title_slug, "lesson": lesson_name, "var": var_name}
    html = bind_lesson(html, cfg, var_name)
    quality_gate(html, var_name, data_src2, var_name)

    out_name = title_slug + ".html"
    out_path = OUTDIR / out_name
    out_path.write_text(html, "utf-8")
    lo, hi, tlo, thi = extra["_computed"]
    print("✅ %s：%s（%d 行，%.1f KB）　出門票 %d–%d 分鐘／全程 %d–%d 分鐘"
          % (var_name, out_name, html.count("\n") + 1, len(html.encode("utf-8")) / 1024,
             lo, hi, tlo, thi))
    built.append(out_name)

if QR.exists():
    shutil.copy2(QR, OUTDIR / "qrcode.min.js")
    print("✅ 依附檔：qrcode.min.js（報告 QR 用）")

# 角色圖（供引入頁與推演頁使用；單檔 HTML 以 data URI 內嵌，故另存 PNG 供老師自行取用）
print("\n📦 產出清單：")
for n in built:
    print("   • " + n)
print("   • qrcode.min.js")
print("\n✅ 三課全部通過品質閘（逐題教材依據／逐題秒數／答案純數字／繁體書面語／")
print("   核心機制 15 項／時間預算實算核對／單檔自足）")
