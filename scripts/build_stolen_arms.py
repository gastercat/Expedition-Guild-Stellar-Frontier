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
- `config/ftbquests/quests/chapters/stolen_arms.snbt`：說明與六張特許券自選單。
  不要在遊戲裡用任務書編輯器改這一章。

格式來源：
- 戰利品表的 type 用 `minecraft:command`，不能用 `minecraft:chest`：車萬女僕會把 P 點
  加進每一張 chest 類型的表（見 `forge/engraving_exchange.mcfunction`）。
- 捲軸的 NBT 照 `createScroll` 在本機 server 產生的結果（irons_spellbooks 3.16.4）。
  Iron's 升級時要重新比對。
- 槍附一疊子彈：一個 entry 只能給一種物品，所以每把槍有自己的小表（兩個 pool）。
- `choice` reward 與 `table_data`：`VERIFIED_FORMATS.md`。

獎勵都加 `team_reward`：可重複的任務交一次只能領一份，不然每個隊友都能領。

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
    "&l公會特許券&r：收到 10 張，就能在這一頁照自己的職業直接挑一件。",
    "",
    "&l稀有軍械碎片&r：第 6 章的失竊軍械、焰魔和獄髓巨獸偶爾會掉。湊滿 3 枚，拿在手上按右鍵，會拼出一件稀有軍械。三個職業混在一起抽，沒有保底，軍械部概不退換。",
]


# 討伐令：(章節, 前置, 門, 星輝幣, 標題, 說明)
WARRANTS = [
    (5, CH5_DONE, "ch5_stolen_arms", 10, "討伐令：失竊軍械 · 叛焰", [
        "前三波是搶匪、弩手，和跟著叛逃的術士。最後出來的是提洛斯，很久以前開門放敵人進來的那位。當年的審問紀錄只有一句話：他說有人在敲門。牠會揮鐮刀、撒一地火焰匕首，還會叫騎士出來幫忙；血掉到一半會放一次大招，離遠一點。",
        "",
        "交 10 枚星輝幣領一張，照申請當下、隊伍在線的人數發。打贏固定有一個第 5 章的戰備箱、一張特許券和一枚叛焰魂燼，人多的門給雙份。找平坦的空地開，附近沒人打牠的話，牠等一分多鐘就會自己走掉。"]),
    (6, CH6_DONE, "ch6_stolen_arms", 15, "討伐令：失竊軍械 · 徘徊者", [
        "搶匪把剩下的箱子藏得很好，可惜藏在一頭吃鐵的東西旁邊。徘徊者會用碎肉鋸橫掃，也會掃雷射、放追蹤飛彈。雷射扣的是最大生命的比例，血再厚都會痛，看到牠站定就躲。",
        "",
        "交 15 枚星輝幣領一張。打贏固定有一個第 6 章的戰備箱、一張特許券和一組徘徊者供彈機，四分之一機率多一枚稀有軍械碎片，人多的門給雙份。工程部想知道這東西是誰造的，目前沒有人答得出來。"]),
]


def build_warrants(intro):
    blocks = []
    for i, (chapter, done, gate, coins, title, text) in enumerate(WARRANTS):
        desc = ", ".join(json.dumps(line, ensure_ascii=False) for line in text)
        deps = f'"{intro}"' if chapter == 5 else f'"{intro}", "{done}"'
        blocks.append(f'''		can_repeat: true
		dependencies: [{deps}]
		description: [{desc}]
		icon: "egsf:arms_crate_ch{chapter}"
		id: "{new_id(0, i + 1)}"
		rewards: [{{
			command: "egsf_warrant {gate}"
			elevate_perms: true
			icon: {{Count:1,id:"gateways:gate_pearl",tag:{{gateway:"egsf:{gate}"}}}}
			id: "{new_id(0, i + 1, 1)}"
			team_reward: true
			title: "領取討伐令"
			type: "command"
		}}]
		shape: "gear"
		size: 1.4d
		tasks: [{{
			consume_items: true
			count: {coins}L
			id: "{new_id(0, i + 1, 2)}"
			item: "egsf:star_coin"
			title: "交 {coins} 枚星輝幣"
			type: "item"
		}}]
		title: "{title}"
		x: {-2.4 + i * 4.8:.1f}d
		y: -1.4d
''')
    return blocks


# 打造：(章節前置, 槍, 標題, 說明, [(物品, 數量, 名稱)])
FORGE = [
    (CH5_DONE, gun("egsf:dual_mac10", "BURST", 60, "daffas_arsenal:acp45", "燼魂雙誓 · 叛焰", ["#8B8A96", "#2FD3E6", "#E6FFFF"], [
        "立過兩次誓，背叛過一次。", "提洛斯倒下之後，火變成了青色，", "公會把它封進槍裡，免得它又去開誰家的門。"]),
     "軍械部：燼魂雙誓 · 叛焰", [
        "追回來的軍械裡有一對被火燒過的衝鋒槍，原本要報廢。槍匠說裡面那團火還沒死透，再餵幾次就會認主。帶 4 枚叛焰魂燼過來，一手一把帶走。",
        "",
        "它只吃專屬的 .45 子彈，第一疊公會出。之後用子彈線改裝：六個 .45 彈殼、一小撮火藥加一塊靈魂沙（或靈魂土），做十二發。這張單可以重複交，隊上每個銃士都能有一對。銃士的星紋也刻得上去。"],
     [("egsf:soulfire_ember", 4, "叛焰魂燼")]),
    (CH6_DONE, gun("egsf:mg3", "AUTO", 100, "tacz:308", "熔獄機樞 · 轟鳴", ["#D9A24A", "#FF6A1F", "#B3261A"], [
        "獄髓的熔岩還在裡面滾。", "徘徊者背著它吞掉半座軍械庫，", "槍托上那三道爪痕是牠不肯放手時留的。"]),
     "軍械部：熔獄機樞 · 轟鳴", [
        "徘徊者把公會的機槍裝在自己背上用，保養得比我們還好。工程部長把拆下來的零件排了一整桌，越拆越興奮，直到發現上面的編號比公會還老。要裝回人能扛的樣子，得有 4 組供彈機，再加 8 個動力熔岩電池。獄髓巨獸身上的電池，做完胸甲應該還剩一堆。",
        "",
        "一條彈鏈一百發，換彈要八秒，換之前先找人擋著。銃士的星紋也刻得上去。這張單可以重複交。"],
     [("egsf:prowler_feeder", 4, "徘徊者供彈機"), ("cataclysm:lava_power_cell", 8, "動力熔岩電池")]),
]


def build_forge():
    blocks = []
    for i, (done, item, title, text, costs) in enumerate(FORGE):
        slot = 3 + i
        # 前置不能用討伐令：它可以重複，領完就重置成未完成，打造單會跟著鎖回去
        # （2026-12-15 Project Maintainer 遊戲內發現）。材料只有討伐令拿得到，已經擋得住。
        deps = f'"{new_id(slot=1)}"' + (f', "{done}"' if done != CH5_DONE else "")
        desc = ", ".join(json.dumps(line, ensure_ascii=False) for line in text)
        tasks = "}, {".join(f'''
			consume_items: true
			count: {count}L
			id: "{new_id(0, slot, 4 + n)}"
			item: "{cost}"
			title: "交出 {count} 個{name}"
			type: "item"
		''' for n, (cost, count, name) in enumerate(costs))
        blocks.append(f'''		can_repeat: true
		dependencies: [{deps}]
		description: [{desc}]
		hide_dependency_lines: true
		icon: {quest_item(item)}
		id: "{new_id(0, slot)}"
		rewards: [{{
			id: "{new_id(0, slot, 1)}"
			item: {quest_item(item)}
			team_reward: true
			type: "item"
		}}, {{
			count: {48 if "308" in item["ammo"] else 60}
			id: "{new_id(0, slot, 2)}"
			item: {{Count:1,id:"tacz:ammo",tag:{{AmmoId:"{item["ammo"]}"}}}}
			team_reward: true
			type: "item"
		}}]
		shape: "hexagon"
		size: 1.2d
		tasks: [{{
			id: "{new_id(0, slot, 3)}"
			stage: "eg.class.gunner"
			title: "公會認證：銃士"
			type: "gamestage"
		}}, {{{tasks}}}]
		title: "{title}"
		x: {-2.4 + i * 4.8:.1f}d
		y: 0.8d
''')
    return blocks


# 變形神兵的兩個型態，跟銃士的兩把槍並排：(章節前置, 圖示, 指令, 標題, 說明, 獎勵名稱)。
# 材料由 egsf_form 從領取的人身上收，條件不符就不收（eg_vanguard_forms_quests.js）。
FORMS = [
    (CH5_DONE, "scythe", "ch5_scythe", "鍛造部：殘月", [
        "提洛斯的鐮刀追回來了，上面那團青色的火誰也不敢碰。變形神兵倒是一口就吞了下去，還學會了牠的架式。帶 4 枚叛焰魂燼過來。",
        "",
        "&l殘月&r是鐮刀：每砍中一次，就在敵人身上留一個印記，最多五個。右鍵收割，把印記一次引爆，印記越多越痛，還會幫你回血。專門對付血厚的。",
        "",
        "材料從領取的人身上收，不夠就什麼都不收。四格滿了的話，到變形配置台把它換上來。"], "交 4 枚叛焰魂燼給鍛造部"),
    (CH6_DONE, "crossbow", "ch6_crossbow", "鍛造部：落日", [
        "徘徊者背上那排熔岩罐，工程部說拆下來會爆炸，鍛造部說那正好。帶 4 組供彈機和 8 個動力熔岩電池過來，變形神兵就能變成一把重弩。",
        "",
        "&l落日&r射的是爆裂箭，落在哪裡，太陽就落在哪裡。右鍵瞄準，R 換彈，不吃子彈。軍需處的「軍械部：落日箭匣」有釘箭、擴充、破甲三種箭匣可以換。",
        "",
        "材料從領取的人身上收，不夠就什麼都不收。它沒有耐久，要先變回別的型態才能修。"], "交供彈機和電池給鍛造部"),
]


def build_forms():
    blocks = []
    for i, (done, form, job, title, text, reward) in enumerate(FORMS):
        slot = 5 + i
        deps = f'"{new_id(slot=1)}"' + (f', "{done}"' if done != CH5_DONE else "")
        desc = ", ".join(json.dumps(line, ensure_ascii=False) for line in text)
        icon = f'{{Count:1,id:"egsf:triform_{form}",tag:{{EgTier:"C"}}}}'
        blocks.append(f'''		can_repeat: true
		dependencies: [{deps}]
		description: [{desc}]
		hide_dependency_lines: true
		icon: {icon}
		id: "{new_id(0, slot)}"
		rewards: [{{
			auto: "disabled"
			command: "egsf_form {job}"
			elevate_perms: true
			icon: {icon}
			id: "{new_id(0, slot, 1)}"
			title: "{reward}"
			type: "command"
		}}]
		shape: "hexagon"
		size: 1.2d
		tasks: [{{
			id: "{new_id(0, slot, 2)}"
			stage: "eg.class.vanguard"
			title: "公會認證：前鋒"
			type: "gamestage"
		}}, {{
			id: "{new_id(0, slot, 3)}"
			title: "材料都帶在身上了"
			type: "checkmark"
		}}]
		title: "{title}"
		x: {-4.4 + i * 8.8:.1f}d
		y: 0.8d
''')
    return blocks


# 奧術師的兩件，排在中間：(章節前置, 物品, 標題, 說明, (材料, 數量, 名稱))。
# 沒有熔岩電池：外觀是奧術驅動的，不用熔岩（docs/design/11 §6）。
RELICS = [
    (CH5_DONE, "egsf:soul_lantern", "奧術院：長夜守燈 · 歸魂", [
        "提洛斯開門的那天晚上，有一整班守夜的人沒有回來。後來發現他們沒走遠，只是找不到路。奧術院做了一盞燈，想帶他們回家，結果他們說不急，先幫你擋一下。帶 4 枚叛焰魂燼過來，裡面還有幾位等著上班。",
        "",
        "拿著它施法，會點亮一縷魂，最多六縷。你或 12 格內的隊友挨打時，魂會飛過去擋一下，然後熄滅。想主動出擊就&l蹲下按右鍵&r，把魂全部放出去，不用擔心，過一會兒他們會自己回來打卡。",
        "",
        "右鍵可以直接施法。燈收起來，或太久沒施法，魂就會散。這張單可以重複交。"],
     ("egsf:soulfire_ember", 4, "叛焰魂燼")),
    (CH6_DONE, "egsf:prowler_turret", "奧術院：獸鳴哨衛 · 齊鳴", [
        "徘徊者背上那門砲，拆下來之後還會自己找東西瞄準。工程部說那是殘留電流，奧術院說那是殘留脾氣，兩邊吵了一個下午，最後決定幫它裝三隻腳。帶 4 組供彈機過來，它現在吃魔力，不吃鐵了，應該吧。",
        "",
        "對著平坦的地面按&l右鍵&r放下，它會守一分鐘，自己射附近的怪。在它 12 格內用法術書施法就是裝彈，八格燈全亮就齊射飛彈，隊上其他奧術師也能幫忙裝。&l蹲下按右鍵&r收回。",
        "",
        "一個人一座，走太遠它會自己收工。很適合守城。這張單可以重複交。"],
     ("egsf:prowler_feeder", 4, "徘徊者供彈機")),
]


def build_relics():
    blocks = []
    for i, (done, item, title, text, (cost, count, name)) in enumerate(RELICS):
        slot = 7 + i
        deps = f'"{new_id(slot=1)}"' + (f', "{done}"' if done != CH5_DONE else "")
        desc = ", ".join(json.dumps(line, ensure_ascii=False) for line in text)
        blocks.append(f'''		can_repeat: true
		dependencies: [{deps}]
		description: [{desc}]
		hide_dependency_lines: true
		icon: "{item}"
		id: "{new_id(0, slot)}"
		rewards: [{{
			id: "{new_id(0, slot, 1)}"
			item: "{item}"
			team_reward: true
			type: "item"
		}}]
		shape: "hexagon"
		size: 1.2d
		tasks: [{{
			id: "{new_id(0, slot, 2)}"
			stage: "eg.class.arcanist"
			title: "公會認證：奧術師"
			type: "gamestage"
		}}, {{
			consume_items: true
			count: {count}L
			id: "{new_id(0, slot, 3)}"
			item: "{cost}"
			title: "交出 {count} 個{name}"
			type: "item"
		}}]
		title: "{title}"
		x: {-0.8 + i * 1.6:.1f}d
		y: 0.8d
''')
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
    blocks += build_warrants(intro) + build_forge() + build_forms() + build_relics()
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
            deps = f'"{intro}"' if chapter == 5 else f'"{intro}", "{done}"'
            blocks.append(f'''		can_repeat: true
		dependencies: [{deps}]
		description: ["不想賭運氣的，10 張公會特許券換一件第 {chapter} 章的{name}{what}，款式自己挑。{tail}這張單可以一直交。", "", "券是從隊伍裡按交出的那個人身上收的，所以請要領的人自己交、自己領。"]
		hide_dependency_lines: true
		icon: {quest_item(items[0])}
		id: "{new_id(chapter, col + 1)}"
		rewards: [{{
			id: "{new_id(chapter, col + 1, 1)}"
			table_data: {{
				rewards: [{{{rewards}}}]
			}}
			team_reward: true
			title: "挑一件第 {chapter} 章的{name}{what}"
			type: "choice"
		}}]
		shape: "hexagon"
		size: 1.2d
		tasks: [{{
			id: "{new_id(chapter, col + 1, 2)}"
			stage: "eg.class.{cls}"
			title: "公會認證：{name}"
			type: "gamestage"
		}}, {{
			consume_items: true
			count: {VOUCHERS}L
			id: "{new_id(chapter, col + 1, 3)}"
			item: "egsf:arms_voucher"
			title: "交出 {VOUCHERS} 張公會特許券"
			type: "item"
		}}]
		title: "特許券：{name}（第 {chapter} 章）"
		x: {(col - 1) * 2.4:.1f}d
		y: {3.0 + row * 2.0:.1f}d
''')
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
