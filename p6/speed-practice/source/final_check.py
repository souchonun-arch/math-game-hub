#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""final_check.py — 速率拓展練習．終極邏輯審查

重點：直接掃「原始題庫」（scenarios.py），此時 {A}／{B} 佔位符仍在，
可以準確判斷「誰追誰、誰較快、誰在前」。

檢查規則
  R1  「X 追上 Y」→ Y 必須在前（否則不叫「追上」）
  R2  「X 追上 Y」→ X 必須較快（否則永遠追不上）
  R3  暫停類（停／休息／飲水／塞車／停車）必須寫明時長
  R4  答案必須為正數、最多兩位小數
  R5  列式必須含有運算符

例外（判定為合理並記錄）
  E1  在前者中途停下 → 被反超 → 事後「追回」合理
  E2  先出發型（某人先出發，位置由出發時間決定）
  E3  位置關係寫在題目內（「若改為同向而行，{B}在{A}前面」）
  E4  規則式暫停（「每騎 20 分鐘停 1 分鐘」）

用法：python3 final_check.py
輸出：final-check.md
"""
import sys
import pathlib
import re

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import scenarios as S   # noqa: E402

BANKS = [("BASIC", getattr(S, "BASIC", [])),
         ("MEET", getattr(S, "MEET", [])),
         ("CHASE", getattr(S, "CHASE", [])),
         ("MIX", getattr(S, "MIX", []))]

SPEED_RE = re.compile(r"\{([AB])\}每分鐘(?:行|游|騎|跑|走|划)?\s*([\d.]+)\s*米")
ORDER_RE = re.compile(r"\{([AB])\}在\{([AB])\}前面")
CHASE_RE = re.compile(r"\{([AB])\}.*?追上\{([AB])\}")
PAUSE_KW = ["停下來", "停下了", "停了", "休息", "飲水", "喝水", "塞車", "停車"]
OPS = "÷×+-−"


def parse_story(story):
    """回傳（{人: 速率}, 誰在前或 None）"""
    speeds = {}
    for who, v in SPEED_RE.findall(story):
        speeds[who] = float(v)
    ahead = None
    m = ORDER_RE.search(story)
    if m:
        ahead = m.group(1)
    return speeds, ahead


def paused_by(story, who):
    """情境中是否寫了「{who}…停下來／停車／休息／塞車」"""
    if who is None:
        return False
    for kw in PAUSE_KW:
        for m in re.finditer(re.escape(kw), story):
            if "{" + who + "}" in story[max(0, m.start() - 16):m.start()]:
                return True
    return False


def pause_duration_ok(story):
    """暫停類是否寫明時長"""
    return bool(
        re.search(r"(?:休息了?|停了|停車|塞車|飲了|喝了)[^。；]{0,10}?\d+\s*分鐘", story)
        or re.search(r"每(?:游|騎|跑|行|乘|坐)[^。；]{0,20}?(?:休息|停)\s*\d*\s*分鐘", story)
        or re.search(r"停了\s*\d+\s*分鐘", story)
    )


errs, notes, checks = [], [], 0

for bank, items in BANKS:
    for idx, sc in enumerate(items):
        story = sc["story"]
        speeds, ahead = parse_story(story)
        tag0 = "%s[%d]" % (bank, idx)

        for qi, (ask, exp, ans, unit) in enumerate(sc["q"]):
            tag = "%s 題%d" % (tag0, qi + 1)
            checks += 1

            # ── R1 / R2：追及方向與快慢 ──
            m = CHASE_RE.search(ask)
            if m and len(speeds) >= 2:
                chaser, chased = m.group(1), m.group(2)
                vs, vt = speeds.get(chaser), speeds.get(chased)
                flip = paused_by(story, ahead)

                if ahead == chaser:
                    (notes if flip else errs).append(
                        ("%s｜%s　（在前者中途停下被反超，事後追回 → 合理）" % (tag, bank)) if flip else
                        ("%s｜%s\n    情境：%s\n    題目：%s\n    ⛔ 追的人（%s）本身在前面 → 不可能「追上」"
                         % (tag, bank, story, ask, chaser)))
                elif ahead is None:
                    if re.search(r"\{" + chased + r"\}在\{" + chaser + r"\}前面", ask):
                        pass   # E3：位置寫在題目內
                    elif re.search(r"\{[AB]\}\}?先出發", story):
                        notes.append("%s｜%s　（先出發型，位置由出發時間決定）" % (tag, bank))
                    else:
                        errs.append("%s｜%s\n    情境未寫明誰在前：%s" % (tag, bank, story))

                if vs is not None and vt is not None and vs <= vt:
                    (notes if flip else errs).append(
                        ("%s｜%s　（停下者在後追回 → 合理）" % (tag, bank)) if flip else
                        ("%s｜%s\n    情境：%s\n    ⛔ 追的人 %s=%.0f 不快於 %s=%.0f → 永遠追不上"
                         % (tag, bank, story, chaser, vs, chased, vt)))

            # ── R3：暫停時長 ──
            if any(k in story for k in PAUSE_KW) and not pause_duration_ok(story):
                errs.append("%s｜%s\n    ⛔ 暫停類未寫明時長：%s" % (tag, bank, story))

            # ── R4：答案 ──
            if not isinstance(ans, (int, float)) or ans <= 0:
                errs.append("%s 答案非正：%r" % (tag, ans))
            if isinstance(ans, float) and abs(round(ans, 6) - round(ans, 2)) > 1e-9:
                errs.append("%s 小數位過多：%r" % (tag, ans))

            # ── R5：列式含運算符 ──
            if not exp or not any(op in exp for op in OPS):
                errs.append("%s 列式不含運算符：%s" % (tag, exp))

        # ── R6：同格三題不得重複（題目與列式完全相同） ──
        seen_q = {}
        for qi, (ask, exp, ans, unit) in enumerate(sc["q"]):
            key = (ask, exp)
            if key in seen_q:
                errs.append("%s｜%s 題%d 與題%d 完全重複：%s（%s）"
                            % (tag0, bank, seen_q[key] + 1, qi + 1, ask, exp))
            seen_q[key] = qi

        # ── R7：不得出現簡體字（常見混入字） ──
        SIMP = ["发", "点", "时", "间", "关", "开", "车", "马", "骑", "游", "从", "个",
                "们", "为", "应", "该", "这", "那", "过", "还", "进", "运", "动", "园",
                "书", "长", "学", "数", "计", "题", "问", "题", "速", "度"]
        whole = story + "".join(a for a, _, _, _ in sc["q"])
        # 只檢查「簡體常用字」而非所有同形字：用對照表
        # 只收「繁體一定不用」的字（排除 游/后/里 等兩岸同形或通用字）
        PAIRS = {"发": "發", "时": "時", "间": "間", "关": "關",
                 "开": "開", "车": "車", "马": "馬", "骑": "騎",
                 "从": "從", "个": "個", "为": "為", "应": "應", "该": "該",
                 "这": "這", "过": "過", "还": "還", "进": "進", "运": "運",
                 "动": "動", "园": "園", "长": "長", "学": "學",
                 "数": "數", "计": "計", "问": "問", "边": "邊", "员": "員",
                 "买": "買", "卖": "賣", "张": "張", "条": "條", "块": "塊",
                 "谓": "謂", "语": "語", "义": "義", "识": "識", "读": "讀",
                 "写": "寫", "认": "認", "说": "說", "话": "話", "课": "課"}
        for simp, trad in PAIRS.items():
            if simp in whole:
                errs.append("%s｜%s 出現簡體字「%s」（應為「%s」）：%s"
                            % (tag0, bank, simp, trad, whole[:80]))

L = ["# 終極邏輯審查（final_check）", "",
     "審查範圍：30 頁 × 8 格 × 3 題 ＝ 720 題", "",
     "掃描題數（原始題庫）：%d" % checks, "",
     "檢查規則：", "",
     "1. R1 追及題：被追的人必須在前",
     "2. R2 追及題：追的人必須較快",
     "3. R3 暫停類（停／休息／飲水／塞車）：必須寫明時長",
     "4. R4 答案為正數、最多兩位小數",
     "5. R5 列式必須含運算符",
     "", "---", ""]

if errs:
    L.append("## ❌ 發現 %d 個問題" % len(errs))
    L.append("")
    L.extend("- " + e.replace("\n", "\n  ") for e in errs)
else:
    L.append("## ✅ 全部通過（0 個問題）")

L.append("")
if notes:
    L.append("## ℹ️ 已確認合理（%d）" % len(notes))
    L.append("")
    L.extend("- " + n for n in notes)

pathlib.Path(__file__).parent.joinpath("final-check.md").write_text("\n".join(L), "utf-8")

print("\n".join(L[:4]))
print("規則檢查：R1 追及方向／R2 快慢／R3 暫停時長／R4 答案／R5 列式")
print("問題數：%d" % len(errs))
if errs:
    for e in errs[:6]:
        print("  ❌ " + e.replace("\n", " "))
    sys.exit(1)
