#!/usr/bin/env python3
"""產生「失竊軍械」的獎勵：戰備箱與稀有混池的戰利品表，以及特許券的任務章節。

設計與定案數值見 `docs/design/11` §5（Project Maintainer，2026-12-14）。同一把
武器會出現在開箱、特許券自選和混池，所以清單與數值只寫在這裡，改完重跑：

    python3 scripts/build_stolen_arms.py

`--check` 只比對、不寫檔，對不上就 exit 1（CI 會跑）。

產生：
- `kubejs/data/egsf/loot_tables/stolen_arms/`：`crate_ch5`、`crate_ch6`、`rare` 先抽職業
  （三職業各三分之一），再進 `<箱>/<職業>` 抽一項。開箱的是
  `kubejs/server_scripts/eg_stolen_arms.js`。
- `config/ftbquests/quests/chapters/stolen_arms.snbt`：書上看得到的只有三題（說明與兩隻頭目，
  頭目那兩題等 `eg.forged.arms_ch5`／`arms_ch6` 這兩個 tag）。其餘十二題看不見也不會完成，
  只是價錢與獎勵的清單：討伐令與特許券由討伐課長發（`eg_arms_desk.js`），打造由老師傅做
  （`eg_forge_orders.js`），兩支都從這裡讀（Project Maintainer，2026-12-25）。
  不要在遊戲裡用任務書編輯器改這一章。

格式來源：
- 戰利品表的 type 用 `minecraft:command`，不能用 `minecraft:chest`：車萬女僕會把 P 點
  加進每一張 chest 類型的表（見 `forge/engraving_exchange.mcfunction`）。
- 捲軸的 NBT 照 `createScroll` 在本機 server 產生的結果（irons_spellbooks 3.16.4）。
  Iron's 升級時要重新比對。
- 槍附一疊子彈：一個 entry 只能給一種物品，所以每把槍有自己的小表（兩個 pool）。
- `choice` reward 與 `table_data`：`VERIFIED_FORMATS.md`。

任務 ID 由章節、職業和清單裡的序號組成：新武器加在那個職業清單的最後面，不要插在中間。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LOOT = Path("kubejs/data/egsf/loot_tables/stolen_arms")
QUESTS = Path("config/ftbquests/quests/chapters/stolen_arms.snbt")

CHAPTER_ID = "4000000000000006"
GROUP_ID = "6F00000000000002"  # 公會設施
NEVER = "4F00000000000320"  # 永遠不會完成，藏任務用（scripts/build_contracts.py）
CH5_DONE = "5D00000000000001"  # 終章：災變與龍
CH6_DONE = "6D10000000000015"  # 終章：龍族的回應
VOUCHERS = 10
AMMO_COUNT = 60  # 一疊；彈種的堆疊上限比較小時，只會給到上限（.308 是 48、狙擊彈 30）

CLASSES = {"vanguard": "前鋒", "gunner": "銃士", "arcanist": "奧術師"}


# ---- 清單

def sword(name, damage, speed):
    """Simply Swords：傷害寫在物品 NBT。攻速是原廠值，寫了 AttributeModifiers 就要一起寫。"""
    return {"id": f"simplyswords:{name}", "attrs": [
        ("minecraft:generic.attack_damage", damage, 0),
        ("minecraft:generic.attack_speed", speed, 0)]}


def plain(item):
    """Cataclysm：傷害在 config/cataclysm-common.toml，不認物品 NBT。"""
    return {"id": item}


def gun(gun_id, mode, rounds, ammo, name=None, stops=None, lore=()):
    """name、stops：漸層名稱與色票，跟公會神裝一樣寫在 display.Name；lang 檔只能單色。"""
    out = {"id": "tacz:modern_kinetic_gun", "gun": gun_id, "mode": mode, "rounds": rounds, "ammo": ammo}
    if name:
        out["display"] = {"Name": gradient(name, stops), "Lore": [
            text_json({"text": line, "color": stops[1] if i == 0 else "gray", "italic": True}) for i, line in enumerate(lore)]}
    return out


def text_json(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def gradient(text, stops):
    """每個字一個顏色，在 stops（#RRGGBB）之間內插。"""
    rgb = [[int(s[i:i + 2], 16) for i in (1, 3, 5)] for s in stops]
    extra = []
    for i, char in enumerate(text):
        at = i / max(1, len(text) - 1) * (len(rgb) - 1)
        k = min(int(at), len(rgb) - 2)
        mix = [round(a + (b - a) * (at - k)) for a, b in zip(rgb[k], rgb[k + 1])]
        extra.append({"text": char, "color": "#%02X%02X%02X" % tuple(mix)})
    return text_json({"text": "", "italic": False, "extra": extra})


def scroll(spell, *levels):
    """levels：開箱時隨機一個等級，特許券給最高的。"""
    return {"id": "irons_spellbooks:scroll", "spell": f"irons_spellbooks:{spell}", "levels": levels}


CRATES = {
    5: {
        "vanguard": [
            sword("stormbringer", 18, -2.4), sword("whisperwind", 14, -2.0), sword("molten_edge", 15, -2.1),
            sword("arcanethyst", 23, -2.7), sword("watcher_claymore", 23, -2.8), plain("cataclysm:gauntlet_of_guard"),
            # 2026-12-20：變形神兵取代前鋒的任務武器後，留下六把放這裡（Project Maintainer）
            sword("soulpyre", 23, -2.8), sword("sunfire", 18, -2.4), sword("icewhisper", 22.5, -2.7)],
        "gunner": [
            gun("tacz:ump45", "AUTO", 25, "tacz:45acp"), gun("tacz:p90", "AUTO", 50, "tacz:57x28"),
            gun("tacz:vector45", "AUTO", 20, "tacz:45acp"), gun("tacz:ak12", "AUTO", 30, "tacz:545x39"),
            gun("tacz:g36k", "AUTO", 30, "tacz:556x45"), gun("tacz:hk416d", "AUTO", 30, "tacz:556x45"),
            gun("tacz:spr15hb", "SEMI", 15, "tacz:556x45")],
        "arcanist": [scroll(s, 4, 5) for s in (
            "fire_arrow", "icicle", "volt_strike", "wisp", "poison_arrow", "fang_ward", "oakskin", "shield")],
    },
    6: {
        "vanguard": [
            sword("soulrender", 22, -2.4), sword("wickpiercer", 18, -2.1), sword("stars_edge", 17, -2.0),
            plain("cataclysm:gauntlet_of_maelstrom"), plain("cataclysm:the_incinerator"), plain("cataclysm:soul_render"),
            # 爐火巨錘每秒不到一下，單發超過 28 才有同章的 DPS
            sword("awakened_lichblade", 28, -2.8), sword("thunderbrand", 27.5, -2.7), sword("hearthflame", 42, -3.2)],
        "gunner": [
            gun("daffas_arsenal:ak472nd", "AUTO", 30, "tacz:762x39"), gun("daffas_arsenal:hk417", "AUTO", 20, "tacz:308"),
            gun("tacz:hcar", "AUTO", 20, "tacz:30_06"), gun("tacz:mk14", "AUTO", 10, "tacz:308"),
            gun("tacz:pkm", "AUTO", 75, "tacz:762x54"), gun("tacz:rpk", "AUTO", 40, "tacz:762x39")],
        # 火球術與影斬上限 5 級，法術反制上限 1 級
        "arcanist": [scroll("fireball", 5)] + [scroll(s, 6, 7) for s in (
            "ball_lightning", "ice_spikes", "ice_tomb", "ray_of_siphoning", "blood_needles")]
            + [scroll("shadow_slash", 5), scroll("counterspell", 1), scroll("guiding_bolt", 6, 7)],
    },
}

RARE = {
    "vanguard": [sword("tempest", 24, -2.5), sword("caelestis", 28, -2.9)],
    "gunner": [gun("tacz:ai_awp", "SEMI", 5, "tacz:338"), gun("tacz:m107", "SEMI", 10, "tacz:50bmg"),
               gun("tacz:m95", "SEMI", 5, "tacz:50bmg")],
    "arcanist": [
        {"id": "irons_spellbooks:blood_staff", "attrs": [
            ("minecraft:generic.attack_damage", 7, 0), ("minecraft:generic.attack_speed", -3.0, 0),
            ("irons_spellbooks:spell_power", 0.15, 1), ("irons_spellbooks:blood_spell_power", 0.2, 1),
            ("irons_spellbooks:summon_damage", 0.25, 1), ("irons_spellbooks:cooldown_reduction", 0.1, 1),
            ("irons_spellbooks:cast_time_reduction", 0.1, 1)]},
        scroll("summon_swords", 5)],
}


# ---- 物品 NBT

def tag_of(item, level=None):
    """SNBT，沒有 tag 的回傳 None。同一格只會有一個 modifier，UUID 固定就好。"""
    if "attrs" in item:
        mods = ",".join(
            f'{{Amount:{amount:.2f}d,AttributeName:"{name}",Name:"eg_stolen_arms_{i}",Operation:{op},'
            f'Slot:"mainhand",UUID:[I;{770001 + i},{88123 + i},{-99120 - i},{55310 + i}]}}'
            for i, (name, amount, op) in enumerate(item["attrs"]))
        return f"{{AttributeModifiers:[{mods}]}}"
    if "gun" in item:
        shown = ""
        if "display" in item:
            # json.dumps 的跳脫（\\"）跟 SNBT 的雙引號字串相同
            quote = lambda s: json.dumps(s, ensure_ascii=False)
            lore = ",".join(quote(line) for line in item["display"]["Lore"])
            shown = f',display:{{Name:{quote(item["display"]["Name"])},Lore:[{lore}]}}'
        return f'{{GunCurrentAmmoCount:{item["rounds"]},GunFireMode:"{item["mode"]}",GunId:"{item["gun"]}"{shown}}}'
    if "spell" in item:
        return (f'{{"irons_spellbooks:spell_container":{{data:[{{id:"{item["spell"]}",index:0,level:{level},'
                f'locked:1b}}],maxSpells:1,mustEquip:0b,spellWheel:0b}}}}')
    return None


def key_of(item):
    return (item.get("gun") or item.get("spell") or item["id"]).split(":")[1]


# ---- 戰利品表

def entry(item_id, tag=None, count=None, weight=None):
    out = {"type": "minecraft:item", "name": item_id}
    if weight:
        out["weight"] = weight
    functions = []
    if tag:
        functions.append({"function": "minecraft:set_nbt", "tag": tag})
    if count:
        # 一定要放在 set_nbt 後面：tacz:ammo 沒有 AmmoId 時堆疊上限是 1，會被截成 1 發（2026-12-14 本機探針）
        functions.append({"function": "minecraft:set_count", "count": count})
    if functions:
        out["functions"] = functions
    return out


def table(*pools):
    return {"type": "minecraft:command", "pools": [{"rolls": 1, "entries": p} for p in pools]}


def nested(name):
    return {"type": "minecraft:loot_table", "name": f"egsf:stolen_arms/{name}"}


def loot_files():
    files = {}

    def box(name, folder, pools):
        files[f"{name}.json"] = table([nested(f"{folder}/{cls}") for cls in CLASSES])
        for cls in CLASSES:
            entries = []
            for item in pools[cls]:
                if "gun" in item:
                    ref = f"guns/{key_of(item)}"
                    files[f"{ref}.json"] = table(
                        [entry(item["id"], tag_of(item))],
                        [entry("tacz:ammo", f'{{AmmoId:"{item["ammo"]}"}}', AMMO_COUNT)])
                    entries.append(nested(ref))
                elif "spell" in item:
                    # 每個法術的總權重都是 2，等級多的不會比較容易抽到
                    for level in item["levels"]:
                        entries.append(entry(item["id"], tag_of(item, level), weight=2 // len(item["levels"])))
                else:
                    entries.append(entry(item["id"], tag_of(item), weight=2))
            files[f"{folder}/{cls}.json"] = table(entries)

    for chapter, pools in CRATES.items():
        box(f"crate_ch{chapter}", f"ch{chapter}", pools)
    box("rare", "rare", RARE)
    return {LOOT / name: json.dumps(data, indent=2) + "\n" for name, data in files.items()}


# ---- 任務章節

def new_id(chapter=0, cls=0, slot=0):
    """5B 開頭。slot：0 任務本身、1–4 task 與 reward、16 起是清單裡的武器。"""
    return f"5B{chapter:08X}{cls:02X}{slot:04X}"


def quest_item(item):
    tag = tag_of(item, max(item["levels"]) if "levels" in item else None)
    return f'{{Count:1,id:"{item["id"]}"' + (f",tag:{tag}" if tag else "") + "}"


INTRO = [
    "公會押送中的一批軍械被人搶了，而且鎖是從裡面打開的。值夜班的管理員說，那天晚上有人敲門，敲得很有規律，他就去開了。外面沒有人，他到現在還堅持有。公會後來把他調去白天班。討伐課找到兩條線索：一條通往一個早該死掉的叛徒，一條通往一頭到處吞鐵的機械獸。打贏就能把箱子搬回來，誰搬回來的就歸誰開。",
    "",
    "&l公會戰備箱&r：拿在手上按右鍵打開。裡面是哪個職業的裝備要看運氣，三個職業機會一樣，抽到用不到的可以拿去交易所賣。箱子本身也能賣。",
    "",
    "&l公會特許券&r：收到 10 張，就能找討伐課長照自己的職業直接挑一件。",
    "",
    "&l稀有軍械碎片&r：第 6 章的失竊軍械、焰魔和獄髓巨獸偶爾會掉。湊滿 3 枚，拿在手上按右鍵，會拼出一件稀有軍械。三個職業混在一起抽，沒有保底，軍械部概不退換。",
    "",
    "&6討伐令找討伐課長申請，頭目身上的材料找老師傅打成武器。&r",
]


# 討伐令：(章節, 前置, 門, 星輝幣, 標題, 說明)
WARRANTS = [
    (5, CH5_DONE, "ch5_stolen_arms", 10, "叛焰討伐令", [
        "前三波是搶匪、弩手，和跟著叛逃的術士。最後出來的是提洛斯，很久以前開門放敵人進來的那位。當年的審問紀錄只有一句話：他說有人在敲門。牠會揮鐮刀、撒一地火焰匕首，還會叫騎士出來幫忙；血掉到一半會放一次大招，離遠一點。",
        "",
        "討伐令找討伐課長申請，10 枚星輝幣一張，照申請當下、隊伍在線的人數發。打贏固定有一個第 5 章的戰備箱、一張特許券和一枚叛焰魂燼，人多的門給雙份。找平坦的空地開，附近沒人打牠的話，牠等一分多鐘就會自己走掉。"]),
    (6, CH6_DONE, "ch6_stolen_arms", 15, "徘徊者討伐令", [
        "搶匪把剩下的箱子藏得很好，可惜藏在一頭吃鐵的東西旁邊。徘徊者會用碎肉鋸橫掃，也會掃雷射、放追蹤飛彈。雷射扣的是最大生命的比例，血再厚都會痛，看到牠站定就躲。",
        "",
        "討伐令找討伐課長申請，15 枚星輝幣一張。打贏固定有一個第 6 章的戰備箱、一張特許券和一組徘徊者供彈機，四分之一機率多一枚稀有軍械碎片，人多的門給雙份。工程部想知道這東西是誰造的，目前沒有人答得出來。"]),
]


# 藏起來的清單：價錢（要交的物品）與獎勵。前置有 NEVER，看不見也不會完成。
def listed(qid, deps, title, tip, icon, stage, costs, rewards, x, y):
    """costs：[(物品, 數量, 名稱)]；stage：哪個職業，None 是都可以。"""
    tasks = [f'''
			id: "{qid[:-2]}F0"
			stage: "eg.class.{stage}"
			title: "公會認證：{CLASSES[stage]}"
			type: "gamestage"
		'''] if stage else []
    tasks += [f'''
			consume_items: true
			count: {count}L
			id: "{qid[:-2]}F{n + 1:X}"
			item: "{cost}"
			title: "{count} 個{name}"
			type: "item"
		''' for n, (cost, count, name) in enumerate(costs)]
    return f'''		dependencies: [{", ".join(json.dumps(d) for d in [NEVER] + deps)}]
		description: [{json.dumps(tip, ensure_ascii=False)}]
		hide_dependency_lines: true
		hide_until_deps_visible: true
		icon: {icon}
		id: "{qid}"
		rewards: [{rewards}]
		shape: "circle"
		size: 0.9d
		tasks: [{{{"}, {".join(tasks)}}}]
		title: "{title}"
		x: {x:.1f}d
		y: {y:.1f}d
'''


# 書上的兩題：打贏頭目、拿材料打成武器。
BOSS_WEAPONS = {
    5: ["叛焰魂燼 4 枚，老師傅就能打出一件：前鋒的變形神兵學會 &l殘月&r，一把會留印記、收割回血的鐮刀；銃士拿到一對 &l燼魂雙誓 · 叛焰&r；奧術師拿到 &l長夜守燈 · 歸魂&r，魂會飛過去替隊友擋傷害。"],
    6: ["徘徊者供彈機 4 組，加上動力熔岩電池 8 個（奧術師不用），老師傅就能打出一件：前鋒的 &l落日&r，射爆裂箭的重弩；銃士的 &l熔獄機樞 · 轟鳴&r，一條彈鏈一百發；奧術師的 &l獸鳴哨衛 · 齊鳴&r，放在地上會自己射怪的砲台。"],
}


def build_bosses(intro):
    blocks = []
    for i, (chapter, done, gate, coins, title, text) in enumerate(WARRANTS):
        lines = text + ["", *BOSS_WEAPONS[chapter], "", "&6討伐令找討伐課長，打造找老師傅。&r"]
        deps = [intro] + ([done] if chapter == 6 else [])
        name = {5: "失竊軍械：叛焰", 6: "失竊軍械：徘徊者"}[chapter]
        blocks.append(f'''		dependencies: [{", ".join(json.dumps(d) for d in deps)}]
		description: [{", ".join(json.dumps(line, ensure_ascii=False) for line in lines)}]
		icon: "egsf:arms_crate_ch{chapter}"
		id: "{new_id(0, 9 + i)}"
		shape: "gear"
		size: 1.4d
		tasks: [{{
			id: "{new_id(0, 9 + i, 1)}"
			stage: "eg.forged.arms_ch{chapter}"
			title: "用頭目的材料打好一件武器"
			type: "gamestage"
		}}]
		title: "{name}"
		x: {-2.4 + i * 4.8:.1f}d
		y: -1.4d
''')
    return blocks


def build_warrants(intro):
    return [listed(new_id(0, i + 1), [intro] + ([done] if chapter == 6 else []), title,
                   {5: "頭目是提洛斯。一個第 5 章戰備箱、一張特許券和一枚叛焰魂燼，人多的門給雙份。找平坦的空地開。",
                    6: "頭目是徘徊者，看到牠站定就躲雷射。一個第 6 章戰備箱、一張特許券和一組供彈機，偶爾多一枚稀有軍械碎片，人多的門給雙份。"}[chapter],
                   f'"egsf:arms_crate_ch{chapter}"', None, [("egsf:star_coin", coins, "星輝幣")], f'''{{
			command: "egsf_warrant {gate}"
			elevate_perms: true
			icon: {{Count:1,id:"gateways:gate_pearl",tag:{{gateway:"egsf:{gate}"}}}}
			id: "{new_id(0, i + 1, 1)}"
			title: "領取討伐令"
			type: "command"
		}}''', -2.4 + i * 4.8, 2.0)
            for i, (chapter, done, gate, coins, title, text) in enumerate(WARRANTS)]


# 打造，由老師傅做：(章節, 職業, 物品, 子彈, 標題, 說明, [(材料, 數量, 名稱)])。
# 前鋒的殘月與落日不在這裡，走 egsf_form（eg_vanguard_forms_quests.js）。
# 順序就是 ID（3、4 是銃士，7、8 是奧術師），不要改。
FORGE = {
    3: (5, "gunner", gun("egsf:dual_mac10", "BURST", 60, "daffas_arsenal:acp45", "燼魂雙誓 · 叛焰", ["#8B8A96", "#2FD3E6", "#E6FFFF"], [
        "立過兩次誓，背叛過一次。", "提洛斯倒下之後，火變成了青色，", "公會把它封進槍裡，免得它又去開誰家的門。"]),
        "燼魂雙誓 · 叛焰",
        "一手一把的衝鋒槍。只吃專屬的 .45 子彈，第一疊公會出，之後用子彈線改裝：六個 .45 彈殼、一小撮火藥加一塊靈魂沙，做十二發。刻得上星紋。",
        [("egsf:soulfire_ember", 4, "叛焰魂燼")]),
    4: (6, "gunner", gun("egsf:mg3", "AUTO", 100, "tacz:308", "熔獄機樞 · 轟鳴", ["#D9A24A", "#FF6A1F", "#B3261A"], [
        "獄髓的熔岩還在裡面滾。", "徘徊者背著它吞掉半座軍械庫，", "槍托上那三道爪痕是牠不肯放手時留的。"]),
        "熔獄機樞 · 轟鳴",
        "一條彈鏈一百發，換彈要八秒，換之前先找人擋著。編號比公會還老。刻得上星紋。",
        [("egsf:prowler_feeder", 4, "徘徊者供彈機"), ("cataclysm:lava_power_cell", 8, "動力熔岩電池")]),
    # 奧術師的沒有熔岩電池：外觀是奧術驅動的，不用熔岩（docs/design/11 §6）。
    7: (5, "arcanist", plain("egsf:soul_lantern"), "長夜守燈 · 歸魂",
        "拿著它施法會點亮一縷魂，最多六縷，你或 12 格內的隊友挨打時會飛過去擋。蹲下按右鍵，把魂全部放出去打怪。太久沒施法就會散。",
        [("egsf:soulfire_ember", 4, "叛焰魂燼")]),
    8: (6, "arcanist", plain("egsf:prowler_turret"), "獸鳴哨衛 · 齊鳴",
        "對平地按右鍵放下，守一分鐘。在它 12 格內用法術書施法就是裝彈，八格燈全亮就齊射飛彈。蹲下按右鍵收回，一人一座。",
        [("egsf:prowler_feeder", 4, "徘徊者供彈機")]),
}


def build_forge(intro):
    blocks = []
    for n, (slot, (chapter, cls, item, title, tip, costs)) in enumerate(FORGE.items()):
        rewards = f'''{{
			id: "{new_id(0, slot, 1)}"
			item: {quest_item(item)}
			type: "item"
		}}'''
        if "ammo" in item:
            rewards += f''', {{
			count: {48 if "308" in item["ammo"] else 60}
			id: "{new_id(0, slot, 2)}"
			item: {{Count:1,id:"tacz:ammo",tag:{{AmmoId:"{item["ammo"]}"}}}}
			type: "item"
		}}'''
        blocks.append(listed(new_id(0, slot), [intro] + ([CH6_DONE] if chapter == 6 else []), title, tip,
                             quest_item(item), cls, costs, rewards, -2.4 + n * 1.6, 3.6))
    return blocks


def build_quests():
    intro = new_id(slot=1)
    desc = ", ".join(json.dumps(line, ensure_ascii=False) for line in INTRO)
    blocks = [f'''		dependencies: ["{CH5_DONE}"]
		description: [{desc}]
		icon: "egsf:arms_crate_ch5"
		id: "{intro}"
		shape: "octagon"
		size: 1.6d
		tasks: [{{
			id: "{new_id(slot=2)}"
			title: "看過軍械部的公告"
			type: "checkmark"
		}}]
		title: "失竊軍械"
		x: 0.0d
		y: -3.4d
''']
    blocks += build_bosses(intro) + build_warrants(intro) + build_forge(intro)
    for row, (chapter, done) in enumerate(((5, CH5_DONE), (6, CH6_DONE))):
        for col, (cls, name) in enumerate(CLASSES.items()):
            items = CRATES[chapter][cls]
            rewards = "}, {".join(f'''
					id: "{new_id(chapter, col + 1, 16 + i)}"
					item: {quest_item(item)}
					type: "item"
				''' for i, item in enumerate(items))
            what = "捲軸" if cls == "arcanist" else "武器"
            tail = "捲軸給的是箱子裡開得到的最高等級。" if cls == "arcanist" else (
                "槍裡已經裝滿一個彈匣，備彈請自己準備。" if cls == "gunner" else "數值跟箱子開出來的一樣。")
            blocks.append(listed(
                new_id(chapter, col + 1), [intro] + ([done] if chapter == 6 else []), f"第 {chapter} 章的{name}{what}",
                f"10 張特許券換一件，款式自己挑。{tail}", quest_item(items[0]), cls, [("egsf:arms_voucher", VOUCHERS, "公會特許券")], f'''{{
			id: "{new_id(chapter, col + 1, 1)}"
			table_data: {{
				rewards: [{{{rewards}}}]
			}}
			title: "挑一件第 {chapter} 章的{name}{what}"
			type: "choice"
		}}''', (col - 1) * 1.6, 5.2 + row * 1.6))
    body = "\t}, {\n".join(blocks)
    return f'''{{
	default_hide_dependency_lines: false
	default_quest_shape: ""
	filename: "stolen_arms"
	group: "{GROUP_ID}"
	icon: "egsf:arms_crate_ch6"
	id: "{CHAPTER_ID}"
	order_index: 7
	quest_links: [ ]
	quests: [{{
{body}	}}]
	title: "失竊軍械"
}}
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = parser.parse_args()
    files = loot_files()
    files[QUESTS] = build_quests()
    stale = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    extra = [p for p in LOOT.rglob("*.json") if p not in files]
    if args.check:
        for p in stale + extra:
            print(f"FAIL: {p} 跟 scripts/build_stolen_arms.py 產生的內容不同，請重跑")
        if stale or extra:
            return 1
        print(f"PASS: {len(files)} 個失竊軍械檔案都是最新的")
        return 0
    for p, text in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    for p in extra:
        p.unlink()
    print(f"寫入 {len(files)} 個檔案")
    return 0


if __name__ == "__main__":
    sys.exit(main())
