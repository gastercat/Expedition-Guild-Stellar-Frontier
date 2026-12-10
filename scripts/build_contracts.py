#!/usr/bin/env python3
"""產生公會合約板（`config/ftbquests/quests/chapters/contracts.snbt`）。

合約板是「公會設施」底下的支線章節，跟遺物鑑定所並排。每個部門一排，
排頭是部門公告，後面是可重複的交貨合約，報酬是星輝幣（`egsf:star_coin`，
`kubejs/startup_scripts/eg_star_coin.js`）。2026-12-10 跟 Project Maintainer
定案：第一版只有交物品的合約，討伐課之後再加。

這個檔案是唯一要手改的地方：改合約、改報酬都改下面的表，然後重跑：

    python3 scripts/build_contracts.py

`--check` 只比對、不寫檔，產生的內容跟章節檔對不上就 exit 1（CI 會跑）。
不要在遊戲裡用任務書編輯器改合約板，存檔後會被這個 script 蓋掉。

格式來源：`relic_appraisal.snbt` 的可重複交物品任務（`can_repeat`、
`consume_items`），任務的物品數量寫成 `8L` 照 `4.snbt` 的討伐令重新申請。
`repeat_cooldown` 是第一次使用：鍵名來自 ftb-quests-forge-2001.4.22 的
`Quest#writeData`／`readData`，單位是秒（同一個 jar 的 en_us.json
`ftbquests.quest.misc.repeat_cooldown.tooltip`）。
跨章節依賴照 Ch1–5 的寫法，直接寫另一章的任務 ID。

任務 ID 是照產生順序編的。新的任務一律加在最後面（例如兌換櫃檯排在所有部門
之後），不要插在中間，否則後面合約的 ID 會全部移位，玩家的進度就對不上了。
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

OUT = Path("config/ftbquests/quests/chapters/contracts.snbt")
COIN = "egsf:star_coin"

# ID：章節 C000…，任務 C1…，task C2…，reward C3…。
CHAPTER_ID = "C000000000000001"
GROUP_ID = "6F00000000000002"  # 公會設施（chapter_groups.snbt）

# 合約板入口：Ch1「本部驗收：E 級」之後。
ENTRY_AFTER = "1A0000000000001B"

# 兌換櫃檯（2026-12-10）：工作台只有 9 格，做不出 10 換 1 的配方，所以用
# 不冷卻的可重複任務換。(標題, 交出的物品, 數量, 拿到的物品, 數量, 描述)
PLATINUM = "egsf:star_coin_platinum"
ASTRAL = "egsf:star_coin_astral"
EXCHANGES = [
    ("換成白金星輝幣", COIN, 10, PLATINUM, 1,
     "10 枚星輝幣換 1 枚白金星輝幣，存起來比較不佔位子。"),
    ("換開白金星輝幣", PLATINUM, 1, COIN, 10,
     "1 枚白金星輝幣換回 10 枚星輝幣。軍需處和討伐令只收星輝幣，付錢前先來這裡換開。"),
    ("換成星界星輝幣", PLATINUM, 10, ASTRAL, 1,
     "10 枚白金星輝幣換 1 枚星界星輝幣，等於 100 枚星輝幣。"),
    ("換開星界星輝幣", ASTRAL, 1, PLATINUM, 10,
     "1 枚星界星輝幣換回 10 枚白金星輝幣。"),
]

# (部門, 開放的前置任務, 前置的說明, 部門公告, 合約…)
# 合約：(標題, 物品, 數量, 份量 1–3, 描述)
DEPARTMENTS = [
    ("炊事部", "1A0000000000001B", "Ch1",
     "炊事部的大鍋從早煮到晚，還是不夠遠征隊吃。交熟食來，一份一份算錢，不賒帳。",
     [
         ("訂單：麵包", "minecraft:bread", 32, 1,
          "遠征隊出門一趟要扛好幾條麵包。烤好 32 條送來，炊事部按件計酬。"),
         ("訂單：烤馬鈴薯", "minecraft:baked_potato", 32, 1,
          "炊事長說烤馬鈴薯是最誠實的食物。32 顆，烤熟的，生的不收。"),
         ("訂單：熟牛排", "minecraft:cooked_beef", 16, 2,
          "前鋒吵著要吃肉。16 塊熟牛排，烤得剛好的那種。"),
         ("訂單：燉牛肉", "farmersdelight:beef_stew", 8, 3,
          "碗裝的燉牛肉，守城的時候一碗頂半天。8 碗，碗也要一起交。"),
     ]),
    ("工程部", "2A0000000000001D", "Ch2",
     "工程部的機器一直在擴建，零件永遠不夠。你家的 Create 產線有多的，就交來換錢。",
     [
         ("訂單：安山合金", "create:andesite_alloy", 32, 1,
          "工程部所有機器的地基。32 個安山合金，越多越好，但一次只收 32 個。"),
         ("訂單：齒輪", "create:cogwheel", 16, 2,
          "16 個齒輪。工程部長說齒輪跟隊友一樣，少一個整台就不轉。"),
         ("訂單：傳送帶", "create:belt_connector", 8, 2,
          "8 條傳送帶。據點的物流線要拉長了。"),
     ]),
    ("奧術院", "2A0000000000001D", "Ch2",
     "奧術院的學徒每天都在練習抄寫捲軸，墨水和青金石消耗得很兇。",
     [
         ("訂單：青金石", "minecraft:lapis_lazuli", 32, 1,
          "32 顆青金石。院長說是研究用，學徒說是拿來畫壁畫。"),
         ("訂單：普通墨水", "irons_spellbooks:common_ink", 8, 2,
          "8 瓶普通墨水。Ch2 的攪拌機產線做得出來，不用去翻箱子。"),
         ("訂單：奧術精華", "irons_spellbooks:arcane_essence", 16, 3,
          "16 份奧術精華。拆捲軸、打法師都拿得到，奧術院照單全收。"),
     ]),
    ("軍械部", "4D00000000000001", "Ch4",
     "打完死者之王，軍械部的彈藥庫空了一半。子彈線開著的話，順手幫忙補貨。",
     [
         ("訂單：火藥", "minecraft:gunpowder", 32, 1,
          "32 個火藥。苦力怕或 Create 的加熱攪拌都可以，軍械部不問來源。"),
         ("訂單：9mm 彈殼", "createtaczauto:casing_9mm", 64, 2,
          "64 個 9mm 彈殼。軍械部自己裝填，你只要把殼壓出來。"),
         ("訂單：5.56 彈殼", "createtaczauto:casing_556x_45mm", 32, 2,
          "32 個 5.56 彈殼，步槍用的。比 9mm 大一號，也貴一點。"),
     ]),
]


# 抗通膨（2026-12-10，Project Maintainer 之後要開玩家商店與拍賣所）：
# - 星輝幣只有合約板發得出來，沒有其他來源。
# - 每張合約交完要等 REPEAT_COOLDOWN 秒才能再接，所以一天能賺的錢有上限，
#   跟玩家刷多快無關。1200 秒＝一個遊戲日（20 分鐘）。
# - 報酬就是份量，不另外給後面章節的部門加成：章節越後面開放的合約越多，
#   收入本來就會跟著進度成長。全部合約都開放時，每 20 分鐘最多 23 枚。
REPEAT_COOLDOWN = 1200


def star_coins(department: str, effort: int) -> int:
    """一張合約發幾枚星輝幣。effort 是 1（隨手）到 3（要花時間做）。"""
    return effort


# ---------------------------------------------------------------------------

def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def num(value: float) -> str:
    return f"{value:.1f}d"


def quest_block(*, qid, title, icon, desc, x, y, deps=None, repeat=False,
                cooldown=REPEAT_COOLDOWN,
                tasks, rewards) -> str:
    lines = ["\t{"]
    if repeat:
        lines.append("\t\tcan_repeat: true")
    if deps:
        lines.append("\t\tdependencies: [" + ", ".join(q(d) for d in deps) + "]")
    lines.append(f"\t\tdescription: [{q(desc)}]")
    lines.append(f"\t\ticon: {q(icon)}")
    lines.append(f"\t\tid: {q(qid)}")
    if repeat and cooldown:
        lines.append(f"\t\trepeat_cooldown: {cooldown}")
    if rewards:
        lines.append("\t\trewards: [" + ", ".join(rewards) + "]")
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


def item_task(tid, title, item, count) -> str:
    return ("{\n"
            "\t\t\tconsume_items: true\n"
            f"\t\t\tcount: {count}L\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\titem: {q(item)}\n"
            f"\t\t\ttitle: {q(title)}\n"
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def item_reward(rid, item, count) -> str:
    return ("{\n"
            f"\t\t\tcount: {count}\n"
            f"\t\t\tid: {q(rid)}\n"
            f"\t\t\titem: {q(item)}\n"
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def build() -> str:
    quests = []
    n = 0

    def ids():
        nonlocal n
        n += 1
        return (f"C1{n:014X}", f"C2{n:014X}", f"C3{n:014X}")

    entry_q, entry_t, _ = ids()
    quests.append(quest_block(
        qid=entry_q, title="公會合約板", icon="minecraft:writable_book",
        desc=("本部大廳的那面軟木板上，釘滿了各部門的訂單。交貨就發星輝幣，"
              "公會自己的錢，只有這裡發得出來。每張合約都能重複接，但交完要等一陣子，部門也會跟著章節一個一個開放。"),
        x=0.0, y=-4.2, deps=[ENTRY_AFTER],
        tasks=[checkmark_task(entry_t, "看過合約板")],
        rewards=[item_reward(f"C3{n:014X}", COIN, 2)],
    ))

    # 版面：部門排成一欄一欄，公告在上；合約在公告下方排成扇形，
    # 每條連線都從公告往外放射，不會穿過同一排的其他合約。
    cols = len(DEPARTMENTS)
    for col_i, (dept, after, chapter, notice, contracts) in enumerate(DEPARTMENTS):
        hx = (col_i - (cols - 1) / 2) * 5.5
        hy = -2.4
        head_q, head_t, _ = ids()
        quests.append(quest_block(
            qid=head_q, title=f"{dept}公告", icon=contracts[0][1],
            desc=f"{notice}（{chapter} 完成後開放）",
            x=hx, y=hy, deps=[entry_q, after],
            tasks=[checkmark_task(head_t, f"讀完{dept}公告")],
            rewards=None,
        ))
        k = len(contracts)
        for i, (title, item, count, effort, desc) in enumerate(contracts):
            angle = math.radians(160 - (140 * i / (k - 1) if k > 1 else 70))
            cq, ct, cr = ids()
            pay = star_coins(dept, effort)
            quests.append(quest_block(
                qid=cq, title=title, icon=item,
                desc=f"{desc}報酬 {pay} 枚星輝幣。交完要等 {REPEAT_COOLDOWN // 60} 分鐘才能再接。",
                x=round(hx + 2.0 * math.cos(angle), 1),
                y=round(hy + 2.0 * math.sin(angle), 1),
                deps=[head_q], repeat=True,
                tasks=[item_task(ct, f"交出 {count} 個{title.split('：')[-1]}", item, count)],
                rewards=[item_reward(cr, COIN, pay)],
            ))

    # 兌換櫃檯：入口上方一排，不冷卻。
    for i, (title, give, give_n, get, get_n, desc) in enumerate(EXCHANGES):
        eq, et, er = ids()
        quests.append(quest_block(
            qid=eq, title=title, icon=get, desc=f"{desc}隨時可以換，沒有等待時間。",
            x=(i - (len(EXCHANGES) - 1) / 2) * 1.5, y=-6.0,
            deps=[entry_q], repeat=True, cooldown=0,
            tasks=[item_task(et, f"交出 {give_n} 枚", give, give_n)],
            rewards=[item_reward(er, get, get_n)],
        ))

    body = ", ".join(block.lstrip("\t") for block in quests)
    return ("{\n"
            "\tdefault_hide_dependency_lines: false\n"
            "\tdefault_quest_shape: \"\"\n"
            "\tfilename: \"contracts\"\n"
            f"\tgroup: {q(GROUP_ID)}\n"
            f"\ticon: {q(COIN)}\n"
            f"\tid: {q(CHAPTER_ID)}\n"
            "\torder_index: 1\n"
            "\tquest_links: [ ]\n"
            f"\tquests: [{body}]\n"
            "\ttitle: \"公會合約板\"\n"
            "}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = parser.parse_args()
    text = build()
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT} 跟 scripts/build_contracts.py 對不上，請重跑產生器。")
            return 1
        print(f"{OUT} OK")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
