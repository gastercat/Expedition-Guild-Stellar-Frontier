#!/usr/bin/env python3
"""產生公會圖鑑（`config/ftbquests/quests/chapters/codex.snbt`）。

公會圖鑑是「公會設施」底下的支線章節，跟合約板、軍需處、遺物鑑定所並排。
主線記「做了什麼」，圖鑑記「見過什麼」：只收主線沒要求、但世界裡找得到的
結構、怪物與材料。2026-12-12 跟 Project Maintainer 定案（設計見
`docs/design/backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md` §2.1）：

- 一章一頁，每頁跟著章節開放：第 N 章那一頁要先完成前一章，才看得到。
- 每條 1 枚星輝幣，整頁登錄完再發 5 枚，不發物品（不會跳章）。
- 物品不收走：不寫 `consume_items`，照 `data.snbt` 的 `default_consume_items: false`，
  拿在背包裡就算登錄。
- 第一版是 Ch0–Ch5，Ch6 等章節解除隱藏再補。

這個檔案是唯一要手改的地方：改條目、改報酬都改下面的表，然後重跑：

    python3 scripts/build_codex.py

`--check` 只比對、不寫檔，產生的內容跟章節檔對不上就 exit 1（CI 會跑）。
不要在遊戲裡用任務書編輯器改圖鑑，存檔後會被這個 script 蓋掉。

格式來源：
- 物品、kill、checkmark task 與物品獎勵照 `scripts/build_contracts.py` 與 `VERIFIED_FORMATS.md`。
- 結構 task 照 `3.snbt` 的「找到 Naga 庭院」。結構 tag（`#minecraft:village`）是第一次使用：
  ftb-quests-forge-2001.4.22 的 `StructureTask#setStructure` 開頭是 `#` 就讀成 `TagKey`
  （`Either.right`），否則讀成單一結構。
- `hide_until_deps_complete`、`hide_until_deps_visible` 是第一次使用：鍵名來自同一個 jar 的
  `Quest#readData`，用 `Tristate.read` 讀，寫 `true` 就是開啟。

任務 ID 是照產生順序編的。新的條目一律加在最後面（新的一頁也是），不要插在中間，
否則後面條目的 ID 會全部移位，玩家的進度就對不上了。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

OUT = Path("config/ftbquests/quests/chapters/codex.snbt")
COIN = "egsf:star_coin"

# ID：章節 4000…3，任務 47…，task 48…，reward 49…。開頭不能是 8–F（見 build_contracts.py）。
CHAPTER_ID = "4000000000000003"
GROUP_ID = "6F00000000000002"  # 公會設施（chapter_groups.snbt）

ENTRY_PAY = 1   # 每條登錄
PAGE_PAY = 5    # 整頁登錄完

# 每一頁的前置：前一章的完成任務（跟各章第一個任務的依賴相同）。Ch0 那一頁一開始就開放。
CH0 = "32D617E88A77E20B"  # 第 0 章最後一個任務
CH1 = "1A0000000000001B"  # 本部驗收：E 級
CH2 = "2A0000000000001D"  # 四個部門都點頭了
CH3 = "3C00000000000001"  # 討伐：Naga
CH4 = "4D00000000000001"  # 討伐完成：死者之王

# 條目：("structure", 結構或 #tag, 標題, 圖示, 描述)
#      ("kill", 生物, 標題, 圖示, 描述)
#      ("item", 物品, 標題, 圖示, 描述)
# 頁：(頁名, 前置, 整頁完成的圖示, 條目)
PAGES = [
    ("第 0 章：地表踏查", None, "minecraft:map", [
        ("structure", "#minecraft:village", "登錄：村莊", "minecraft:bell",
         "平原、沙漠、雪原、針葉林、莽原的村莊都算，走進村子裡就登錄。村民很歡迎公會的人，前提是別亂拿他們的麵包。"),
        ("structure", "minecraft:pillager_outpost", "登錄：掠奪者前哨站", "minecraft:crossbow",
         "遠遠看到一座插著旗子的木塔就是了，走進去就登錄。上面的人不太友善，帶好盾牌再靠近。"),
        ("kill", "minecraft:witch", "登錄：女巫", "minecraft:glass_bottle",
         "沼澤小屋和夜晚的野外都遇得到，打倒一隻就登錄。她丟藥水的速度比你喝藥水還快，別跟她比。"),
        ("item", "minecraft:amethyst_shard", "登錄：紫水晶碎片", "minecraft:amethyst_shard",
         "地底的晶洞裡長滿紫水晶，敲一塊帶在身上就登錄，不會收走。"),
    ]),
    ("第 1 章：法師的足跡", CH0, "irons_spellbooks:scroll", [
        ("structure", "irons_spellbooks:pyromancer_tower", "登錄：熾焰術士塔", "minecraft:blaze_powder",
         "森林、丘陵、平原和沼澤偶爾會冒出一座燒焦的石塔，走進去就登錄。塔主人脾氣很火爆，字面上的意思。"),
        ("structure", "irons_spellbooks:mountain_tower", "登錄：山頂法師塔", "minecraft:lectern",
         "山地和雪原上的法師塔，走進去就登錄。奧術院說這種塔視野最好，也最難搬家具上去。"),
        ("kill", "irons_spellbooks:pyromancer", "登錄：熾焰術士", "minecraft:fire_charge",
         "熾焰術士塔附近最常見，打倒一位就登錄。站遠一點，他的火球會追人。"),
        ("item", "iceandfire:pixie_dust", "登錄：精靈塵", "iceandfire:pixie_dust",
         "精靈村裡的小精靈被打到會掉精靈塵，帶一點在身上就登錄。精靈很記仇，拿完快跑。"),
    ]),
    ("第 2 章：地底與礦脈", CH1, "minecraft:iron_pickaxe", [
        ("structure", "minecraft:mineshaft", "登錄：廢棄礦坑", "minecraft:rail",
         "地底那些長長的木頭坑道，走進去就登錄。小心洞穴蜘蛛，牠們比坑道還長。"),
        ("structure", "terramity:court_of_gnomes", "登錄：地精王庭", "minecraft:gold_ingot",
         "地精在沼澤和黑森林裡蓋的小王國，走進去就登錄。工程部很想知道牠們的排水系統是誰設計的。"),
        ("kill", "terramity:cave_gnome", "登錄：地精", "minecraft:gold_nugget",
         "到處都可能遇到的矮個子，地精王庭附近特別多，打倒一隻就登錄。牠們偷東西很快，口袋顧好。"),
        ("item", "create:raw_zinc", "登錄：鋅原礦", "create:raw_zinc",
         "Create 的鋅礦長在地底，挖一塊鋅原礦帶在身上就登錄。之後做黃銅會用到很多，先記住在哪裡挖的。"),
    ]),
    ("第 3 章：暮色與下界", CH2, "twilightforest:twilight_portal_miniature_structure", [
        ("structure", "twilightforest:hedge_maze", "登錄：樹籬迷宮", "minecraft:oak_leaves",
         "暮色森林裡用樹籬圍成的迷宮，走進去就登錄。帶火把做記號，不然出來的時候會很難看。"),
        ("structure", "minecraft:fortress", "登錄：地獄要塞", "minecraft:nether_bricks",
         "下界裡用地獄磚蓋的長廊和高橋，走進去就登錄。烈焰使者和凋零骷髏都住這裡。"),
        ("kill", "twilightforest:kobold", "登錄：狗頭人", "minecraft:wheat",
         "暮色森林裡吵吵鬧鬧的小傢伙，打倒一隻就登錄。牠們很愛偷麥子，炊事部很不爽。"),
        ("kill", "minecraft:wither_skeleton", "登錄：凋零骷髏", "minecraft:coal",
         "地獄要塞裡的黑色高個子，打倒一隻就登錄。被砍到會凋零，牛奶帶著。"),
        ("item", "twilightforest:raven_feather", "登錄：渡鴉羽毛", "twilightforest:raven_feather",
         "暮色森林的渡鴉會掉羽毛，撿一根帶在身上就登錄。"),
    ]),
    ("第 4 章：異常樣本", CH3, "terramity:ruby", [
        ("structure", "terramity:chthonic_cathedral", "登錄：冥府大教堂", "minecraft:soul_lantern",
         "下界深處的黑色大教堂，走進去就登錄。遺物監管局說裡面的東西都不太對勁，看完就出來。"),
        ("structure", "terramity:infested_laboratory", "登錄：受感染的實驗室", "minecraft:brewing_stand",
         "主世界地底的廢棄實驗室，走進去就登錄。別亂喝桌上的東西，那不是飲料。"),
        ("kill", "terramity:hellrok", "登錄：地獄洛克", "minecraft:netherrack",
         "下界荒地和緋紅森林裡的岩石怪，打倒一隻就登錄。皮很硬，帶好武器。"),
        ("kill", "terramity:megabite", "登錄：大食", "minecraft:warped_fungus",
         "只住在詭異森林裡的大嘴怪，打倒一隻就登錄。名字已經說明一切了，離牠的嘴遠一點。"),
        ("item", "terramity:ruby", "登錄：紅寶石", "terramity:ruby",
         "下界的紅寶石礦挖得到，帶一顆在身上就登錄。"),
        ("item", "terramity:sapphire", "登錄：藍寶石", "terramity:sapphire",
         "主世界的藍寶石礦挖得到，帶一顆在身上就登錄。"),
    ]),
    ("第 5 章：海與奇獸", CH4, "iceandfire:siren_tear", [
        ("structure", "iceandfire:cyclops_cave", "登錄：獨眼巨人洞穴", "minecraft:mutton",
         "海邊或山腳養著一群羊的大洞穴，走進去就登錄。主人就在裡面，牠很在意那群羊。"),
        ("structure", "iceandfire:siren_island", "登錄：塞壬島", "minecraft:prismarine_shard",
         "海上的小島，聽到歌聲就是了，靠岸就登錄。歌聲會讓人想往海裡走，別聽太久。"),
        ("kill", "iceandfire:sea_serpent", "登錄：海蟒", "minecraft:heart_of_the_sea",
         "深海裡的巨大海蛇，打倒一隻就登錄。在船上打比在水裡打舒服多了。"),
        ("kill", "iceandfire:cockatrice", "登錄：雞蛇", "minecraft:feather",
         "莽原和平原上的雞頭蛇尾怪，打倒一隻就登錄。別跟牠對看，真的。"),
        ("item", "iceandfire:siren_tear", "登錄：塞壬之淚", "iceandfire:siren_tear",
         "塞壬被打倒會掉眼淚，帶一滴在身上就登錄。"),
        ("item", "iceandfire:cyclops_eye", "登錄：巨人獨眼", "iceandfire:cyclops_eye",
         "獨眼巨人被打倒會掉眼睛，帶一顆在身上就登錄。工程部說這東西別放冰箱。"),
    ]),
]

# 整頁登錄完時，職員的評語（每頁一句，口吻照任務書的公會職員）。
PAGE_REMARKS = {
    "第 0 章：地表踏查": "地表這一頁歸檔了。圖鑑室的老職員說，第一頁寫得最認真的人，通常也是第一個被女巫潑到的人。",
    "第 1 章：法師的足跡": "奧術院看完這一頁很滿意，只是想問一下：塔裡的書，你應該沒有順手帶走吧？",
    "第 2 章：地底與礦脈": "工程部已經把你標的礦坑和鋅礦釘在牆上的地圖了。地精那一條他們不信，說要親眼看到才算。",
    "第 3 章：暮色與下界": "兩個世界一頁寫完，辛苦了。炊事部看到狗頭人那一條，已經開始清點麥子了。",
    "第 4 章：異常樣本": "遺物監管局收下了這一頁，順便把整本圖鑑拿去消毒。冥府大教堂那幾條，他們說先別給新人看。",
    "第 5 章：海與奇獸": "海和奇獸都登錄完了，這本圖鑑終於有點遠征公會的樣子。塞壬之淚請收好，別讓它在背包裡唱歌。",
}


# ---------------------------------------------------------------------------

def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def num(value: float) -> str:
    return f"{value:.1f}d"


# 版面與形狀跟合約板、軍需處同一套（scripts/build_contracts.py 的 SHAPES 說明）：
# 一頁一列，整頁完成在左，條目往右排；整頁完成依賴條目，連線藏起來。
SHAPES = {"entry": ("octagon", 1.6), "head": ("hexagon", 1.2), "item": ("circle", 0.8)}
HIDE_LINES = {"head", "item"}
ROW = 1.4
HEAD_GAP = 1.5
STEP = 1.1


def row_pos(ox, oy, r, i=None):
    y = oy + r * ROW
    return (ox, y) if i is None else (round(ox + HEAD_GAP + i * STEP, 2), y)


def quest_block(*, qid, title, icon, desc, x, y, deps=None, hide=None, kind=None,
                tasks, rewards) -> str:
    lines = ["\t{"]
    if deps:
        lines.append("\t\tdependencies: [" + ", ".join(q(d) for d in deps) + "]")
    lines.append(f"\t\tdescription: [{q(desc)}]")
    if kind in HIDE_LINES:
        lines.append("\t\thide_dependency_lines: true")
    if hide:
        lines.append(f"\t\t{hide}: true")
    lines.append(f"\t\ticon: {q(icon)}")
    lines.append(f"\t\tid: {q(qid)}")
    if rewards:
        lines.append("\t\trewards: [" + ", ".join(rewards) + "]")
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


def entry_task(tid, kind, target, title) -> str:
    if kind == "structure":
        body = f"\t\t\tstructure: {q(target)}\n"
    elif kind == "kill":
        body = f"\t\t\tentity: {q(target)}\n"
    elif kind == "item":
        body = f"\t\t\titem: {q(target)}\n"
    else:
        raise ValueError(kind)
    tail = "\t\t\tvalue: 1L\n" if kind == "kill" else ""
    lines = "{\n"
    if kind == "kill":
        lines += body + f"\t\t\tid: {q(tid)}\n"
    else:
        lines += f"\t\t\tid: {q(tid)}\n" + body
    lines += f"\t\t\ttitle: {q(title)}\n\t\t\ttype: {q(kind)}\n" + tail + "\t\t}"
    return lines


def item_reward(rid, item, count) -> str:
    return ("{\n"
            f"\t\t\tcount: {count}\n"
            f"\t\t\tid: {q(rid)}\n"
            f"\t\t\titem: {q(item)}\n"
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def chapter(quests) -> str:
    body = ", ".join(block.lstrip("\t") for block in quests)
    return ("{\n"
            "\tdefault_hide_dependency_lines: false\n"
            "\tdefault_quest_shape: \"\"\n"
            "\tfilename: \"codex\"\n"
            f"\tgroup: {q(GROUP_ID)}\n"
            "\ticon: \"minecraft:writable_book\"\n"
            f"\tid: {q(CHAPTER_ID)}\n"
            "\torder_index: 3\n"
            "\tquest_links: [ ]\n"
            f"\tquests: [{body}]\n"
            "\ttitle: \"公會圖鑑\"\n"
            "}\n")


def build() -> dict[Path, str]:
    missing = [name for name, *_ in PAGES if name not in PAGE_REMARKS]
    if missing:
        raise SystemExit("PAGE_REMARKS 少了：" + "、".join(missing))

    quests = []
    n = 0

    def ids():
        nonlocal n
        n += 1
        return (f"47{n:014X}", f"48{n:014X}", f"49{n:014X}")

    intro_q, intro_t, _ = ids()
    quests.append(quest_block(
        qid=intro_q, title="公會圖鑑", icon="minecraft:writable_book",
        desc=("公會的圖鑑室專門記錄大家在外面看過的東西：走進一座結構、打倒一種怪、"
              "撿回一樣材料，都可以來登錄。每條發 1 枚星輝幣，一整頁登錄完再加發 5 枚。"
              "東西不會收走，帶在身上就算。每一章開始時，圖鑑就多開一頁。"),
        x=0.0, y=-2.6, kind="entry",
        tasks=[checkmark_task(intro_t, "翻開圖鑑")],
        rewards=[],
    ))

    for row_i, (name, gate, icon, entries) in enumerate(PAGES):
        hx, hy = row_pos(-3.4, -1.0, row_i)
        entry_ids = []
        for i, (kind, target, title, e_icon, desc) in enumerate(entries):
            eq, et, er = ids()
            entry_ids.append(eq)
            x, y = row_pos(-3.4, -1.0, row_i, i)
            quests.append(quest_block(
                qid=eq, title=title, icon=e_icon, desc=desc, x=x, y=y, kind="item",
                deps=[gate] if gate else None,
                hide="hide_until_deps_complete" if gate else None,
                tasks=[entry_task(et, kind, target, title.removeprefix("登錄："))],
                rewards=[item_reward(er, COIN, ENTRY_PAY)],
            ))
        pq, pt, pr = ids()
        quests.append(quest_block(
            qid=pq, title=f"整頁完成：{name.split('：', 1)[1]}", icon=icon,
            desc=PAGE_REMARKS[name], x=hx, y=hy, deps=entry_ids, kind="head",
            hide="hide_until_deps_visible" if gate else None,
            tasks=[checkmark_task(pt, "交給圖鑑室歸檔")],
            rewards=[item_reward(pr, COIN, PAGE_PAY)],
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
            print(f"{p} 跟 scripts/build_codex.py 對不上，請重跑產生器。")
        if not bad:
            print("codex.snbt OK")
        return 1 if bad else 0
    for p, text in outputs.items():
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
