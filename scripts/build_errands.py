#!/usr/bin/env python3
"""產生 NPC 的個人委託（`config/ftbquests/quests/chapters/errands.snbt`）。

委託在櫃台的窗口裡接、回報、領獎，任務書看不到（藏法見 `build_contracts.py` 的 `LOCK`）。
每位 NPC 一條，2 到 3 段；故事出自 `docs/design/13_EGSF_Story.md` §7。獎勵只有星輝幣和
紀念品，不擋主線（Project Maintainer 2026-12-24 同意大綱）。十位 NPC 的最後一段各多給一張
軍需處折扣券（2026-12-26），每人總共十張；委託不重複，所以不會再有。

這裡決定要做什麼、什麼時候開放、給什麼；說的話在 `kubejs/server_scripts/eg_guild_errands.js`。
兩邊用「第幾條、第幾段」對起來，改段數要兩邊一起改。

    python3 scripts/build_errands.py          # 寫檔
    python3 scripts/build_errands.py --check  # 只比對（CI）

一段是兩題：先「接下」（checkmark），再「做」。分開是因為擊殺和地點要接了之後才開始算。
由櫃台代勾的（找人問話、選答案、守夜、收禮）也是 checkmark，看得到也勾不了。

任務格式照既有章節：item、kill、dimension、structure（`3.snbt`、`codex.snbt`）。
ID：`4E00000000` + 條 + 段 + 種類（各兩位十六進位），用過就不要改。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # CI 用 python3 -I
from build_contracts import CH4, CH5, CH6, COIN, GROUP_ID, LOCK, q  # noqa: E402

OUT = Path("config/ftbquests/quests/chapters/errands.snbt")
CHAPTER_ID = "4000000000000009"
CH2, CH3 = "2A0000000000001D", "3C00000000000001"
COUPON = "egsf:shop_coupon"      # kubejs/server_scripts/eg_shop_coupon.js
COUPON_SLOT = 0x4F               # 獎勵 ID 的尾碼，排在其他獎勵後面，已經領過的不受影響


def keepsake(item, name, *lore, color="#E8C66A"):
    """帶名字和說明的紀念品，單行 SNBT。

    收東西時不看 NBT，所以紀念品不要用合約或別的委託會收的物品，否則會被一起收走。"""
    text = lambda t, c: q('{"text":"' + t + '","color":"' + c + '","italic":false}')
    return f"{{Count:1,id:{q(item)},tag:{{display:{{Name:{text(name, color)},Lore:[{','.join(text(line, 'gray') for line in lore)}]}}}}}}"


def goods(*items):
    return [("item", item, n, name) for item, n, name in items]


CHECK = lambda what: [("check", what)]
# (名稱, 圖示, [段：(前置, 要做什麼的說明, 任務, 完成的獎勵[, 接下時給的])])
ERRANDS = [
    ("那一排菜", "farmersdelight:wild_cabbages", [
        ([CH2], "野生高麗菜、野生洋蔥、野生番茄藤各 2 株。要用剪刀剪，才會整株帶得回來。",
         goods(("farmersdelight:wild_cabbages", 2, "野生高麗菜"), ("farmersdelight:wild_onions", 2, "野生洋蔥"), ("farmersdelight:wild_tomatoes", 2, "野生番茄藤")), [(COIN, 2)]),
        ([], "自己種出來的高麗菜、洋蔥、番茄各 8 個。",
         goods(("farmersdelight:cabbage", 8, "高麗菜"), ("farmersdelight:onion", 8, "洋蔥"), ("farmersdelight:tomato", 8, "番茄")), [(COIN, 2)]),
        ([], "4 碗菜湯，用烹飪鍋煮。", goods(("farmersdelight:vegetable_soup", 4, "菜湯")),
         [(COIN, 5), (keepsake("farmersdelight:pumpkin_soup", "第 9 天的菜湯", "炊事推薦。真的不是雜草。", "要是那排菜能回到門邊就好了。"), 3)]),
    ]),
    ("編號", "create:wrench", [
        ([CH5], "4 個精密構件。", goods(("create:precision_mechanism", 4, "精密構件")), [(COIN, 3)]),
        ([CH6], "2 組徘徊者供彈機。打贏第 6 章的失竊軍械就有。", goods(("egsf:prowler_feeder", 2, "徘徊者供彈機")), [(COIN, 3)]),
        ([], "1 塊 Create 的剪貼板。", goods(("create:clipboard", 1, "剪貼板")),
         [(COIN, 5), (keepsake("create:goggles", "部長的備用護目鏡", "鏡片內側用很小的字抄了一串編號。"), 1)]),
    ]),
    ("圖上的字", "minecraft:bell", [
        ([CH2], "4 盞燈籠。", goods(("minecraft:lantern", 4, "燈籠")), [(COIN, 2)]),
        ([], "先看剛拿到的那張圖紙，再回答柄長是多少。", CHECK("唸對圖紙上的柄長"), [(COIN, 2)],
         [(keepsake("create:empty_schematic", "很舊的圖紙", "柄長 三十一　刃寬 八　重 十二斤"), 1)]),
        ([], "1 支望遠鏡。", goods(("minecraft:spyglass", 1, "望遠鏡")),
         [(COIN, 5), (keepsake("minecraft:bell", "聽得出好壞的鈴", "老師傅敲一下，就知道是什麼鐵。"), 1)]),
    ]),
    ("同一個字", "minecraft:writable_book", [
        ([CH3], "4 個書櫃。", goods(("minecraft:bookshelf", 4, "書櫃")), [(COIN, 2)]),
        ([CH4], "2 本附魔書，哪一種都可以。", goods(("minecraft:enchanted_book", 2, "附魔書")), [(COIN, 3)]),
        ([CH6], "說說看你覺得那個字像什麼。沒有標準答案。", CHECK("說出你的看法"),
         [(COIN, 5), (keepsake("minecraft:feather", "洗不掉墨水的羽毛筆", "院長說送你，其實是找到更好寫的了。"), 1)]),
    ]),
    ("第十二顆", "minecraft:gold_nugget", [
        ([CH4], "去公會倉庫的櫃台，問管理員有沒有看到那顆彈殼。", CHECK("問過管理員"), [(COIN, 2)]),
        ([], "去炊事部的櫃台找深雪，把彈殼要回來。", CHECK("問過深雪"),
         [(COIN, 5), (keepsake("minecraft:gold_nugget", "第十二顆", "有一點點湯的味道。"), 1)]),
    ]),
    ("只是小傷", "minecraft:honey_bottle", [
        ([CH3], "打倒 15 隻蜘蛛。隊友打的也算。", [("kill", "minecraft:spider", 15, "蜘蛛")], [(COIN, 3)]),
        ([], "8 塊白色羊毛和 2 瓶蜂蜜。", goods(("minecraft:white_wool", 8, "白色羊毛"), ("minecraft:honey_bottle", 2, "蜂蜜瓶")),
         [(COIN, 5), (keepsake("farmersdelight:canvas", "勇敢獎狀", "茲證明：這真的只是小傷。寫在包紮剩下的布上。"), 1)]),
    ]),
    ("本來就是兩半", "minecraft:decorated_pot", [
        ([CH3], "4 顆史萊姆球。", goods(("minecraft:slime_ball", 4, "史萊姆球")), [(COIN, 2)]),
        ([], "4 個金錠。", goods(("minecraft:gold_ingot", 4, "金錠")), [(COIN, 3)]),
        ([], "3 朵矢車菊。", goods(("minecraft:cornflower", 3, "矢車菊")),
         [(COIN, 5), (keepsake("minecraft:decorated_pot", "本來就是兩半的花瓶", "站在對的角度，就看不出來。"), 1)]),
    ]),
    ("有人敲門", "minecraft:lantern", [
        ([CH5], "2 杯熱可可，用烹飪鍋煮。", goods(("farmersdelight:hot_cocoa", 2, "熱可可")), [(COIN, 2)]),
        ([], "天黑以後，待在公會倉庫的櫃台旁邊，不要走開，聽一分鐘。中途離開要重來。", CHECK("陪管理員聽完一分鐘"),
         [(COIN, 5), (keepsake("minecraft:soul_lantern", "值夜班的提燈", "白天也點著，習慣了。", "半夜放在公共箱旁邊，火會斜向門口。"), 1)]),
    ]),
    ("盤點誤差", "minecraft:tripwire_hook", [
        ([CH3], "6 個麵包。", goods(("minecraft:bread", 6, "麵包")), [(COIN, 2), ("minecraft:bread", 6)]),
        ([CH4], "決定那六份補給要怎麼辦。沒有標準答案。", CHECK("說出你的決定"),
         [(COIN, 5), (keepsake("minecraft:tripwire_hook", "第三十二把鑰匙", "帳上沒有這一把。"), 1)]),
    ]),
    ("印壞的那一頁", "minecraft:map", [
        ([CH3], "找一座村莊和一座廢棄礦坑，站進去就算。接下之後才開始算。",
         [("structure", "#minecraft:village", "走進村莊"), ("structure", "minecraft:mineshaft", "走進廢棄礦坑")], [(COIN, 3)]),
        ([], "去一趟下界。接下之後才開始算。", [("dimension", "minecraft:the_nether", "進入下界")], [(COIN, 2)]),
        ([], "8 張紙。", goods(("minecraft:paper", 8, "紙")),
         [(COIN, 5), (keepsake("minecraft:paper", "少一頁的地圖", "目錄上有第十三頁，裡面沒有。"), 1)]),
    ]),
    # Rei 不出任務：十條都做完，她請你喝茶。前置在 build() 裡補。
    ("一杯茶", "farmersdelight:apple_cider", [
        ([], "坐下來，把茶喝了。", CHECK("喝茶"),
         [(COIN, 10), (keepsake("farmersdelight:apple_cider", "還熱著的茶", "這次沒有放涼。"), 1)]),
    ]),
]


def rid(errand, step, kind) -> str:
    return f"4E00000000{errand:02X}{step:02X}{kind:02X}"


def task(tid, spec) -> str:
    """一題一個通知就夠了，所以 task 自己不跳。"""
    kind = spec[0]
    if kind == "item":
        body = ["consume_items: true", f"count: {spec[2]}L", f"id: {q(tid)}", f"item: {q(spec[1])}", f"title: {q(f'交出 {spec[2]} 個{spec[3]}')}"]
    elif kind == "kill":
        body = [f"entity: {q(spec[1])}", f"id: {q(tid)}", f"title: {q(f'打倒 {spec[2]} 隻{spec[3]}')}", 'type: "kill"', f"value: {spec[2]}L"]
    elif kind in ("structure", "dimension"):
        where = [f"{kind}: {q(spec[1])}", f"id: {q(tid)}"]
        body = [*(where if kind == "dimension" else reversed(where)), f"title: {q(spec[2])}"]
    else:
        body = [f"id: {q(tid)}", f"title: {q(spec[1])}"]
    if kind != "kill":
        body.append(f'type: "{ {"check": "checkmark"}.get(kind, kind)}"')
    body.append("disable_toast: true")
    return "{\n" + "".join(f"\t\t\t{line}\n" for line in sorted(body)) + "\t\t}"


def reward(tid, item, count) -> str:
    body = ([f"count: {count}"] if count > 1 else []) + [f"id: {q(tid)}", f"item: {item if item.startswith('{') else q(item)}", 'type: "item"']
    return "{\n" + "".join(f"\t\t\t{line}\n" for line in body) + "\t\t}"


def quest(qid, title, icon, desc, deps, tasks, rewards, x, y, toast) -> str:
    lines = [f"\t\tdependencies: [{', '.join(q(d) for d in [*deps, LOCK])}]", f"\t\tdescription: [{q(desc)}]"]
    if not toast:
        lines.append("\t\tdisable_toast: true")
    lines += ["\t\thide_dependency_lines: true", "\t\thide_until_deps_visible: true", f"\t\ticon: {q(icon)}", f"\t\tid: {q(qid)}"]
    if rewards:
        lines.append("\t\trewards: [" + ", ".join(rewards) + "]")
    lines += ["\t\ttasks: [" + ", ".join(tasks) + "]", f"\t\ttitle: {q(title)}", f"\t\tx: {x:.1f}d", f"\t\ty: {y:.1f}d"]
    return "{\n" + "\n".join(lines) + "\n\t}"


def build() -> str:
    quests, finals = [], []
    for n, (name, icon, steps) in enumerate(ERRANDS, 1):
        before = finals if n == len(ERRANDS) else []
        for s, (gate, desc, tasks, rewards, *given) in enumerate(steps, 1):
            accept, work = rid(n, s, 0), rid(n, s, 1)
            title = name if len(steps) == 1 else f"{name}（{s}／{len(steps)}）"
            quests.append(quest(accept, f"{title}：接下", icon, "跟櫃台的人聊過才會接下。", [*before, *gate], [task(rid(n, s, 0x10), ("check", "聽完了"))],
                                [reward(rid(n, s, 0x30 + i), *r) for i, r in enumerate(given[0])] if given else [], s * 3.0, n * 1.5, False))
            gifts = [reward(rid(n, s, 0x40 + i), *r) for i, r in enumerate(rewards)]
            if s == len(steps) and n < len(ERRANDS):      # Rei 的茶不算委託
                gifts.append(reward(rid(n, s, COUPON_SLOT), COUPON, 1))
            quests.append(quest(work, title, icon, desc, [accept], [task(rid(n, s, 0x20 + i), t) for i, t in enumerate(tasks)],
                                gifts, s * 3.0 + 1.5, n * 1.5, True))
            before = [work]
        finals.append(before[0])
    return ("{\n\tdefault_hide_dependency_lines: false\n\tdefault_quest_shape: \"\"\n\tfilename: \"errands\"\n"
            f"\tgroup: {q(GROUP_ID)}\n\ticon: {q(COIN)}\n\tid: {q(CHAPTER_ID)}\n\torder_index: 10\n\tquest_links: [ ]\n"
            f"\tquests: [{', '.join(quests)}]\n\ttitle: \"個人委託\"\n}}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    if parser.parse_args().check:
        if OUT.exists() and OUT.read_text(encoding="utf-8") == build():
            print("errands.snbt OK")
            return 0
        print(f"{OUT} 跟 scripts/build_errands.py 對不上，請重跑產生器。")
        return 1
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
