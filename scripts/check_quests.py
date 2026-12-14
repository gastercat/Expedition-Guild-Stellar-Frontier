#!/usr/bin/env python3
"""檢查 FTB Quests 的任務檔（config/ftbquests/quests/）。

結構檢查，所有章節都跑：
- ID 定義不可重複（chapters/*.snbt 與 data.snbt）。
- ID 開頭不可是 8–F：FTB Quests 用 Long.parseLong(s, 16) 讀 ID，超出 signed long
  的 ID 每次啟動都會被換成隨機 ID 並寫回檔案，玩家進度跟著不見。
- 每個 GameStage 只能由一個任務發放（`gamestage add @s <stage>`）。
- 依賴必須指向存在的 quest。
- 依賴不可指向 `can_repeat: true` 的 quest：領完獎勵就重置成未完成，後面的任務會跟著
  鎖回去（2026-12-15 遊戲內發現，失竊軍械的打造單）。改成依賴它前面的一次性任務。
- 不可用 Item Filters 的過濾器（`itemfilters:`）：FTB Quests 2001.4.22 不認得，任務永遠不會完成。

玩家看得到才有意義的檢查，跳過 HIDDEN_CHAPTERS：
- 每個 command reward 都要有 `elevate_perms: true`，非 OP 玩家才執行得了。
- 版面：節點不可重疊，依賴連線不可穿過其他節點（看起來會像連到它）。

解析方式沿用檔案的固定排版（tab 縮排，quest 之間以 `\\n\\t}, {` 分隔），
FTB Quests 存檔時也會寫成同樣的格式，見 .claude/skills/quest/SKILL.md 第 3 步。
"""

from pathlib import Path
import math
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
QUESTS = ROOT / "config" / "ftbquests" / "quests"
CHAPTERS = QUESTS / "chapters"

# 隱藏的預告章節（Ch7–11，Ch6 於 2026-12-12 開放），內容是占位。重新開放前從這裡拿掉，
# 補上 elevate_perms 並整理版面。
HIDDEN_CHAPTERS = {"7", "8", "9", "10", "11"}

# 節點大小是 1：中心距離小於 NODE_GAP 就會碰在一起。有 `size` 的節點照兩個節點的
# 平均大小等比例放大或縮小（公會設施的版面用到，2026-12-12）。
NODE_GAP = 1.15
# 連線離其他節點中心小於 LINE_CLEAR（乘上那個節點的 size），看起來就像也連到那個節點。
# 寫了 `hide_dependency_lines: true` 的任務不畫連到它的線，不檢查。
LINE_CLEAR = 0.55

ID_DEF_RE = re.compile(r'^\s*id: "([0-9A-F]{16})"', re.M)
ANY_ID_RE = re.compile(r'"([0-9A-F]{16})"')
STAGE_RE = re.compile(r"gamestage add @s ([a-z0-9_.]+)")


def parse_quests(text):
    """回傳 {quest_id: {title, x, y, deps}}，只看 quests: [ 之後的頂層 quest。"""
    if "quests: [" not in text:
        return {}
    body = text[text.index("quests: ["):]
    quests = {}
    for block in re.split(r"\n\t\}, \{", body):
        qid = re.search(r'\n\t\tid: "([0-9A-F]{16})"', block)
        if not qid:
            continue
        title = re.search(r'\n\t\ttitle: "(.*)"', block)
        x = re.search(r"\n\t\tx: (-?[0-9.]+)d", block)
        y = re.search(r"\n\t\ty: (-?[0-9.]+)d", block)
        deps = re.search(r"\n\t\tdependencies: \[(.*?)\]", block, re.S)
        size = re.search(r"\n\t\tsize: (-?[0-9.]+)d", block)
        quests[qid.group(1)] = {
            "title": title.group(1) if title else qid.group(1),
            "x": float(x.group(1)) if x else 0.0,
            "y": float(y.group(1)) if y else 0.0,
            "deps": re.findall(r'"([0-9A-F]{16})"', deps.group(1)) if deps else [],
            "size": float(size.group(1)) if size else 1.0,
            "repeat": "\n\t\tcan_repeat: true" in block,
            "hide_lines": "\n\t\thide_dependency_lines: true" in block,
        }
    return quests


def seg_dist(p, a, b):
    """點 p 到線段 ab 的距離；垂足落在端點外時回傳 inf（端點本身就是連線的兩頭）。"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    if length2 == 0:
        return math.inf
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2
    if t <= 0 or t >= 1:
        return math.inf
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def check_layout(name, quests):
    errors = []
    ids = list(quests)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            qa, qb = quests[a], quests[b]
            d = math.hypot(qa["x"] - qb["x"], qa["y"] - qb["y"])
            if d < NODE_GAP * (qa["size"] + qb["size"]) / 2:
                errors.append(
                    f"{name}: 節點重疊（距離 {d:.2f}）：{qa['title']} ({qa['x']}, {qa['y']}) / "
                    f"{qb['title']} ({qb['x']}, {qb['y']})"
                )
    for cid, child in quests.items():
        if child["hide_lines"]:
            continue
        for pid in child["deps"]:
            parent = quests.get(pid)
            if parent is None:
                continue  # 跨章節依賴，不畫線
            for oid, other in quests.items():
                if oid in (cid, pid):
                    continue
                d = seg_dist((other["x"], other["y"]), (parent["x"], parent["y"]), (child["x"], child["y"]))
                if d < LINE_CLEAR * other["size"]:
                    errors.append(
                        f"{name}: 連線 {parent['title']} → {child['title']} 穿過 "
                        f"{other['title']} ({other['x']}, {other['y']})，距離 {d:.2f}"
                    )
    return errors


def check_elevate_perms(name, text):
    errors = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.match(r'\s*command: "', line):
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if nxt != "elevate_perms: true":
                errors.append(f"{name}:{i + 1}: command reward 缺少 elevate_perms: true")
    return errors


def main():
    errors = []
    texts = {p.stem: p.read_text(encoding="utf-8") for p in sorted(CHAPTERS.glob("*.snbt"))}

    id_sources = list(texts.values()) + [(QUESTS / "data.snbt").read_text(encoding="utf-8")]
    seen = set()
    for text in id_sources:
        for qid in ID_DEF_RE.findall(text):
            if qid in seen:
                errors.append(f"ID 重複定義：{qid}")
            seen.add(qid)

    for p in sorted(QUESTS.rglob("*.snbt")):
        for qid in sorted(set(ANY_ID_RE.findall(p.read_text(encoding="utf-8")))):
            if qid[0] in "89ABCDEF":
                errors.append(
                    f"{p.relative_to(QUESTS)}: ID {qid} 開頭是 8–F，超出 signed long。"
                    "FTB Quests 會在啟動時把它換成隨機 ID，請改成開頭 0–7 的 ID"
                )

    stage_owner = {}
    for name, text in texts.items():
        for stage in STAGE_RE.findall(text):
            if stage in stage_owner:
                errors.append(f"GameStage {stage} 被多個任務發放（{stage_owner[stage]}.snbt、{name}.snbt）")
            stage_owner.setdefault(stage, name)

    for name, text in texts.items():
        for i, line in enumerate(text.splitlines(), 1):
            if '"itemfilters:' in line:
                errors.append(f"{name}.snbt:{i}: FTB Quests 不認得 Item Filters 的過濾器，改法見 VERIFIED_FORMATS.md")

    all_quests = {}
    for name, text in texts.items():
        all_quests.update(parse_quests(text))
    for name, text in texts.items():
        for qid, q in parse_quests(text).items():
            for dep in q["deps"]:
                if dep not in all_quests:
                    errors.append(f"{name}.snbt: {q['title']} 依賴不存在的 quest {dep}")
                elif all_quests[dep]["repeat"]:
                    errors.append(
                        f"{name}.snbt: {q['title']} 依賴可重複的任務「{all_quests[dep]['title']}」({dep})，"
                        "它領完就重置，這個任務會跟著鎖回去"
                    )

    for name, text in texts.items():
        if name in HIDDEN_CHAPTERS:
            continue
        errors += check_elevate_perms(f"{name}.snbt", text)
        errors += check_layout(f"{name}.snbt", parse_quests(text))

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        print(f"FAIL: 任務檢查發現 {len(errors)} 個問題")
        return 1
    print(f"PASS: {len(texts)} 個章節、{len(all_quests)} 個任務檢查通過")
    return 0


if __name__ == "__main__":
    sys.exit(main())
