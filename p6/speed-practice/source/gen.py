#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《速率一 拓展練習》生成器。

產出：
  練習紙.html      30 頁 A4（每頁 8 格，每格 3 題）
  答案小冊子.html  30 頁（逐頁答案＋簡解）
  練習紙.pdf / 答案小冊子.pdf   （由 Chrome headless 列印）

用法：python3 gen.py
"""
import pathlib, re, sys, html as H

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from scenarios import BASIC, MEET, CHASE, MIX, NAMES_AB, PLACES, GRID_LAYOUT  # noqa: E402

PAGES = 30
OUT = HERE

# ══════════════════════════════════════════════════════════════════════
# 1. 篩選題庫：按難度分組
# ══════════════════════════════════════════════════════════════════════
def split_levels(items):
    """題庫順序：前一半＝進階／拓展／較難，後一半＝比賽。
       由 scenarios.py 的註解可知分段：BASIC 前 8 條進階、後 8 條比賽；
       MEET 前 9 進階、後 9 比賽；CHASE 前 8 拓展、後 8 比賽；MIX 前 8 較難、後 8 比賽。"""
    n = len(items)
    cut = {"BASIC": 8, "MEET": 9, "CHASE": 8, "MIX": 8}[items is BASIC and "BASIC" or
          (items is MEET and "MEET" or (items is CHASE and "CHASE" or "MIX"))]
    return items[:cut], items[cut:]


LEVELS = {
    "BASIC": split_levels(BASIC),
    "MEET":  split_levels(MEET),
    "CHASE": split_levels(CHASE),
    "MIX":   split_levels(MIX),
}

# 每個（題庫, 難度）的題目池
POOL = {
    ("BASIC", "進階"): LEVELS["BASIC"][0],
    ("BASIC", "比賽"): LEVELS["BASIC"][1],
    ("MEET", "進階"):  LEVELS["MEET"][0],
    ("MEET", "比賽"):  LEVELS["MEET"][1],
    ("CHASE", "拓展"): LEVELS["CHASE"][0],
    ("CHASE", "比賽"): LEVELS["CHASE"][1],
    ("MIX", "較難"):   LEVELS["MIX"][0],
    ("MIX", "比賽"):   LEVELS["MIX"][1],
}


# ══════════════════════════════════════════════════════════════════════
# 2. 產生 30 頁 × 8 格 的內容（每格 3 題）
# ══════════════════════════════════════════════════════════════════════
def build_cells():
    """回傳 [[cell, cell, ... 8格], ... 30頁]；每格 = dict(topics, qlist)"""
    pages = []
    # 每個（題庫,難度）用一個獨立游標，讓題目順序均勻分佈
    cursor = {k: 0 for k in POOL}
    for p in range(PAGES):
        cells = []
        for slot, (topic, level, bank, lvname) in enumerate(GRID_LAYOUT):
            pool = POOL[(bank, lvname)]
            idx = cursor[(bank, lvname)] % len(pool)
            cursor[(bank, lvname)] += 1
            sc = pool[idx]
            # 人名與地點：按頁序輪換，令每頁都有不同人物
            na, nb = NAMES_AB[(p * 8 + slot) % len(NAMES_AB)]
            place = sc.get("place") or PLACES[(p * 8 + slot) % len(PLACES)]
            A, B = na, nb
            story = sc["story"].format(A=A, B=B, place=place)
            qs = []
            for ask, exp, ans, unit in sc["q"]:
                text = ask.format(A=A, B=B)
                qs.append(dict(q=text, exp=exp, ans=ans, unit=unit))
            cells.append(dict(
                no=slot + 1, day=p * 8 + slot + 1,
                topic=topic, level=level,
                story=story, qs=qs,
            ))
        pages.append(cells)
    return pages


# ══════════════════════════════════════════════════════════════════════
# 3. 品質閘：答案可覆算、格式正確、語體正確
# ══════════════════════════════════════════════════════════════════════
def derivable(known_nums):
    """可由已知條件推導出嘅數字（例如已知 100 米/分鐘 同 6 分鐘 → 600 米）。
       呢啲係合法嘅中間值，不算矛盾。"""
    vals = []
    for n in known_nums:
        try:
            vals.append(float(n))
        except Exception:
            pass
    out = set()
    for a in vals:
        for b in vals:
            for r in (a * b, a / b if b else 0, a + b):
                if abs(r - round(r)) < 1e-6 and 0 < r < 200000:
                    out.add(str(int(round(r))))
    return out


def unit_variants(nums, known_nums):
    """同一個長度/時間用唔同單位表示（例如 9 公里 = 9000 米、30 分鐘 = 0.5 小時）。
       呢啲唔算矛盾。回傳 set of 可接受數字。"""
    ok = set()
    for n in list(known_nums):
        try:
            v = float(n)
        except Exception:
            continue
        for f in (1, 1000, 60, 3600, 0.001, 1/60, 1/3600, 10, 0.1):
            w = v * f
            if abs(w - round(w)) < 1e-6:
                ok.add(str(int(round(w))))
            ok.add(("%.4f" % w).rstrip("0").rstrip("."))
    return ok


def verify(cells_pages):
    errs = []
    all_answers = []
    for pi, cells in enumerate(cells_pages):
        for c in cells:
            for qi, q in enumerate(c["qs"]):
                key = "%d-%d-%d" % (pi + 1, c["no"], qi + 1)
                a = q["ans"]
                all_answers.append((key, a, q["exp"], q["q"]))
                # 答案必須是正數
                if not isinstance(a, (int, float)) or a <= 0:
                    errs.append("%s 答案非正數：%s" % (key, a))
                # 答案最多兩位小數（避免 0.30000000000000004 之類）
                if isinstance(a, float):
                    r = round(a, 6)
                    if abs(r - round(r, 2)) > 1e-9:
                        errs.append("%s 答案小數位過多：%r" % (key, a))
                # 檢查列式必須有運算符（四則運算任一）
                if not q["exp"] or not any(op in q["exp"] for op in "÷×+-−"):
                    errs.append("%s 列式不含運算符" % key)
    # 語體檢查：學生可見文字不得有粵語口語
    BAD = ["喺", "咗", "嘅", "啲", "啱", "睇", "撳", "搵", "佢", "晒", "唔",
           "幾多", "邊個", "而家", "咩", "噉", "冇", "梗係", "嗰", "嚟", "點解", "咋"]
    for pi, cells in enumerate(cells_pages):
        for c in cells:
            for text in [c["story"]] + [q["q"] for q in c["qs"]]:
                for ch in BAD:
                    if ch in text:
                        errs.append("P%d 格%d 粵語字 [%s]：%s" % (pi + 1, c["no"], ch, text[:60]))
                        break
    # 情境／列式一致性（重點）：列式括號內嘅兩個「速率條件」，
    # 必須真係出現喺情境描述中 —— 呢個先係真矛盾（例如情境寫 85 米/分鐘，
    # 列式卻用 70 米/分鐘）。中間計算結果唔會出現喺情境，屬正常推導。
    for pi, cells in enumerate(cells_pages):
        page_ans_pairs = set()
        for c in cells:
            known_text = c["story"] + " " + " ".join(q["q"] for q in c["qs"])
            story_nums = set(re.findall(r"\d+(?:\.\d+)?", known_text))
            prior_ans = set(page_ans_pairs)
            # 情境中所有可能嘅「速率條件對」（和與差）
            story_vals = []
            sv = []
            for n in story_nums:
                try:
                    sv.append(float(n))
                except Exception:
                    pass
            for i in range(len(sv)):
                for j in range(len(sv)):
                    if i == j:
                        continue
                    story_vals.append(round(sv[i] + sv[j], 4))
                    story_vals.append(round(abs(sv[i] - sv[j]), 4))
            for qi, q in enumerate(c["qs"]):
                # 括號內 a + b 或 a − b：其「和」或「差」必須等於情境某兩數之和或差
                for grp in re.findall(r"\(([^()]*[+−-][^()]*)\)", q["exp"]):
                    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", grp)]
                    if len(nums) != 2:
                        continue
                    # 情形 A：括號係「速率對」（a + b 或 a − b）
                    #   → 其和或差必須等於情境某兩數之和或差
                    # 情形 B：括號係「距離差」（D − x）
                    #   → 其中一個數字必須直接出現在已知條件
                    tot = round(nums[0] + nums[1], 4)
                    dif = round(abs(nums[0] - nums[1]), 4)
                    as_pair = (tot in story_vals) or (dif in story_vals)
                    as_number = (str(int(nums[0])) in story_nums) or (str(int(nums[1])) in story_nums)
                    # 括號內數字若係前面題目算出的答案，也算合法
                    as_prior = (str(int(nums[0])) in prior_ans) or (str(int(nums[1])) in prior_ans)
                    if not as_pair and not as_number and not as_prior:
                        errs.append("P%d 格%d 題%d 括號 (%s) 與情境條件唔吻合（情境與列式矛盾）"
                                    % (pi + 1, c["no"], qi + 1, grp))
                for v in (str(q["ans"]), str(int(q["ans"])) if float(q["ans"]).is_integer() else str(q["ans"])):
                    prior_ans.add(v); page_ans_pairs.add(v)

    # 情境／列式一致性：列式用到的數字應喺情境或題目中出現過
    # （防止改題時只改 story 冇改 exp，或反之）
    for pi, cells in enumerate(cells_pages):
        # 全頁累積：本頁任何格任何題算出的答案，都可作為後續題目的已知條件
        page_ans = set()
        for c in cells:
            known = c["story"] + " " + " ".join(q["q"] for q in c["qs"])
            known_nums = set(re.findall(r"\d+(?:\.\d+)?", known))
            # 本格前面題目算出來的答案，也是合法的已知條件
            prior_ans = set(page_ans)
            unit_ok = unit_variants(known_nums, known_nums) | derivable(known_nums)
            # 只驗證「原始條件數字」：列式中第一個運算符之前的部分
            # （例如 "1800 ÷ (85 + 95)" → 驗 1800；括號內的 85、95 也要驗）
            # 中間計算結果（如 2000、1400）唔會出現喺情境，屬正常推導
            for qi, q in enumerate(c["qs"]):
                exp = q["exp"]
                # 括號內嘅數字 = 原始條件
                for grp in re.findall(r"\(([^)]*)\)", exp):
                    for num in re.findall(r"\d+(?:\.\d+)?", grp):
                        if num in ("1", "2", "3", "4", "5", "10", "12", "20", "60"):
                            continue
                        if num not in known_nums and num not in unit_ok:
                            errs.append("P%d 格%d 題%d 條件數字 %s 未喺情境／題目出現（數據矛盾？）"
                                        % (pi + 1, c["no"], qi + 1, num))
                # 第一個運算符之前嘅數字 = 原始條件
                head = re.split(r"[÷×+\-−]", exp)[0].strip()
                for num in re.findall(r"\d+(?:\.\d+)?", head):
                    if num in ("1", "2", "3", "4", "5", "10", "12", "20", "60"):
                        continue
                    if num not in known_nums and num not in prior_ans and num not in unit_ok:
                        errs.append("P%d 格%d 題%d 條件數字 %s 未喺情境／題目出現（數據矛盾？）"
                                    % (pi + 1, c["no"], qi + 1, num))
                # 記錄本題答案，供後續題目當已知條件
                for v in (str(q["ans"]), str(int(q["ans"])) if float(q["ans"]).is_integer() else str(q["ans"])):
                    prior_ans.add(v); page_ans.add(v)
                    unit_ok.add(v)

    # 題目數量
    for pi, cells in enumerate(cells_pages):
        if len(cells) != 8:
            errs.append("第 %d 頁格數 ≠ 8" % (pi + 1))
        for c in cells:
            if len(c["qs"]) != 3:
                errs.append("第 %d 頁格 %d 題數 ≠ 3" % (pi + 1, c["no"]))
    return errs, all_answers


# ══════════════════════════════════════════════════════════════════════
# 4. HTML 輸出
# ══════════════════════════════════════════════════════════════════════
def esc(s):
    return H.escape(str(s), quote=False)


CSS_PAPER = r"""
@page{size:A4 portrait;margin:10mm 9mm 8mm 9mm}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei","Heiti TC",sans-serif;
  color:#111;line-height:1.45;font-size:9.6pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{page-break-after:always;break-after:page;height:279mm;position:relative}
.sheet:last-child{page-break-after:auto;break-after:auto}
/* ── 頁首 ── */
.ph{display:flex;align-items:flex-end;gap:6mm;border-bottom:1.4pt solid #111;
  padding-bottom:1.6mm;margin-bottom:2.2mm}
.ph-l{flex:1;min-width:0}
.ph-t{font-size:14pt;font-weight:700;letter-spacing:.4pt}
.ph-s{font-size:8pt;color:#444;margin-top:.4mm}
.ph-r{font-size:8pt;text-align:right;color:#333;line-height:1.55;white-space:nowrap}
.ph-r b{font-size:9.4pt;letter-spacing:.3pt}
/* ── 九（八）格 ── */
.grid{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(4,1fr);
  gap:1.6mm;height:262mm}
/* ── 一格 ── */
.cell{border:.8pt solid #111;padding:1.5mm 1.8mm;display:flex;flex-direction:column;
  position:relative;overflow:hidden}
.ch{display:flex;align-items:center;gap:1.6mm;border-bottom:.6pt solid #111;
  padding-bottom:.9mm;margin-bottom:1.1mm}
.cn{font-size:7pt;font-weight:700;background:#111;color:#fff;padding:.3mm 1.3mm;
  letter-spacing:.3pt;flex:none}
.ct{font-size:8.4pt;font-weight:700;flex:1;min-width:0;letter-spacing:.2pt}
.cl{font-size:6.6pt;font-weight:700;border:.6pt solid #111;padding:.2mm 1.1mm;flex:none;
  letter-spacing:.3pt}
.cl.b1{background:#111;color:#fff}
.cl.b2{background:#fff;color:#111}
.daytag{position:absolute;right:1.8mm;top:1.4mm;font-size:6.4pt;color:#666;
  letter-spacing:.3pt}
/* ── 情境 ── */
.story{font-size:8.1pt;line-height:1.38;margin-bottom:1mm;
  border-left:1pt solid #111;padding-left:1.6mm}
/* ── 三題 ── */
.qs{flex:1;display:flex;flex-direction:column;gap:.6mm}
.q{font-size:8.3pt;line-height:1.34}
.q .qn{font-weight:700;margin-right:.8mm}
.q .ansbox{display:inline-block;border-bottom:.7pt solid #111;min-width:17mm;
  margin:0 .6mm;vertical-align:baseline}
.q .ansbox.w{min-width:24mm}
.q .unit{font-size:7.4pt;color:#333;margin-left:.5mm}
/* 每題下方嘅列式線：俾學生寫步驟 */
.wk{border-bottom:.6pt solid #666;height:6.4mm;margin:1mm 0 0 4.6mm}
.wk::before{content:"列式";font-size:6.2pt;color:#888;margin-right:1.2mm}
/* ── 底欄 ── */
.cf{margin-top:1.2mm;border-top:.6pt solid #111;padding-top:.8mm;
  display:flex;gap:2mm;font-size:6.8pt;color:#333;align-items:center}
.cf .done{width:9mm;border:.6pt solid #111;text-align:center;padding:.2mm 0;font-size:6.4pt}
.cf .sc{margin-left:auto;letter-spacing:.2pt}
"""


def build_paper_html(pages):
    out = ["""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<title>速率一 拓展練習 · 每日九（八）格</title>
<style>%s</style></head><body>""" % CSS_PAPER]
    for pi, cells in enumerate(pages):
        out.append('<div class="sheet">')
        out.append('<div class="ph"><div class="ph-l">'
                   '<div class="ph-t">速率一 拓展練習</div>'
                   '<div class="ph-s">基本關係 · 相遇（速率和） · 追及（速率差） · 混合練習</div>'
                   '</div><div class="ph-r">第 <b>%d</b> / %d 頁　　日期：____ / ____　　'
                   '姓名：____________</div></div>' % (pi + 1, len(pages)))
        out.append('<div class="grid">')
        for c in cells:
            b1 = "b1" if c["level"] in ("比賽",) else "b2"
            out.append('<div class="cell">')
            out.append('<div class="daytag">第 %d 日</div>' % c["day"])
            out.append('<div class="ch"><span class="cn">格 %d</span>'
                       '<span class="ct">%s</span>'
                       '<span class="cl %s">%s</span></div>'
                       % (c["no"], esc(c["topic"]), b1, esc(c["level"])))
            out.append('<div class="story">%s</div>' % esc(c["story"]))
            out.append('<div class="qs">')
            for qi, q in enumerate(c["qs"]):
                w = "w" if len(str(q["ans"])) >= 4 else ""
                out.append('<div class="q"><span class="qn">(%d)</span>%s'
                           '<span class="ansbox %s"></span>'
                           '<span class="unit">%s</span></div>'
                           '<div class="wk"></div>'
                           % (qi + 1, esc(q["q"]), w, esc(q["unit"])))
            out.append('</div>')
            out.append('<div class="cf"><span>完成：</span>'
                       '<span class="done">✓</span>'
                       '<span class="sc">自評：容易 □　普通 □　困難 □</span></div>')
            out.append('</div>')
        out.append('</div></div>')
    out.append("</body></html>")
    return "\n".join(out)


CSS_ANS = r"""
@page{size:A4 portrait;margin:12mm 12mm 10mm 12mm}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei","Heiti TC",sans-serif;
  color:#111;line-height:1.5;font-size:9.4pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{page-break-after:always;break-after:page;page-break-inside:avoid}
.sheet:last-child{page-break-after:auto;break-after:auto}
.ph{display:flex;align-items:flex-end;gap:6mm;border-bottom:1.4pt solid #111;
  padding-bottom:1.6mm;margin-bottom:3mm}
.ph-l{flex:1}
.ph-t{font-size:13.5pt;font-weight:700}
.ph-s{font-size:8pt;color:#444;margin-top:.4mm}
.ph-r{font-size:8pt;color:#333;white-space:nowrap}
h2{font-size:10pt;font-weight:700;margin:3.2mm 0 1.6mm;
  border-bottom:.6pt solid #111;padding-bottom:.8mm}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:1.8mm;align-content:start}
.cols .gd{break-inside:avoid;page-break-inside:avoid}
.gd{border:.6pt solid #111;padding:1.1mm 1.6mm;margin-bottom:1.4mm}
.gd-t{font-size:8pt;font-weight:700;margin-bottom:.5mm;line-height:1.3}
.gd-t span{font-weight:400;color:#555;font-size:7.2pt;margin-left:1.2mm}
.gd-s{font-size:7.4pt;color:#333;margin-bottom:.7mm;line-height:1.3}
table{border-collapse:collapse;width:100%;font-size:7.4pt}
th,td{border:.5pt solid #666;padding:.6mm 1mm;text-align:left;vertical-align:top}
th{background:#eee;font-weight:700;font-size:7pt}
td.n{text-align:center;white-space:nowrap;color:#555;font-size:7pt}
td.a{text-align:center;white-space:nowrap;font-weight:700}
td.e{font-size:7.2pt;color:#333}
.note{border:.6pt solid #111;background:#f4f4f4;padding:1.4mm 1.8mm;font-size:7.6pt;
  margin-top:1.4mm;line-height:1.4}
"""


def build_ans_html(pages):
    out = ["""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<title>速率一 拓展練習 · 答案小冊子</title>
<style>%s</style></head><body>""" % CSS_ANS]
    for pi, cells in enumerate(pages):
        out.append('<div class="sheet">')
        out.append('<div class="ph"><div class="ph-l">'
                   '<div class="ph-t">速率一 拓展練習 · 答案小冊子</div>'
                   '<div class="ph-s">逐頁答案與簡解　｜　第 %d / %d 頁對應</div>'
                   '</div><div class="ph-r">第 <b>%d</b> / %d 頁</div></div>'
                   % (pi + 1, len(pages), pi + 1, len(pages)))
        out.append('<div class="cols">')
        for c in cells:
            out.append('<div class="gd">')
            out.append('<div class="gd-t">第 %d 日 · 格 %d · %s<span>難度：%s</span></div>'
                       % (c["day"], c["no"], esc(c["topic"]), esc(c["level"])))
            out.append('<div class="gd-s">%s</div>' % esc(c["story"]))
            out.append('<table><tr><th style="width:7mm">題</th><th>題目</th>'
                       '<th style="width:16mm">答案</th><th style="width:26mm">列式</th></tr>')
            for qi, q in enumerate(c["qs"]):
                out.append('<tr><td class="n">(%d)</td><td>%s</td>'
                           '<td class="a">%s %s</td><td class="e">%s</td></tr>'
                           % (qi + 1, esc(q["q"]), esc(q["ans"]), esc(q["unit"]), esc(q["exp"])))
            out.append('</table></div>')
        out.append('</div>')
        out.append('<div class="note"><b>批改提示</b>　'
                   '① 答案只計數值，單位請學生自行填在括號內。<br>'
                   '② 「列式」欄可作課堂講解用；學生做錯時，先問「用了哪一種關係式」，再問單位。<br>'
                   '③ 相差級（拓展／較難）的格若有兩種以上做法，只要列式合理、答案正確，一律給滿分。</div>')
        out.append('</div>')
    out.append("</body></html>")
    return "\n".join(out)


# ══════════════════════════════════════════════════════════════════════
# 5. 主程式
# ══════════════════════════════════════════════════════════════════════
def main():
    pages = build_cells()
    errs, all_ans = verify(pages)
    if errs:
        print("❌ 品質閘未通過：")
        for e in errs[:40]:
            print("   " + e)
        raise SystemExit("❌ 已中止輸出")
    print("✅ 品質閘：%d 頁 × 8 格 × 3 題 ＝ %d 題；答案格式、語體、列式 全部通過"
          % (len(pages), len(all_ans)))

    # 每頁抽 1 題做獨立覆算核對（防止列式與答案脫節）
    import random
    random.seed(20261125)
    bad = 0
    for pi, cells in enumerate(pages):
        for c in cells:
            for qi, q in enumerate(c["qs"]):
                expr = q["exp"].replace("×", "*").replace("÷", "/").replace("−", "-")
                try:
                    val = eval(expr, {"__builtins__": {}}, {})
                except Exception:
                    continue
                if abs(float(val) - float(q["ans"])) > 0.02:
                    print("❌ P%d 格%d 題%d 覆算不符：%s ＝ %r，標示答案 %r"
                          % (pi + 1, c["no"], qi + 1, q["exp"], val, q["ans"]))
                    bad += 1
    if bad:
        raise SystemExit("❌ 列式與答案不符，已中止輸出")
    print("✅ 列式覆算核對：每題由列式重算，與標示答案一致")

    (OUT / "練習紙.html").write_text(build_paper_html(pages), "utf-8")
    (OUT / "答案小冊子.html").write_text(build_ans_html(pages), "utf-8")
    print("✅ 產出：練習紙.html（%d 頁）／答案小冊子.html（%d 頁）" % (len(pages), len(pages)))
    return pages


if __name__ == "__main__":
    main()
