#!/usr/bin/env python3
"""產生後勤設施（`config/ftbquests/quests/chapters/facilities.snbt`）。

後勤設施是「公會設施」底下的支線章節。部門要有自己的設施才會搬進本部，
搬進來之後，合約板才會開始收這個部門的訂單。2026-12-12 跟 Project Maintainer
定案（設計見 `docs/design/backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md` §2.2）：

- 每個有合約的部門一題「進駐」任務：在本部擺好設施的代表方塊，看著它就算完成。
- 進駐的獎勵是部門開始接單。四個部門各送一張櫃台（`COUNTERS`）。
- 合約板各部門公告的前置，是這裡的進駐任務（`scripts/build_contracts.py` 的
  `DEPARTMENTS`）。這裡的 ID 改了，那邊要一起改。

這個檔案是唯一要手改的地方：改設施、改文案都改下面的表，然後重跑：

    python3 scripts/build_facilities.py

`--check` 只比對、不寫檔，產生的內容跟章節檔對不上就 exit 1（CI 會跑）。
不要在遊戲裡用任務書編輯器改這一章，存檔後會被這個 script 蓋掉。

格式來源：
- checkmark task 照 `scripts/build_codex.py` 與 `VERIFIED_FORMATS.md`。
- `observation` task 是第一次使用：ftb-quests-forge-2001.4.22 的 `TaskTypes` 註冊成
  `ftbquests:observation`；`ObservationTask#writeData` 寫 `timer`（long）、
  `observe_type`（`ObserveType` 的序號，int，`BLOCK` = 0）、`to_observe`（字串）。

任務 ID 是照產生順序編的。新的設施一律加在最後面，不要插在中間，
否則後面設施的 ID 會全部移位，玩家的進度和合約板的前置就對不上了。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

OUT = Path("config/ftbquests/quests/chapters/facilities.snbt")

# ID：章節 4000…4，任務 45…，task 46…。開頭不能是 8–F（見 build_contracts.py）。
CHAPTER_ID = "4000000000000004"
GROUP_ID = "6F00000000000002"  # 公會設施（chapter_groups.snbt）

# 看著方塊多久才算完成（tick）。一秒，免得路過瞄一眼就打勾。
OBSERVE_TICKS = 20
OBSERVE_BLOCK = 0  # ObservationTask$ObserveType.BLOCK

# 設施的前置：前一章的完成任務（跟 build_contracts.py 的 CH1–CH4 相同）。
CH1 = "1A0000000000001B"  # 本部驗收：E 級
CH2 = "2A0000000000001D"  # 四個部門都點頭了
CH4 = "4D00000000000001"  # 討伐完成：死者之王

# 設施：(標題, 前置, 方塊, 方塊名稱, 描述)
FACILITIES = [
    ("廚房：炊事部進駐", CH1, "farmersdelight:cooking_pot", "烹飪鍋",
     "炊事部一直在走廊上煮飯，味道飄得全公會都是。幫他們在本部隔一間廚房，擺上一個烹飪鍋，"
     "炊事部就會搬進來，合約板也開始收他們的熟食訂單。"
     "獎勵有一張炊事部櫃台：擺在廚房，炊事長就會站到後面，以後交貨直接找深雪就好。"),
    ("工坊：工程部進駐", CH2, "create:mechanical_press", "機械衝壓機",
     "工程部的零件堆滿了倉庫門口。在本部留一間工坊，擺上一台機械衝壓機，"
     "工程部就會搬進來，開始收安山合金、齒輪和傳送帶。"
     "獎勵有一張工程部櫃台：擺在本部，工程部長就會站到後面，以後交貨直接找他就好。"),
    ("抄寫室：奧術院進駐", CH2, "irons_spellbooks:inscription_table", "法術抄寫台",
     "奧術院的學徒抄捲軸抄到地板上了。在本部整理一間抄寫室，擺上一張法術抄寫台，"
     "奧術院就會搬進來，開始收青金石、墨水和奧術精華。"
     "獎勵有一張奧術院櫃台：擺在本部，院長就會站到後面，以後可以當面交貨。"),
    ("軍械庫：軍械部進駐", CH4, "tacz:gun_pegboard", "穿孔板",
     "死者之王打完，軍械部的槍沒地方掛了。在本部騰一間軍械庫，牆上釘一塊穿孔板，"
     "軍械部就會搬進來，開始收火藥和彈殼。"
     "獎勵有一張軍械部櫃台：擺在本部，槍匠就會站到後面，以後可以當面交貨。"),
]


# 接在某個設施後面的設施：(標題, 前置設施的標題, 方塊, 方塊名稱, 描述)。
# 放在前置設施的正下方。ID 一樣接在最後面。
FOLLOW_UPS = [
    # 2026-12-18（Project Maintainer 定，`11` §10）：公會裝備改在這裡修，不吃經驗。
    # 前置是工坊，工程部搬進來才有人顧維修台。排在工坊正下方，連線不會穿過同一列的設施。
    ("維修間：公會維修台", "工坊：工程部進駐", "egsf:guild_repair_bench", "公會維修台",
     "公會裝備壞了，工程部幫你修，不收經驗。工作台用 3 塊鐵板、2 個安山機殼、1 個鐵砧、"
     "3 個安山合金做一台公會維修台擺在本部。拿著受損的裝備點它，背包裡的修補包一包修好一件。"
     "修補包用機械手做：鐵板裝上安山合金是鐵製修補包（第 1–3 章的裝備），"
     "再裝裂隙通量是裂隙修補包（第 4 章），再裝龍骨粉是龍骨修補包（第 5–6 章）。"),
]


# ---------------------------------------------------------------------------

def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def num(value: float) -> str:
    return f"{value:.1f}d"


# 形狀跟合約板、軍需處同一套（scripts/build_contracts.py 的 SHAPES 說明）：入口八角、項目六角。
SHAPES = {"entry": ("octagon", 1.6), "head": ("hexagon", 1.2)}


# 進駐送的櫃台：標題 -> (reward ID, 方塊)。整隊一張，弄丟了可以合成。
COUNTERS = {
    "廚房：炊事部進駐": ("4F00000000000303", "egsf:guild_counter_kitchen"),
    "工坊：工程部進駐": ("4F00000000000301", "egsf:guild_counter_engineering"),
    "抄寫室：奧術院進駐": ("4F00000000000305", "egsf:guild_counter_arcane"),
    "軍械庫：軍械部進駐": ("4F0000000000030A", "egsf:guild_counter_armory"),
}


def counter_reward(title) -> str | None:
    if title not in COUNTERS:
        return None
    rid, item = COUNTERS[title]
    return ("{\n"
            f"\t\t\tid: {q(rid)}\n"
            f"\t\t\titem: {q(item)}\n"
            "\t\t\tteam_reward: true\n"
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def quest_block(*, qid, title, icon, desc, x, y, deps=None, kind=None, tasks, reward=None) -> str:
    lines = ["\t{"]
    if deps:
        lines.append("\t\tdependencies: [" + ", ".join(q(d) for d in deps) + "]")
    lines.append(f"\t\tdescription: [{q(desc)}]")
    lines.append(f"\t\ticon: {q(icon)}")
    lines.append(f"\t\tid: {q(qid)}")
    if reward:
        lines.append(f"\t\trewards: [{reward}]")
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


def observation_task(tid, block, title) -> str:
    return ("{\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\tobserve_type: {OBSERVE_BLOCK}\n"
            f"\t\t\ttimer: {OBSERVE_TICKS}L\n"
            f"\t\t\ttitle: {q(title)}\n"
            f"\t\t\tto_observe: {q(block)}\n"
            "\t\t\ttype: \"observation\"\n"
            "\t\t}")


def chapter(quests) -> str:
    body = ", ".join(block.lstrip("\t") for block in quests)
    return ("{\n"
            "\tdefault_hide_dependency_lines: false\n"
            "\tdefault_quest_shape: \"\"\n"
            "\tfilename: \"facilities\"\n"
            f"\tgroup: {q(GROUP_ID)}\n"
            "\ticon: \"minecraft:crafting_table\"\n"
            f"\tid: {q(CHAPTER_ID)}\n"
            "\torder_index: 4\n"
            "\tquest_links: [ ]\n"
            f"\tquests: [{body}]\n"
            "\ttitle: \"後勤設施\"\n"
            "}\n")


def build() -> dict[Path, str]:
    quests = []
    n = 0

    def ids():
        nonlocal n
        n += 1
        return (f"45{n:014X}", f"46{n:014X}")

    intro_q, intro_t = ids()
    quests.append(quest_block(
        qid=intro_q, title="後勤設施", icon="minecraft:crafting_table",
        desc=("各部門都想在本部有自己的房間。後勤部負責分配：哪個部門的設施蓋好了，"
              "那個部門就搬進來，合約板才會開始收他們的訂單。設施擺在本部裡，"
              "走到它前面看著一秒，就算部門進駐了。"),
        x=0.0, y=-2.4, kind="entry", deps=[CH1],
        tasks=[checkmark_task(intro_t, "看過設施規劃")],
    ))

    cols = len(FACILITIES)
    parent_ids = {}
    for col_i, (title, gate, block, block_name, desc) in enumerate(FACILITIES):
        fq, ft = ids()
        parent_ids[title] = fq
        quests.append(quest_block(
            qid=fq, title=title, icon=block, desc=desc,
            x=(col_i - (cols - 1) / 2) * 3.0, y=0.0, deps=[intro_q, gate], kind="head",
            tasks=[observation_task(ft, block, f"看著本部的{block_name}")],
            reward=counter_reward(title),
        ))

    for title, parent, block, block_name, desc in FOLLOW_UPS:
        fq, ft = ids()
        px = (FACILITIES.index(next(f for f in FACILITIES if f[0] == parent)) - (cols - 1) / 2) * 3.0
        quests.append(quest_block(
            qid=fq, title=title, icon=block, desc=desc,
            x=px, y=1.8, deps=[parent_ids[parent]], kind="head",
            tasks=[observation_task(ft, block, f"看著本部的{block_name}")],
        ))

    return {OUT: chapter(quests)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = parser.parse_args()
    outputs = build()
    if args.check:
        bad = [p for p, text in outputs.items()
               if not p.exists() or p.read_text(encoding="utf-8") != text]
        for p in bad:
            print(f"{p} 跟 scripts/build_facilities.py 對不上，請重跑產生器。")
        if not bad:
            print("facilities.snbt OK")
        return 1 if bad else 0
    for p, text in outputs.items():
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
