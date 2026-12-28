#!/usr/bin/env python3
"""產生建築兌換（`config/ftbquests/quests/chapters/exchange.snbt`、
`schematics/uploaded/egsf/*.nbt`）。

建築兌換是「公會設施」底下的支線章節：玩家交少量建材換兌換券
（`egsf:building_voucher`），再用券換一棟建築的藍圖，加上裝好全部建材與火藥的
界伏盒。設計見 `docs/design/backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md` §3
「建築兌換」（Project Maintainer 2026-12-22）。

- 券數等於盒數，只有公會總部固定收 1 張（第 1 章會送那一張，當作兌換的教學）。
  每棟每隊只換一次，獎勵整隊一份（`team_reward`）。
- 換過的建築可以免費再領藍圖，不附建材。
- 盒子裡的東西從 `schematics/<檔名>` 數出來，藍圖改了就重跑這個 script。

這個檔案是唯一要手改的地方：

    python3 scripts/build_exchange.py

`--check` 只比對、不寫檔，對不上就 exit 1（CI 會跑）。不要在遊戲裡用任務書
編輯器改這一章，存檔後會被這個 script 蓋掉。

格式來源：
- 任務、可重複交物品照 `scripts/build_contracts.py`；`team_reward` 與帶 NBT 的物品
  獎勵照 `VERIFIED_FORMATS.md`。
- `create:schematic` 的 NBT 來自 Create 6.0.8 `SchematicItem#create`。伺服器讀
  `schematics/uploaded/<Owner>/<File>`、玩家端讀 `schematics/<File>`，所以兩邊各放
  一份。`Bounds` 是玩家端畫外框用的（`SchematicHandler#loadSettings`），一定要寫。
- 加農炮要什麼材料，照同一個 jar 的 `ItemRequirement`：雙層半磚算 2 個，
  旗幟要素色的。

ID 由每棟的編號決定，編號用過就不要改、不要重複使用，否則玩家的進度對不上。
"""

from __future__ import annotations

import argparse
import gzip
import struct
import sys
from collections import Counter
from pathlib import Path

OUT = Path("config/ftbquests/quests/chapters/exchange.snbt")
SCHEMATICS = Path("schematics")
OWNER = "egsf"
UPLOADED = SCHEMATICS / "uploaded" / OWNER

CHAPTER_ID = "4000000000000007"
GROUP_ID = "6F00000000000002"  # 公會設施（chapter_groups.snbt）
VOUCHER = "egsf:building_voucher"
BOX = "minecraft:blue_shulker_box"

# 前一章的完成任務（跟 build_facilities.py 相同）。
HQ_GIFT = "1A00000000000050"  # 第 1 章「工程部：總部兌換券」：送加農炮與一張券
CH1 = "1A0000000000001B"  # 本部驗收：E 級
CH2 = "2A0000000000001D"  # 四個部門都點頭了
CH4 = "4D00000000000001"  # 討伐完成：死者之王
WARRANT = "4A00000000000001"  # 第 4 章「公告：守城演習」：第一張討伐令之前

# 一張券要交的建材。一棟兩張券 = 192 個，大約是整棟的十分之一。
DONATION = [("minecraft:cobblestone", "圓石", 32), ("minecraft:spruce_log", "雲杉原木", 32),
            ("minecraft:andesite", "安山岩", 32)]

# 不照盒數收券的建築：編號 → 券數。
PRICE = {6: 1}

# (編號, 名稱, 藍圖, 前置, 圖示, 描述)。照這個順序由左到右排，一列一個分組。
# 藍圖可以是好幾張：小零件併成一包，一次給齊。
DEPARTMENTS = [
    (6, "公會總部", "eg_guild_hall.nbt", HQ_GIFT, "minecraft:bell",
     "深藍屋頂鑲金邊，左邊瞭望塔、右邊鐘塔。大廳中央那塊石磚地留給本部的 Waystone，"
     "兩翼的房間都是空的，會議室還是儲藏室由你們決定。先清一塊平地，別蓋在懸崖邊。"
     "大廳的長櫃檯留了三個鋪藍地磚的缺口：中間給 Rei，左右給軍需官和嚮導。"
     "這一棟只收一張券，就是第 1 章送的那張。"),
    (1, "廚房與食堂", "eg_kitchen.nbt", CH1, "farmersdelight:cooking_pot",
     "炊事部的紅磚屋頂大食堂。灶台中間留了位置放烹飪鍋，食堂的桌椅也請你們自己挑，"
     "免得大家嫌公會的眼光。食堂裡那塊藍地磚留給深雪的櫃台。"),
    (2, "工坊", "eg_workshop.nbt", CH2, "create:water_wheel",
     "工程部的機具間，裡面全空，機器隨你擺。左邊水道留了大型水車的位置："
     "水車裝在牆上的軸心開口旁，再往上面的水槽倒一桶水。機具間右邊那塊藍地磚留給工程部長的櫃台。"),
    (3, "抄寫室", "eg_scriptorium.nbt", CH2, "irons_spellbooks:inscription_table",
     "奧術院的石造小樓，屋頂有一座大望遠鏡，沿著室內的樓梯就走得上去。"
     "後牆中央的空地留給法術抄寫台，地毯左邊那塊藍地磚留給院長的櫃台。"),
    (4, "鍛造部與維修間", "eg_forge.nbt", CH2, "minecraft:anvil",
     "中間是敞開的鍛造棚，爐火已經點好了，鐵砧和熔爐自己帶。左邊那間是維修間，"
     "後牆中央留給公會維修台。棚子裡那塊藍地磚留給老師傅的櫃台。"),
    (5, "軍械庫與靶場", "eg_armory.nbt", CH4, "minecraft:target",
     "軍械部的石堡，右邊附一座露天靶場。後牆那面木板牆是留來釘穿孔板掛槍的，進門左邊那塊藍地磚留給槍匠的櫃台。"
     "開槍前先看一眼場地裡有沒有人在撿子彈。"),
]
HALLS = [
    (7, "公會倉庫", "eg_warehouse.nbt", CH2, "minecraft:barrel",
     "正門寬到能把整車貨推進去，裡面全空，箱子和終端照你們的習慣擺。"
     "門口右邊的木平台留給蛙郵港，要不要養青蛙你們決定。進門右前方那塊藍地磚留給管理員的櫃台。"),
    (8, "戰利品殿堂", "eg_trophy_hall.nbt", CH2, "minecraft:dragon_head",
     "屋簷上三顆龍頭都是羊毛做的，放心，不會噴火。後牆整面留空，"
     "照「戰利品殿堂」那一章把打下來的頭掛上去，客人一進門就看得到。"),
    (9, "遺物鑑定所", "eg_relic_house.nbt", CH2, "minecraft:amethyst_block",
     "鑑定師堅持屋頂要長水晶，說這樣看東西比較準。裡面是空的，桌子和展示櫃請自備。正對門口那塊藍地磚留給鑑定師的櫃台。"),
    (10, "酒館", "eg_tavern.nbt", CH1, "minecraft:honey_bottle",
     "兩層樓高的大廳，招牌是兩杯冒泡的啤酒。門口的公告板是空白的，想寫什麼自己寫，"
     "菜單、懸賞、誰欠誰錢都可以。桌椅和花也請自備。進門左邊那塊藍地磚留給討伐課長的櫃台。"),
    (16, "封印鬥場", "eg_arena.nbt", WARRANT, "gateways:gate_pearl",
     "討伐課專門用來開門的地方，八角形，四座鐵鍊塔盯著。把討伐令開在正中央的銅框裡：怪從深色那一圈裡冒出來，"
     "場地整片都是平的，牆頂往內多一圈簷，爬牆的也翻不出來。鐵閘門一開始是升起來的，對最上面那排按右鍵就會放下，再按一次升起。"
     "左右兩條走廊有樓梯通到牆頂，觀戰、放冷箭都行。門口那塊空地留給箱子和公會維修台。"
     "這是公會最大的一棟，先找一塊夠平的空地。"),
]
HOMES = [
    (11, "小屋", "eg_cottage.nbt", CH1, "minecraft:red_bed",
     "一個人住剛好，兩個人住要先講好誰睡靠窗。傢俱自備，窗下的花圃只填了土，花也請自己種。"),
    (12, "兩層住宅", "eg_townhouse.nbt", CH1, "minecraft:spruce_door",
     "樓上往外多一格，還有小陽台，適合看隊友在樓下被苦力怕追。兩層都是空的，傢俱自備。"),
    (13, "農莊", "eg_farmhouse.nbt", CH1, "minecraft:wheat",
     "小農舍加一塊圍好柵欄的田。兩條水溝是空的，加農炮不會倒水，請自己提水來，再把地鋤開播種。"),
    (14, "風車", "eg_windmill.nbt", CH1, "minecraft:white_wool",
     "爬滿葉子的圓石塔，四片大帆布在山頭那邊就看得到。裡面有梯子一路爬到頂，二樓開門就是木走廊。"
     "葉片是釘死的，只負責好看；想讓它真的轉，"
     "把葉片拆下來，換上 Create 的風車軸承。"),
    (15, "聚落零件包", ("eg_well.nbt", "eg_lamp_single.nbt", "eg_lamp_double.nbt", "eg_bridge.nbt", "eg_dock.nbt"),
     CH1, "minecraft:lantern",
     "水井、單燈與雙燈路燈、石橋、碼頭，一共五張藍圖。石橋和碼頭要跟岸邊接好，擺的時候先對一下高度。水井的水、橋下和碼頭的水都要自己準備：這些東西蓋在旱地上也行，"
     "只是看起來會有點寂寞。"),
]
PART_NAMES = {"eg_well.nbt": "水井", "eg_lamp_single.nbt": "路燈（單燈）", "eg_lamp_double.nbt": "路燈（雙燈）",
              "eg_bridge.nbt": "石橋", "eg_dock.nbt": "碼頭"}
ROWS = [DEPARTMENTS, HALLS, HOMES]
ROW_HEIGHT = 3.2

MAX_BOXES = 5          # 加農炮六個面，留一面給玩家操作
SLOTS = 27
SHOTS_PER_GUNPOWDER = 400
STACK_16 = {"minecraft:blue_banner", "minecraft:birch_sign"}
# 方塊名稱跟物品名稱不同的。
ITEM_OF = {"minecraft:blue_wall_banner": "minecraft:blue_banner", "minecraft:birch_wall_sign": "minecraft:birch_sign"}


# ------------------------------------------------------------------ 讀藍圖

def read_structure(path: Path) -> dict:
    data = gzip.decompress(path.read_bytes())
    pos = 0

    def unpack(fmt):
        nonlocal pos
        value = struct.unpack_from(">" + fmt, data, pos)[0]
        pos += struct.calcsize(">" + fmt)
        return value

    def string():
        nonlocal pos
        size = unpack("H")
        value = data[pos:pos + size].decode("utf-8")
        pos += size
        return value

    def payload(tag):
        if tag in (1, 2, 3, 4, 5, 6):
            return unpack("bhiqfd"[tag - 1])
        if tag == 8:
            return string()
        if tag == 9:
            kind, size = unpack("b"), unpack("i")
            return [payload(kind) for _ in range(size)]
        if tag == 10:
            out = {}
            while (kind := unpack("b")) != 0:
                name = string()
                out[name] = payload(kind)
            return out
        raise ValueError(f"{path}: NBT tag {tag}")

    root = unpack("b")
    string()
    return payload(root)


def materials(structure: dict) -> Counter:
    need = Counter()
    for block in structure["blocks"]:
        state = structure["palette"][block["state"]]
        name = state["Name"]
        props = state.get("Properties", {})
        if name == "minecraft:air" or (name.endswith("_door") and props["half"] == "upper"):
            continue                                  # 門的上半部跟著下半部，不另外收
        need[ITEM_OF.get(name, name)] += 2 if props.get("type") == "double" else 1
    return need


def pack_boxes(need: Counter, cells: int) -> list[list[tuple[str, int]]]:
    stacks = []
    for item, count in sorted(need.items(), key=lambda kv: (-kv[1], kv[0])):
        size = 16 if item in STACK_16 else 64
        while count > 0:
            stacks.append((item, min(size, count)))
            count -= size
    # 火藥照外框的格數算，不照建材數：玩家選「連空氣也取代」時，清掉一格地面或山坡也是一發。
    # 2026-12-28 封印鬥場只照建材數給 20 個，蓋到 7214／7564 塊就用完了。
    powder = cells // SHOTS_PER_GUNPOWDER + 2
    while powder > 0:
        stacks.append(("minecraft:gunpowder", min(64, powder)))
        powder -= 64
    return [stacks[i:i + SLOTS] for i in range(0, len(stacks), SLOTS)]


# ------------------------------------------------------------------ SNBT

def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def named(text: str, color: str) -> str:
    return "display:{Name:" + q(f'{{"text":"{text}","color":"{color}","italic":false}}') + "}"


def box_stack(label: str, stacks) -> str:
    items = ",".join(f"{{Count:{n}b,Slot:{i}b,id:{q(item)}}}" for i, (item, n) in enumerate(stacks))
    return f"{{Count:1,id:{q(BOX)},tag:{{BlockEntityTag:{{Items:[{items}]}},{named(label, 'gold')}}}}}"


def schematic_stack(name: str, file: str, size) -> str:
    bounds = ",".join(str(v) for v in size)
    return (f'{{Count:1,id:"create:schematic",tag:{{Anchor:{{X:0,Y:0,Z:0}},Bounds:[{bounds}],Deployed:0b,'
            f'File:{q(file)},Mirror:"NONE",Owner:{q(OWNER)},Rotation:"NONE",{named("藍圖：" + name, "aqua")}}}}}')


def item_reward(rid: str, item: str) -> str:
    return ("{\n"
            f"\t\t\tid: {q(rid)}\n"
            f"\t\t\titem: {item}\n"
            "\t\t\tteam_reward: true\n"
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def item_task(tid: str, title: str, item: str, count: int) -> str:
    return ("{\n"
            "\t\t\tconsume_items: true\n"
            f"\t\t\tcount: {count}L\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\titem: {q(item)}\n"
            f"\t\t\ttitle: {q(title)}\n"
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def checkmark_task(tid: str, title: str) -> str:
    return ("{\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\ttitle: {q(title)}\n"
            "\t\t\ttype: \"checkmark\"\n"
            "\t\t}")


# 形狀跟合約板同一套：入口八角、項目六角、附屬小圓。
SHAPES = {"entry": ("octagon", 1.6), "head": ("hexagon", 1.2), "item": ("circle", 0.8)}


def quest(*, qid, title, icon, desc, x, y, deps, kind, tasks, rewards=(), repeat=False) -> str:
    shape, size = SHAPES[kind]
    lines = ["{"]
    if repeat:
        lines.append("\t\tcan_repeat: true")
    lines.append("\t\tdependencies: [" + ", ".join(q(d) for d in deps) + "]")
    lines.append(f"\t\tdescription: [{q(desc)}]")
    lines.append(f"\t\ticon: {q(icon)}")
    lines.append(f"\t\tid: {q(qid)}")
    if rewards:
        lines.append("\t\trewards: [" + ", ".join(rewards) + "]")
    lines.append(f"\t\tshape: {q(shape)}")
    lines.append(f"\t\tsize: {size:.1f}d")
    lines.append("\t\ttasks: [" + ", ".join(tasks) + "]")
    lines.append(f"\t\ttitle: {q(title)}")
    lines.append(f"\t\tx: {x:.1f}d")
    lines.append(f"\t\ty: {y:.1f}d")
    lines.append("\t}")
    return "\n".join(lines)


# ------------------------------------------------------------------ 章節

# 任務 02…、task 06…、reward 07…。後面是 <編號 2 碼><種類 1 碼><序號 2 碼>。
def make_id(prefix: str, number: int, kind: int, index: int = 0) -> str:
    return f"{prefix}{'0' * 9}{number:02X}{kind:X}{index:02X}"


INTRO, DONATE = 0, 1           # 編號 0 底下的兩個任務
EXCHANGE, REISSUE = 0, 1       # 每棟底下的兩個任務


def building_quests(out, building, deps, x, y) -> list[str]:
    """兌換與補領兩個任務；藍圖順便放進 out。"""
    number, name, files, gate, icon, desc = building
    files = (files,) if isinstance(files, str) else files
    need, blueprints, cells = Counter(), [], 0
    for file in files:
        source = SCHEMATICS / file
        structure = read_structure(source)
        need += materials(structure)
        cells += structure["size"][0] * structure["size"][1] * structure["size"][2]
        out[UPLOADED / file] = source.read_bytes()
        label = PART_NAMES.get(file, name)
        blueprints.append(schematic_stack(label, file, structure["size"]))
    boxes = pack_boxes(need, cells)
    if len(boxes) > MAX_BOXES:
        raise SystemExit(f"{name}要 {len(boxes)} 盒，超過加農炮一次放得下的 {MAX_BOXES} 盒")
    width, height, depth = structure["size"]
    size = f"占地 {width}×{depth}、高 {height} 格，" if len(files) == 1 else ""
    exchange = make_id("02", number, EXCHANGE)
    price = PRICE.get(number, len(boxes))
    rewards = [item_reward(make_id("07", number, EXCHANGE), blueprints[0])]
    rewards += [item_reward(make_id("07", number, EXCHANGE, i + 1),
                            box_stack(f"建材箱：{name}（{i + 1}／{len(boxes)}）", stacks))
                for i, stacks in enumerate(boxes)]
    rewards += [item_reward(make_id("07", number, EXCHANGE, 0x40 + i), b) for i, b in enumerate(blueprints[1:], 1)]
    again = [item_reward(make_id("07", number, REISSUE, 0x40 + i if i else 0), b) for i, b in enumerate(blueprints)]
    return [quest(
        qid=exchange, title=f"兌換：{name}", icon=icon, kind="head", x=x, y=y, deps=deps + [gate],
        desc=desc + f"{size}建材裝成 {len(boxes)} 盒。",
        tasks=[item_task(make_id("06", number, EXCHANGE), f"交 {price} 張建築兌換券", VOUCHER, price)],
        rewards=rewards,
    ), quest(
        qid=make_id("02", number, REISSUE), title=f"補領藍圖：{name}", icon="create:schematic", kind="item",
        x=x, y=y + 1.4, deps=[exchange], repeat=True,
        desc="藍圖蓋完就變回白紙了。房子被苦力怕咬了一口想補，想多蓋一棟，或是藍圖弄丟了，再來領一張。不收錢，建材自備。",
        tasks=[checkmark_task(make_id("06", number, REISSUE), "再領一張藍圖")],
        rewards=again,
    )]


def build() -> dict[Path, bytes]:
    out = {}
    intro = make_id("02", 0, INTRO)
    quests = [quest(
        qid=intro, title="建築兌換", icon="create:schematicannon", kind="entry", x=0.0, y=-2.4, deps=[HQ_GIFT],
        desc=("想蓋房子又不想燒幾千塊石磚？捐一點建材換兌換券，再用券換一整棟的藍圖，外加裝滿建材和火藥的界伏盒。"
              "拿藍圖對地面按右鍵擺好位置，放進藍圖加農炮（第 1 章「工程部：總部兌換券」會發），界伏盒貼著它放，"
              "按下開始就會自己蓋，伺服器重開過要再按一次。每棟整個公會只換一次，建材只給一份，拿到先收好。"),
        tasks=[checkmark_task(make_id("06", 0, INTRO), "知道怎麼換了")],
    ), quest(
        qid=make_id("02", 0, DONATE), title="工程部：建材募集", icon=VOUCHER, kind="head", x=3.0, y=-2.4,
        deps=[intro], repeat=True,
        desc=("圓石、雲杉原木、安山岩各 32 個，換一張建築兌換券。剩下的建材公會倉庫補齊。"
              "可以一直捐，券也可以先存著等下一棟。"),
        tasks=[item_task(make_id("06", 0, DONATE, i), f"交 {n} 個{label}", item, n)
               for i, (item, label, n) in enumerate(DONATION)],
        rewards=[item_reward(make_id("07", 0, DONATE), q(VOUCHER))],
    )]

    for row, buildings in enumerate(ROWS):
        for col, building in enumerate(buildings):
            x = (col - (len(buildings) - 1) / 2) * 2.4
            # 只有第一列連到入口，下面幾列的線會穿過上面的節點
            quests += building_quests(out, building, [] if row else [intro], x, row * ROW_HEIGHT)

    out[OUT] = ("{\n"
                "\tdefault_hide_dependency_lines: false\n"
                "\tdefault_quest_shape: \"\"\n"
                "\tfilename: \"exchange\"\n"
                f"\tgroup: {q(GROUP_ID)}\n"
                f"\ticon: {q(VOUCHER)}\n"
                f"\tid: {q(CHAPTER_ID)}\n"
                "\torder_index: 8\n"
                "\tquest_links: [ ]\n"
                f"\tquests: [{', '.join(quests)}]\n"
                "\ttitle: \"建築兌換\"\n"
                "}\n").encode("utf-8")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = parser.parse_args()
    outputs = build()
    stale = [p for p in sorted(UPLOADED.glob("*.nbt")) if p not in outputs]
    if args.check:
        bad = [p for p, data in outputs.items() if not p.exists() or p.read_bytes() != data] + stale
        for p in bad:
            print(f"{p} 跟 scripts/build_exchange.py 對不上，請重跑產生器。")
        if not bad:
            print("exchange.snbt OK")
        return 1 if bad else 0
    UPLOADED.mkdir(parents=True, exist_ok=True)
    for p in stale:
        p.unlink()
    for p, data in outputs.items():
        p.write_bytes(data)
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
