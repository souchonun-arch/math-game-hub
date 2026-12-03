#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""部署前加工：為列印用的 HTML 加上螢幕預覽樣式、工具列、favicon
（本地原始檔保持純列印用途，不帶這些 Web 專用元素）

用法：cd p6/speed-practice && python3 source/webify.py
"""
import pathlib
import re

TOOLBAR_CSS = """
/* ===== 螢幕專用：A4 預覽 + 工具列（列印時完全隱藏） ===== */
@media screen{
  html{background:#E8E5DC}
  body{background:#E8E5DC;padding:64px 12px 40px}
  .sheet{background:#fff;width:210mm;margin:0 auto 14px;height:297mm;
    box-shadow:0 2px 10px rgba(0,0,0,.16);border-radius:2px;
    padding:10mm 9mm 8mm 9mm;box-sizing:border-box}
}
#printBar{position:fixed;top:0;left:0;right:0;z-index:999;display:none;
  background:#25243A;color:#FFFDF6;padding:9px 14px;gap:10px;
  align-items:center;box-shadow:0 3px 10px rgba(0,0,0,.28);flex-wrap:wrap}
#printBar .pt{font-size:14px;font-weight:700;letter-spacing:.5px;margin-right:auto}
#printBar .pt small{display:block;font-size:11px;font-weight:400;opacity:.72;letter-spacing:0}
#printBar a,#printBar button{display:inline-flex;align-items:center;gap:6px;
  font:700 13.5px/1 "Noto Sans TC","PingFang TC",sans-serif;padding:9px 15px;
  border:2px solid #FFFDF6;background:rgba(255,253,246,.12);color:#FFFDF6;
  cursor:pointer;text-decoration:none;border-radius:2px;transition:.12s}
#printBar a:hover,#printBar button:hover{background:rgba(255,253,246,.26)}
#printBar .go{background:#F5B731;color:#3A2C05;border-color:#F5B731}
#printBar .go:hover{background:#FFC94D}
@media screen{#printBar{display:flex}}
@media print{#printBar{display:none!important}
  html,body{background:#fff;padding:0;margin:0}
  .sheet{box-shadow:none;border-radius:0;margin:0;padding:0}}
"""

FAVICON = (
    "<link rel=\"icon\" href=\"data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E"
    "%3Crect width='16' height='16' fill='%2325243A'/%3E"
    "%3Crect x='2' y='2' width='12' height='12' fill='%23FFFDF6'/%3E"
    "%3Crect x='4' y='4' width='3' height='3' fill='%232E5CA8'/%3E"
    "%3Crect x='9' y='4' width='3' height='3' fill='%23F5B731'/%3E"
    "%3Crect x='4' y='9' width='3' height='3' fill='%23F5B731'/%3E"
    "%3Crect x='9' y='9' width='3' height='3' fill='%232E5CA8'/%3E"
    "%3C/svg%3E\">"
)

TARGETS = [
    ("練習紙.html", "練習紙", "練習紙.pdf"),
    ("答案小冊子.html", "答案小冊子", "答案小冊子.pdf"),
]

for fname, label, pdf in TARGETS:
    p = pathlib.Path(fname)
    s = p.read_text("utf-8")
    if 'id="printBar"' in s:
        print("skipped（已加工）：" + fname)
        continue

    bar = (
        '<div id="printBar">'
        '<div class="pt">速率一 拓展練習　·　' + label +
        '<small>共 30 頁 A4　·　螢幕上可直接預覽，或按「列印」</small></div>'
        '<button class="go" onclick="window.print()">🖨️ 列印／另存 PDF</button>'
        '<a href="' + pdf + '" download>⬇️ 下載 PDF</a>'
        '<a href="./">← 返回目錄</a>'
        '</div>'
    )

    s = s.replace("</style></head><body>",
                  TOOLBAR_CSS + "</style></head><body>" + bar, 1)

    if 'rel="icon"' not in s:
        m = re.search(r"<title>[^<]*</title>", s)
        s = s[:m.end()] + "\n" + FAVICON + s[m.end():]

    p.write_text(s, "utf-8")
    print("✅ 已加工：" + fname)
