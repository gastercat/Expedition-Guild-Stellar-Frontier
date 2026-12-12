#!/usr/bin/env python3
"""產生戰利品殿堂（`config/ftbquests/quests/chapters/hall.snbt`）與它用到的方塊 tag。

戰利品殿堂是「公會設施」底下的支線章節。玩家在本部騰出一面牆，把打倒的 Boss
留下的頭像、頭骨擺出來。2026-12-12 跟 Project Maintainer 定案（設計見
`docs/design/backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md` §2.3）：

- 只收擺得出來的戰利品（方塊或實體）：FTB Quests 檢查不了展示框裡放了什麼。
- 擺過就算：擺好、看著它一秒就完成。之後要留著展示，還是挖起來拿去遺物鑑定所，
  玩家自己選（Naga、Lich 的頭像鑑定所也收，Boss 不會重生）。
- 先不發物品，只給職員評語。Project Maintainer 之後再評估要發什麼。
- 殿堂由玩家自己在本部蓋，任務只引導、不檢查位置。

頭像擺在地上和掛在牆上是不同的方塊，所以每件戰利品有自己的 tag
（`kubejs/data/egsf/tags/blocks/hall/*.json`），也由這個 script 產生。

這個檔案是唯一要手改的地方：改展示品、改文案都改下面的表，然後重跑：

    python3 scripts/build_hall.py

`--check` 只比對、不寫檔，產生的內容跟檔案對不上就 exit 1（CI 會跑）。
不要在遊戲裡用任務書編輯器改這一章，存檔後會被這個 script 蓋掉。

格式來源：
- `observation` task 見 `VERIFIED_FORMATS.md`「FTB Quests 看著方塊」。這裡另外用到
  `BLOCK_TAG`（序號 1）與 `ENTITY_TYPE`（序號 5），同一個 jar 的
  `ObservationTask$ObserveType`；tag 的 `to_observe` 由 `ObservationTask#asTagRL`
  讀，開頭有沒有 `#` 都可以。
- checkmark task 照 `scripts/build_codex.py`。

任務 ID 是照產生順序編的。新的展示品一律加在最後面，不要插在中間，
否則後面的 ID 會全部移位，玩家的進度就對不上了。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

OUT = Path("config/ftbquests/quests/chapters/hall.snbt")
TAG_DIR = Path("kubejs/data/egsf/tags/blocks/hall")

# ID：章節 4000…5，任務 54…，task 57…（4E、4F 開頭已經有隨機 ID）。開頭不能是 8–F（見 build_contracts.py）。
CHAPTER_ID = "4000000000000005"
GROUP_ID = "6F00000000000002"  # 公會設施（chapter_groups.snbt）

OBSERVE_TICKS = 20
OBSERVE_BLOCK_TAG = 1    # ObservationTask$ObserveType.BLOCK_TAG
OBSERVE_ENTITY_TYPE = 5  # ObservationTask$ObserveType.ENTITY_TYPE

# 前置：前一章的完成任務（跟 build_contracts.py 的 CH2–CH4 相同）。
CH2 = "2A0000000000001D"  # 四個部門都點頭了
CH3 = "3C00000000000001"  # 討伐：Naga
CH4 = "4D00000000000001"  # 討伐完成：死者之王

# 展示品：(標題, 前置, 圖示, 偵測, 描述)
# 偵測：("tag", tag 名稱, [方塊…]) 或 ("entity", 實體 ID)
EXHIBITS = [
    ("展示：Naga 頭像", CH2, "twilightforest:naga_trophy",
     ("tag", "naga", ["twilightforest:naga_trophy", "twilightforest:naga_wall_trophy"]),
     "暮色森林的第一個 Boss。把 Naga 頭像擺在殿堂裡，放地上或掛牆上都可以，看著它一秒就算展示過。"
     "之後要留著，還是挖起來拿去遺物鑑定所換抽獎，你們自己決定。"),
    ("展示：凋零骷髏頭顱", CH2, "minecraft:wither_skeleton_skull",
     ("tag", "wither_skull", ["minecraft:wither_skeleton_skull", "minecraft:wither_skeleton_wall_skull"]),
     "地獄要塞的凋零骷髏偶爾會掉頭顱。擺一顆在殿堂裡，看著它一秒就算展示過。"
     "公會不建議湊滿三顆，理由你們應該知道。"),
    ("展示：Lich 頭像", CH3, "twilightforest:lich_trophy",
     ("tag", "lich", ["twilightforest:lich_trophy", "twilightforest:lich_wall_trophy"]),
     "巫妖塔頂的那位。把 Lich 頭像擺在殿堂裡，看著它一秒就算展示過。"
     "鑑定所也收這顆頭像，擺完要不要挖起來，一樣你們決定。"),
    ("展示：火龍頭骨", CH4, "iceandfire:dragon_skull_fire",
     ("entity", "iceandfire:dragon_skull"),
     "屠龍之後，從火龍身上取下頭骨，擺在殿堂裡（地上或牆上都行），看著它一秒就算展示過。"
     "這一件大概會是整面牆最顯眼的東西。"),
]

# 每件展示完的職員評語，加在描述最後。
REMARKS = {
    "展示：Naga 頭像": "總務說牆上終於有點東西了，雖然 Naga 的眼神一直在看他。",
    "展示：凋零骷髏頭顱": "炊事部路過的時候繞了一大圈。",
    "展示：Lich 頭像": "奧術院的學徒輪流來看，說是研究，其實是在比誰敢摸。",
    "展示：火龍頭骨": "這一件擺上去以後，新人報到第一個問的都是它。公會很滿意。",
}


# ---------------------------------------------------------------------------

def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def num(value: float) -> str:
    return f"{value:.1f}d"


# 形狀跟合約板、軍需處同一套（scripts/build_contracts.py 的 SHAPES 說明）：入口八角、項目六角。
SHAPES = {"entry": ("octagon", 1.6), "head": ("hexagon", 1.2)}


def quest_block(*, qid, title, icon, desc, x, y, deps=None, kind=None, tasks) -> str:
    lines = ["\t{"]
    if deps:
        lines.append("\t\tdependencies: [" + ", ".join(q(d) for d in deps) + "]")
    lines.append(f"\t\tdescription: [{q(desc)}]")
    lines.append(f"\t\ticon: {q(icon)}")
    lines.append(f"\t\tid: {q(qid)}")
    if kind in SHAPES:
        shape, size = SHAPES[kind]
        lines.append(f"\t\tshape: {q(shape)}")
        lines.append(f"\t\tsize: {num(size)}")
    lines.append("\t\ttasks: [" + ", ".join(tasks) + "]")
    lines.append(f"\t\ttitle: {q(title)}")
    lines.append(f"\t\tx: {num(x)}")
    lines.append(f"\t\ty: {num(y)}")
    lines.append("\t}")
    return "\n".join(lines)


def checkmark_task(tid, title) -> str:
    return ("{\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\ttitle: {q(title)}\n"
            "\t\t\ttype: \"checkmark\"\n"
            "\t\t}")


def observation_task(tid, observe_type, target, title) -> str:
    return ("{\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\tobserve_type: {observe_type}\n"
            f"\t\t\ttimer: {OBSERVE_TICKS}L\n"
            f"\t\t\ttitle: {q(title)}\n"
            f"\t\t\tto_observe: {q(target)}\n"
            "\t\t\ttype: \"observation\"\n"
            "\t\t}")


def chapter(quests) -> str:
    body = ", ".join(block.lstrip("\t") for block in quests)
    return ("{\n"
            "\tdefault_hide_dependency_lines: false\n"
            "\tdefault_quest_shape: \"\"\n"
            "\tfilename: \"hall\"\n"
            f"\tgroup: {q(GROUP_ID)}\n"
            "\ticon: \"twilightforest:naga_trophy\"\n"
            f"\tid: {q(CHAPTER_ID)}\n"
            "\torder_index: 5\n"
            "\tquest_links: [ ]\n"
            f"\tquests: [{body}]\n"
            "\ttitle: \"戰利品殿堂\"\n"
            "}\n")


def build() -> dict[Path, str]:
    missing = [title for title, *_ in EXHIBITS if title not in REMARKS]
    if missing:
        raise SystemExit("REMARKS 少了：" + "、".join(missing))

    outputs: dict[Path, str] = {}
    quests = []
    n = 0

    def ids():
        nonlocal n
        n += 1
        return (f"54{n:014X}", f"57{n:014X}")

    intro_q, intro_t = ids()
    quests.append(quest_block(
        qid=intro_q, title="戰利品殿堂", icon="minecraft:item_frame",
        desc=("打倒的 Boss 不能只活在聊天紀錄裡。在本部騰一面牆或一個房間當殿堂，"
              "把頭像、頭骨擺出來，讓之後來報到的人一進門就看得到。"
              "每件戰利品擺好、看著它一秒就算展示過，擺完要不要留著由你們決定。"),
        x=0.0, y=-2.4, kind="entry", deps=[CH2],
        tasks=[checkmark_task(intro_t, "看過殿堂的規劃")],
    ))

    cols = len(EXHIBITS)
    for col_i, (title, gate, icon, detect, desc) in enumerate(EXHIBITS):
        eq, et = ids()
        name = title.split("：", 1)[1]
        if detect[0] == "tag":
            _, tag, blocks = detect
            outputs[TAG_DIR / f"{tag}.json"] = json.dumps(
                {"replace": False, "values": blocks}, indent=2) + "\n"
            task = observation_task(et, OBSERVE_BLOCK_TAG, f"egsf:hall/{tag}", f"看著殿堂裡的{name}")
        else:
            _, entity = detect
            task = observation_task(et, OBSERVE_ENTITY_TYPE, entity, f"看著殿堂裡的{name}")
        quests.append(quest_block(
            qid=eq, title=title, icon=icon, desc=f"{desc}{REMARKS[title]}",
            x=(col_i - (cols - 1) / 2) * 3.0, y=0.0, deps=[intro_q, gate], kind="head",
            tasks=[task],
        ))

    outputs[OUT] = chapter(quests)
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = parser.parse_args()
    outputs = build()
    stale_tags = [p for p in TAG_DIR.glob("*.json") if p not in outputs] if TAG_DIR.exists() else []
    if args.check:
        bad = [p for p, text in outputs.items()
               if not p.exists() or p.read_text(encoding="utf-8") != text]
        for p in bad:
            print(f"{p} 跟 scripts/build_hall.py 對不上，請重跑產生器。")
        for p in stale_tags:
            print(f"{p} 已經不在 scripts/build_hall.py 的表裡，請刪掉。")
        if not bad and not stale_tags:
            print("hall.snbt 與殿堂 tag OK")
        return 1 if bad or stale_tags else 0
    TAG_DIR.mkdir(parents=True, exist_ok=True)
    for p in stale_tags:
        p.unlink()
        print(f"removed {p}")
    for p, text in outputs.items():
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
