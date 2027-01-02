#!/usr/bin/env python3
"""產生公會合約板與軍需處（`config/ftbquests/quests/chapters/contracts.snbt`、
`shop.snbt`、`quartermaster.snbt`）。

2026-12-24（Project Maintainer）：合約與商品只在櫃台辦（`eg_guild_npc.js`），`contracts.snbt`
與 `shop.snbt` 整章看不見。任務照樣在跑：進度、冷卻、前置都由 FTB Quests 記，櫃台只是
另一個畫面。**不能用 `always_invisible`**：`Reward#getAutoClaimType` 會把那種章節的獎勵改成
自動發放，任務一完成就重置，交貨時會繼續收下一疊。改成每一題都接在 `LOCK` 後面，配上
`hide_until_deps_visible`：`LOCK` 自己永遠看不見，由 `eg_guild_npc.js` 標成完成。看得到的 `quartermaster.snbt` 只剩入口和交易所入門。
描述會顯示在櫃台窗口裡，所以還是要寫。

合約板是「公會設施」底下的支線章節，跟遺物鑑定所並排。每個部門一排，
排頭是部門公告，後面是可重複的交貨合約，報酬是星輝幣（`egsf:star_coin`，
`kubejs/startup_scripts/eg_star_coin.js`）。2026-12-10 跟 Project Maintainer
定案：第一版只有交物品的合約，討伐課之後再加。

軍需處（2026-12-11）是花星輝幣的地方：交易所入門（2026-12-12 取代兌換櫃檯）
和商店。商店不賣合約板收的東西，避免兩邊來回套利；有戰力的商品用
`repeat_cooldown` 限購。三章共用同一個 ID 計數器。

這個檔案是唯一要手改的地方：改合約、改報酬、改商品都改下面的表，然後重跑：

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
import sys
from pathlib import Path

OUT = Path("config/ftbquests/quests/chapters/contracts.snbt")
QM_OUT = Path("config/ftbquests/quests/chapters/quartermaster.snbt")
SHOP_OUT = Path("config/ftbquests/quests/chapters/shop.snbt")
COIN = "egsf:star_coin"

# ID：章節 4000…，任務 41…，task 42…，reward 43…。開頭不能是 8–F：FTB Quests 用
# Long.parseLong(s, 16) 讀 ID，超出 signed long 會被換成隨機 ID（2026-12-12 改，原本是 C0…–C3…）。
CHAPTER_ID = "4000000000000001"
QM_CHAPTER_ID = "4000000000000002"
SHOP_CHAPTER_ID = "4000000000000008"
# 藏任務用的兩題。NEVER 看不見（`invisible`：完成前隱藏），也永遠不會完成；LOCK 接在它後面，
# 前置看不見就跟著看不見，但完成了，所以不擋後面的任務。
NEVER = "4F00000000000320"
LOCK = "4F00000000000321"
GROUP_ID = "6F00000000000002"  # 公會設施（chapter_groups.snbt）

# 合約板入口：Ch1「本部驗收：E 級」之後。
ENTRY_AFTER = "1A0000000000001B"

# 兌換櫃檯（2026-12-10，2026-12-11 搬到軍需處，2026-12-12 拆掉）：Lightman's Currency 的 ATM
# 換得開三種星輝幣（Project Maintainer 在遊戲裡確認），ATM 用鐵、玻璃片、紅石就做得出來，
# 櫃檯就多餘了。原本 4 個任務的 ID 還是照順序配掉、不再使用，後面商品的 ID 才不會移位。
RETIRED_EXCHANGES = 4

# 交易所入門（2026-12-12，Project Maintainer 同意的五步）：Lightman's 自帶的說明書只講錢包
# 和交易規則，沒教拍賣和玩家交易，所以在軍需處上方排一列教學。物品任務不收走東西，
# 拿在背包裡就算完成。拍賣那一步原本等 Ch3（交易終端要終界之眼），2026-12-12 Project Maintainer
# 決定拍賣所一開始就開放，改成做拍賣台。
# (標題, 圖示, 任務: ("advancement", 進度, 說明) 或 ("check", 說明), 報酬星輝幣, 額外前置, 描述)
TUTORIAL = [
    ("交易所入門：錢包", "lightmanscurrency:wallet_copper",
     ("advancement", "egsf:guild/has_wallet", "背包裡有一個錢包"), 1, None,
     "星輝幣多了很佔格子，做個錢包裝起來。錢包裡的錢在 ATM、玩家商店和拍賣所都能直接付，"
     "背包左邊會多一個錢包欄，放進去就不佔格子了。"),
    ("交易所入門：ATM", "lightmanscurrency:atm",
     ("advancement", "egsf:guild/has_atm", "背包裡有一台 ATM"), 1, None,
     "鐵、玻璃片和紅石就做得出來。打開 ATM 可以換開或湊整星輝幣、白金、星界三種面額，"
     "也可以把錢存進銀行帳戶，出門打 Boss 就不怕死掉噴錢。"),
    ("交易所入門：面對面交易", "minecraft:player_head",
     ("check", "跟夥伴交易過一次"), 1, None,
     "想跟隊友換東西，在聊天框打 /lctrade 對方的名字，對方點聊天框裡的訊息接受。"
     "兩邊各放要給的東西和錢，雙方都按確認才會成交，誰也坑不了誰。交易完回來打勾。"),
    ("交易所入門：開店", "lightmanscurrency:vending_machine",
     ("advancement", "egsf:guild/has_trader", "背包裡有一台販賣機或展示櫃"), 2, None,
     "人不在線上也能做生意：做一台販賣機擺好，右鍵打開，把貨放進庫存，"
     "在交易分頁設好每一格的價格。別人投錢就自動成交，錢存在機器裡，回來再收。"
     "幫它裝一個網路升級，商品還會出現在大家的交易終端上。"),
    ("交易所入門：拍賣所", "lightmanscurrency:auction_stand_oak",
     ("advancement", "egsf:guild/has_auction_stand", "背包裡有一座拍賣台"), 1, None,
     "拍賣台用木頭和玻璃就做得出來，右鍵打開就是全伺服器共用的拍賣所："
     "可以看所有人刊登的拍賣、出價，或是自己上架。上架要付 1 枚星輝幣，成交時公會抽 5%。"
     "好東西丟拍賣，小東西直接面對面交易就好。之後用終界之眼做一台交易終端，"
     "走到哪都能逛拍賣所，還有裝了網路升級的店。"),
]

# 軍需處商店（2026-12-11，Project Maintainer 同意的方向：用現有 mod 的東西開店，
# 附魔 mod 另外評估）。章節的前置任務：
CH1 = "1A0000000000001B"  # 本部驗收：E 級
CH2 = "2A0000000000001D"  # 四個部門都點頭了
CH3 = "3C00000000000001"  # 討伐：Naga
CH4 = "4D00000000000001"  # 討伐完成：死者之王
CH5 = "5D00000000000001"  # 終章：遠征公會
CH6 = "6D10000000000015"  # 終章：龍族的回應
RELIC_BASIC_TABLE = "7998392938210001057L"  # 遺物鑑定所的基本池

def attachment_icon(attachment_id: str) -> str:
    """帶 NBT 的 TaCZ 配件圖示，寫法照 1.snbt 的子彈圖示（單行 SNBT，不加引號）。"""
    return '{Count:1,id:"tacz:attachment",tag:{AttachmentId:"' + attachment_id + '"}}'


# 商品的獎勵：("item", 物品, 數量) / ("ammo", AmmoId, 發數) / ("attachment", AttachmentId)
# / ("choice", [AttachmentId…], 選單標題)
# / ("book", 附魔, 等級, 名稱)
# / ("scroll", 法術, 等級, 名稱) / ("random", 獎池)
# 商品：(標題, 圖示, 價格, 開放的前置, 前置的說明, 獎勵, 冷卻秒數, 描述)
SHOP = [
    ("補給課", "waystones:return_scroll",
     "軍需處的日常補給。金蘋果和遺物鑑定有限購，其他的錢夠就能買。帳本上有六份補給一直沒有結案，每個月照樣多備六份，誰問都說是盤點誤差。", [
         ("回城卷軸 ×2", "waystones:return_scroll", 2, CH1, "Ch1",
          ("item", "waystones:return_scroll", 2), 0,
          "遠征被圍住的時候，撕一張就回本部。"),
         # 2026-12-21（Project Maintainer）：16 瓶 3 枚改成 32 瓶 5 枚
         ("經驗瓶 ×32", "minecraft:experience_bottle", 5, CH1, "Ch1",
          ("item", "minecraft:experience_bottle", 32), 0,
          "修裝備、上附魔都用得到。"),
         ("傳送卷軸", "waystones:warp_scroll", 4, CH2, "Ch2",
          ("item", "waystones:warp_scroll", 1), 0,
          "可以傳到任何一座你啟動過的 Waystone，據點之間跑腿用。"),
         ("金蘋果 ×2", "minecraft:golden_apple", 6, CH3, "Ch3",
          ("item", "minecraft:golden_apple", 2), 1200,
          "打 Boss 的保命糧。公會的存量有限，一個遊戲日只賣一次。"),
         ("遺物鑑定：基本池", "minecraft:item_frame", 20, CH3, "Ch3",
          ("random", RELIC_BASIC_TABLE), 3600,
          "沒有獎章也能鑑定一次，抽的是銅討伐獎章那個基本池。鑑定師很忙，三個遊戲日只接一次。"),
     ]),
    ("背包工坊", "sophisticatedbackpacks:magnet_upgrade",
     "Sophisticated Backpacks 的升級，自己做得出來，在這裡買省得跑材料。", [
         ("磁吸升級", "sophisticatedbackpacks:magnet_upgrade", 4, CH1, "Ch1",
          ("item", "sophisticatedbackpacks:magnet_upgrade", 1), 0,
          "附近掉在地上的東西會自己飛進背包。"),
         ("自動進食升級", "sophisticatedbackpacks:feeding_upgrade", 4, CH1, "Ch1",
          ("item", "sophisticatedbackpacks:feeding_upgrade", 1), 0,
          "肚子餓了背包會自己餵你，打 Boss 不用分心吃東西。"),
         ("進階磁吸升級", "sophisticatedbackpacks:advanced_magnet_upgrade", 10, CH3, "Ch3",
          ("item", "sophisticatedbackpacks:advanced_magnet_upgrade", 1), 0,
          "範圍更大，還能設定要吸哪些東西。"),
         ("進階自動進食升級", "sophisticatedbackpacks:advanced_feeding_upgrade", 10, CH3, "Ch3",
          ("item", "sophisticatedbackpacks:advanced_feeding_upgrade", 1), 0,
          "可以設定吃什麼、什麼時候吃。"),
     ]),
    ("軍械部：第一課", "minecraft:enchanted_book",
     "軍械改裝第一課的附魔書，公會核發，鐵砧上跟槍合在一起。換了新槍要重新上附魔的時候來這裡補。", [
         ("空尖彈 II", "minecraft:enchanted_book", 8, CH3, "Ch3",
          ("book", "enchanted_arsenal:hollow_point", 2, "附魔書：空尖彈 II"), 0, "對沒穿護甲的目標更痛。"),
         ("淬毒", "minecraft:enchanted_book", 8, CH3, "Ch3",
          ("book", "enchanted_arsenal:poison_tipped", 1, "附魔書：淬毒"), 0, "子彈帶毒。"),
         ("輕量化", "minecraft:enchanted_book", 8, CH3, "Ch3",
          ("book", "enchanted_arsenal:lightweight", 1, "附魔書：輕量化"), 0, "拿著槍走得比較快。"),
         ("照明", "minecraft:enchanted_book", 8, CH3, "Ch3",
          ("book", "enchanted_arsenal:illuminating", 1, "附魔書：照明"), 0, "打中的目標會發光。"),
     ]),
    ("軍械部：第二課", "minecraft:enchanted_book",
     "軍械改裝第二課的附魔書，公會核發。", [
         ("穿甲 III", "minecraft:enchanted_book", 12, CH4, "Ch4",
          ("book", "enchanted_arsenal:armour_piercing", 3, "附魔書：穿甲 III"), 0, "專打有護甲的目標。"),
         ("燃燒彈", "minecraft:enchanted_book", 12, CH4, "Ch4",
          ("book", "enchanted_arsenal:enflamed", 1, "附魔書：燃燒彈"), 0, "打中會著火。"),
         ("震撼彈", "minecraft:enchanted_book", 12, CH4, "Ch4",
          ("book", "enchanted_arsenal:shell_shock", 1, "附魔書：震撼彈"), 0, "打中會讓目標暈頭轉向。"),
         ("重裝 II", "minecraft:enchanted_book", 12, CH4, "Ch4",
          ("book", "enchanted_arsenal:juggernaught", 2, "附魔書：重裝 II"), 0, "拿著槍比較不容易被打退。"),
     ]),
    ("奧術院：基礎進修", "irons_spellbooks:scroll",
     "第 1 章的三個法術的 2 級捲軸。刻進法術書，會取代原本的 1 級。", [
         ("治療術 II", "irons_spellbooks:scroll", 6, CH2, "Ch2",
          ("scroll", "irons_spellbooks:heal", 2, "捲軸：治療術 II"), 0, "補得更多。"),
         ("遲緩術 II", "irons_spellbooks:scroll", 6, CH2, "Ch2",
          ("scroll", "irons_spellbooks:slow", 2, "捲軸：遲緩術 II"), 0, "拖得更久。"),
         ("魔法飛彈 II", "irons_spellbooks:scroll", 6, CH2, "Ch2",
          ("scroll", "irons_spellbooks:magic_missile", 2, "捲軸：魔法飛彈 II"), 0, "打得更痛。"),
     ]),
    ("奧術院：進階進修", "irons_spellbooks:scroll",
     "第 3、4 章學到的法術的 2 級捲軸。刻進法術書，會取代原本的 1 級。", [
         ("火牆術 II", "irons_spellbooks:scroll", 10, CH4, "Ch4",
          ("scroll", "irons_spellbooks:wall_of_fire", 2, "捲軸：火牆術 II"), 0, "牆更長、燒得更久。"),
         ("召喚惱鬼 II", "irons_spellbooks:scroll", 10, CH4, "Ch4",
          ("scroll", "irons_spellbooks:summon_vex", 2, "捲軸：召喚惱鬼 II"), 0, "多叫一隻幫手。"),
         ("治愈之環 II", "irons_spellbooks:scroll", 10, CH4, "Ch4",
          ("scroll", "irons_spellbooks:healing_circle", 2, "捲軸：治愈之環 II"), 0, "範圍治療補得更多。"),
         ("雷鳴長槍 II", "irons_spellbooks:scroll", 10, CH4, "Ch4",
          ("scroll", "irons_spellbooks:lightning_lance", 2, "捲軸：雷鳴長槍 II"), 0, "打得更痛。"),
         ("刺骨寒風 II", "irons_spellbooks:scroll", 10, CH4, "Ch4",
          ("scroll", "irons_spellbooks:cone_of_cold", 2, "捲軸：刺骨寒風 II"), 0, "凍得更久。"),
         ("神聖守護 II", "irons_spellbooks:scroll", 10, CH4, "Ch4",
          ("scroll", "irons_spellbooks:fortify", 2, "捲軸：神聖守護 II"), 0, "護盾更厚。"),
     ]),
    ("藥劑櫃", "irons_spellbooks:oakskin_elixir",
     "奧術院調的戰鬥藥劑，三個職業都喝得到。", [
         ("橡木皮藥劑", "irons_spellbooks:oakskin_elixir", 2, CH2, "Ch2",
          ("item", "irons_spellbooks:oakskin_elixir", 1), 0, "皮膚像樹皮一樣硬，受到的傷害變少。"),
         ("閃避藥劑", "irons_spellbooks:evasion_elixir", 2, CH2, "Ch2",
          ("item", "irons_spellbooks:evasion_elixir", 1), 0, "有機會閃開攻擊。"),
         ("隱身藥劑", "irons_spellbooks:invisibility_elixir", 2, CH2, "Ch2",
          ("item", "irons_spellbooks:invisibility_elixir", 1), 0, "溜過去或撤退用。"),
         ("強效橡木皮藥劑", "irons_spellbooks:greater_oakskin_elixir", 5, CH4, "Ch4",
          ("item", "irons_spellbooks:greater_oakskin_elixir", 1), 0, "效果更強的橡木皮。"),
         ("強效閃避藥劑", "irons_spellbooks:greater_evasion_elixir", 5, CH4, "Ch4",
          ("item", "irons_spellbooks:greater_evasion_elixir", 1), 0, "效果更強的閃避。"),
     ]),
    # 2026-12-11（Project Maintainer 決定）：Apotheosis 的書架要公會印記才做得出來，
    # 附魔台能打多高就跟著章節走（kubejs/server_scripts/eg_shelf_seal_recipes.js）。
    # 一座滿級的附魔台要十幾座同一階的書架，所以一次賣 4 枚。印記和書架都能跟玩家交易。
    ("書架印記", "egsf:shelf_seal_tidefire",
     "Apotheosis 的附魔台要靠書架撐等級，地獄書架以上的書架配方都要一枚公會印記。印記照章節開放，一次 4 枚。", [
         ("熔潮印記 ×4", "egsf:shelf_seal_tidefire", 6, CH2, "Ch2",
          ("item", "egsf:shelf_seal_tidefire", 4), 0,
          "地獄書架、海洋書架用的。附魔台的上限從 30 級拉到 45 級，灌注之後再高一點。"),
         ("熾晶印記 ×4", "egsf:shelf_seal_blazecrystal", 10, CH3, "Ch3",
          ("item", "egsf:shelf_seal_blazecrystal", 4), 0,
          "熾焰、輝光地獄書架，水晶、海心海洋書架用的。附魔台的上限到 60 級。"),
         ("深淵印記 ×4", "egsf:shelf_seal_abyss", 14, CH4, "Ch4",
          ("item", "egsf:shelf_seal_abyss", 4), 0,
          "深淵書架、幽匿書架用的。幽匿書架還要伏守者的觸鬚。附魔台的上限到 80 級。"),
         ("終界印記 ×4", "egsf:shelf_seal_end", 20, CH5, "Ch5",
          ("item", "egsf:shelf_seal_end", 4), 0,
          "終界書架用的。附魔台的上限到 100 級，也就是 Apotheosis 的頂。"),
     ]),
    # 2026-12-11（Project Maintainer 決定）：前鋒的附魔附魔台本來就打得出來，上限跟著書架印記走，
    # 所以這裡賣的是「指定要哪一本」，等級壓在原版上限、低於那一章附魔台打得到的。
    # 冰刺、狂戰士之怒是 Apotheosis 的胸甲附魔（原本上限都是 3，IcyThornsEnchant／
    # BerserkersFuryEnchant#getMaxLevel），只賣低等級。狂戰士之怒每次發動自傷 2.5^等級
# （BerserkersFuryEnchant 的 Math.pow(2.5, level)），III 級一次 15.6，所以只賣 I。
    # 不賣：掃蕩之刃（Better Combat 改了橫掃）、反射／盾擊（只有長劍線拿盾）、
    # 生命修補（太強，也會搶走金錢修補的用途）。
    ("鍛造部：第一課", "minecraft:enchanted_book",
     "前鋒的附魔附魔台都打得出來，這裡賣的是不用碰運氣、指定要哪一本。等級不會超過那一章附魔台打得到的。", [
         ("鋒利 IV", "minecraft:enchanted_book", 6, CH2, "Ch2",
          ("book", "minecraft:sharpness", 4, "附魔書：鋒利 IV"), 0, "砍得更痛，什麼都砍。"),
         ("保護 III", "minecraft:enchanted_book", 6, CH2, "Ch2",
          ("book", "minecraft:protection", 3, "附魔書：保護 III"), 0, "什麼傷害都少吃一點。"),
         ("耐久 III", "minecraft:enchanted_book", 6, CH2, "Ch2",
          ("book", "minecraft:unbreaking", 3, "附魔書：耐久 III"), 0, "大傢伙揮一下就掉一格耐久，這本讓它撐久一點。"),
         ("火焰附加 II", "minecraft:enchanted_book", 8, CH3, "Ch3",
          ("book", "minecraft:fire_aspect", 2, "附魔書：火焰附加 II"), 0, "砍中的目標會著火。"),
     ]),
    ("鍛造部：第二課", "minecraft:enchanted_book",
     "站在最前面的人要的東西。胸甲的兩本是 Apotheosis 的附魔，附魔台很難打出來。", [
         ("鋒利 V", "minecraft:enchanted_book", 12, CH4, "Ch4",
          ("book", "minecraft:sharpness", 5, "附魔書：鋒利 V"), 0, "原版的頂，再上去要自己去附魔台打。"),
         ("保護 IV", "minecraft:enchanted_book", 12, CH4, "Ch4",
          ("book", "minecraft:protection", 4, "附魔書：保護 IV"), 0, "原版的頂，扛 Boss 的基本盤。"),
         ("冰刺 II", "minecraft:enchanted_book", 12, CH4, "Ch4",
          ("book", "apotheosis:icy_thorns", 2, "附魔書：冰刺 II"), 0, "胸甲用。打你的人會被凍慢，隊友比較好收尾。"),
         ("狂戰士之怒", "minecraft:enchanted_book", 16, CH5, "Ch5",
          ("book", "apotheosis:berserkers_fury", 1, "附魔書：狂戰士之怒"), 0,
          "胸甲用。挨打的時候會暴怒：自己先掉一顆多心，換來 25 秒的抗性、力量和速度，冷卻 45 秒。"),
     ]),
]

# 交易所入門之後才加的分類。ID 照順序配，加在 SHOP 裡會讓交易所入門整排位移
# （已領的星輝幣變成可以再領），所以這些的 ID 接在最後面。之後的新分類也加在這裡的最後。
SHOP_LATE = [
    # 2026-12-18（Project Maintainer 定，`11` §11）：彈藥組裝台拿掉後，5.56 以後的子彈靠 Create 子彈線。
    # 這裡是給單人或不想蓋工廠的銃士的保底，價格刻意比自己做貴，一個遊戲日只賣一次。
    # 對照：合約板 32 個 5.56 彈殼才付 2 枚。
    ("軍械部：保底彈藥", "tacz:ammo_box",
     "子彈線還沒蓋好，或是一個人顧不了工廠，先來這裡買一點撐著。價格比自己做貴很多，量也不多，"
     "軍械部的意思是：工廠還是要蓋。", [
         ("5.56 ×30", "createtaczauto:casing_556x_45mm", 4, CH4, "Ch4",
          ("ammo", "tacz:556x45", 30), 1200, "制式步槍一匣多一點，舊的 M16A4 也吃這個。"),
         ("7.62x54 ×20", "createtaczauto:casing_762x54", 5, CH5, "Ch5",
          ("ammo", "tacz:762x54", 20), 1200, "PKM 和舊的 SVD 用的。"),
         ("7.62x39 ×20", "createtaczauto:casing_762x_39mm", 5, CH5, "Ch5",
          ("ammo", "tacz:762x39", 20), 1200, "AK-47、RPK 和舊的 SKS 用的。"),
         (".308 ×20", "createtaczauto:casing_308", 5, CH5, "Ch5",
          ("ammo", "tacz:308", 20), 1200, "制式狙擊槍用的，舊的 SCAR Mk 20 也吃這個。"),
     ]),
    # 2026-12-18（Project Maintainer 定，`11` §11）：配件工作台不再做擴容彈匣與特殊彈藥，
    # 1 級彈匣只在這裡賣，2、3 級與特殊彈藥用 Create 序列組裝升級（kubejs/server_scripts/eg_tacz_mags.js）。
    # 配件一次買斷、可以轉給隊友，不設冷卻（`11` §11「配件」）。價格大約照舊工作台的材料多寡排。
    ("軍械部：擴容彈匣", attachment_icon("tacz:extended_mag_1"),
     "1 級擴容彈匣在這裡買。2、3 級要把前一級放上 Create 的序列組裝線，用機械手裝材料、壓製機壓好；"
     "3 級彈匣再上一次線，才做得出空尖彈這類特殊彈藥。彈匣和特殊彈藥共用同一格，只能裝一個。", [
         ("手槍與衝鋒槍彈匣", attachment_icon("tacz:light_extended_mag_1"), 3, CH4, "Ch4",
          ("attachment", "tacz:light_extended_mag_1"), 0, "制式手槍、衝鋒槍用的，舊的格洛克、MP5、M1911 也裝得上。"),
         ("霰彈槍彈匣", attachment_icon("tacz:shotgun_extended_mag_1"), 4, CH4, "Ch4",
          ("attachment", "tacz:shotgun_extended_mag_1"), 0, "制式霰彈槍用的，舊的 M870 也裝得上。"),
         ("步槍彈匣", attachment_icon("tacz:extended_mag_1"), 5, CH4, "Ch4",
          ("attachment", "tacz:extended_mag_1"), 0, "制式步槍、狙擊槍用的，舊的 M16A4、SKS、SCAR 也裝得上。"),
         ("狙擊槍彈匣", attachment_icon("tacz:sniper_extended_mag_1"), 6, CH4, "Ch4",
          ("attachment", "tacz:sniper_extended_mag_1"), 0, "AWP、M95、M107 這些失竊軍械開得出來的狙擊槍用的。SVD 沒有彈匣格，裝不上。"),
     ]),
    # 2026-12-19（Project Maintainer 定，`11` §11「配件」）：配件工作台整台拿掉
    # （kubejs/server_scripts/eg_tacz_attachments.js），配件只從這裡拿。每節是付一次錢、從選單挑一個，
    # 一次買斷、不設冷卻。清單是精選：每種用途挑 1–3 個數值差得明顯的，都是那類槍在 TaCZ 預設槍包裡
    # 裝得上的（tacz_tags/attachments/allow_attachments），而且有 index 檔（鴨嘴槍口只出現在 tag 裡，
    # 槍包沒有這個配件）。Ch4 開基礎配件，Ch5 才開倍鏡。
    ("軍械部：配件課", attachment_icon("tacz:sight_t2"),
     "配件工作台收掉了，配件改由軍械部配發。付一次錢、從選單挑一個，買幾次都可以。選單照槍種分，"
     "只放那類槍裝得上的；倍鏡要打完第 5 章才開課。配件在槍上按改裝鍵裝。", [
         ("手槍配件", attachment_icon("tacz:sight_rmr_dot"), 3, CH4, "Ch4",
          ("choice", ["tacz:sight_rmr_dot", "tacz:sight_deltapoint_pistol", "tacz:muzzle_silencer_mirage",
                      "tacz:muzzle_silencer_wraith", "tacz:laser_compact"], "挑一個手槍配件"), 0,
          "制式手槍用得上全部，舊的格洛克也是，M1911 只裝得上消音器。"),
         ("衝鋒槍配件", attachment_icon("tacz:grip_vertical_military"), 3, CH4, "Ch4",
          ("choice", ["tacz:sight_t2", "tacz:sight_exp3", "tacz:muzzle_silencer_ursus", "tacz:muzzle_brake_cyclone_d2",
                      "tacz:muzzle_compensator_trident", "tacz:grip_vertical_military", "tacz:grip_cobra",
                      "tacz:oem_stock_heavy", "tacz:stock_moe", "tacz:laser_nightstick"], "挑一個衝鋒槍配件"), 0,
          "制式衝鋒槍用的，戰備箱開到的 UMP、P90 也大多裝得上。"),
         ("步槍配件", attachment_icon("tacz:sight_exp3"), 3, CH4, "Ch4",
          ("choice", ["tacz:sight_t2", "tacz:sight_exp3", "tacz:sight_uh1", "tacz:muzzle_silencer_ursus",
                      "tacz:muzzle_brake_cyclone_d2", "tacz:muzzle_compensator_trident", "tacz:grip_vertical_military",
                      "tacz:grip_cobra", "tacz:stock_moe", "tacz:stock_heavy_ctr", "tacz:laser_peq15"], "挑一個步槍配件"), 0,
          "制式步槍、狙擊槍用的，舊的 M16A4、SKS、SCAR 也裝得上。"),
         ("霰彈槍配件", attachment_icon("tacz:muzzle_choke_sg"), 3, CH4, "Ch4",
          ("choice", ["tacz:muzzle_choke_sg", "tacz:muzzle_silencer_sg", "tacz:muzzle_brake_mastiff_sg"],
           "挑一個霰彈槍槍口"), 0,
          "制式霰彈槍用的，舊的 M870 也裝得上。只有槍口一格：喉縮讓彈著集中，消音器小聲一點，制退器壓後座。"),
         ("倍鏡", attachment_icon("tacz:scope_elcan_4x"), 5, CH5, "Ch5",
          ("choice", ["tacz:scope_acog_ta31", "tacz:scope_elcan_4x", "tacz:scope_lpvo_1_6", "tacz:scope_standard_8x",
                      "tacz:scope_pso_1", "tacz:scope_mk5hd"], "挑一個倍鏡"), 0,
          "2 倍到 25 倍都有。步槍和狙擊槍用，PSO-1 是 SVD 的原廠鏡。"),
     ]),
    # 2026-12-19（Project Maintainer 定，`11` §1「法術進修」）：捲軸在奧術鐵砧升級要吃對應稀有度的墨水，
    # 稀有以上的釀造配方已移除。主要來源是 Create 攪拌（kubejs/server_scripts/eg_create_supply.js），
    # 這裡是保底，價格比自己做貴。傳說墨水還沒有 Create 配方，只在這裡賣。
    ("奧術院：墨水櫃", "irons_spellbooks:rare_ink",
     "進修用的墨水。捲軸和墨水一起放上奧術鐵砧，一瓶升一級；要哪一種，看升級後那一級的稀有度。"
     "稀有和史詩墨水用機械攪拌器自己拌比較划算，材料看 JEI。", [
         ("稀有墨水", "irons_spellbooks:rare_ink", 8, CH4, "Ch4",
          ("item", "irons_spellbooks:rare_ink", 1), 0, "把捲軸升到稀有等級用的。"),
         ("史詩墨水", "irons_spellbooks:epic_ink", 14, CH5, "Ch5",
          ("item", "irons_spellbooks:epic_ink", 1), 0, "把捲軸升到史詩等級用的。"),
         ("傳說墨水", "irons_spellbooks:legendary_ink", 24, CH6, "Ch6",
          ("item", "irons_spellbooks:legendary_ink", 1), 0, "把捲軸升到傳說等級用的。攪拌器拌不出來，只有院長的櫃子裡有。"),
     ]),
    # 2026-12-20（Project Maintainer 定，`11` §2）：前鋒「變形神兵 · 落日」的技能就是箭匣，在這裡賣。
    # 落日跟轟鳴出自同一隻頭目，所以一樣第 6 章完成後開放。一次買斷，價格是 Claude 提案。
    ("軍械部：落日箭匣", attachment_icon("egsf:pin_bolt_case"),
     "「變形神兵 · 落日」的箭匣，別的槍裝不上。什麼都不裝就是一匣 5 發爆裂箭；想換打法，拿著落日按改裝鍵，"
     "裝進擴容彈匣那一格，一次只能裝一個。瞄具和雷射去配件課買。", [
         ("釘箭匣", attachment_icon("egsf:pin_bolt_case"), 6, CH6, "Ch6",
          ("attachment", "egsf:pin_bolt_case"), 0,
          "一匣 3 發。把敵人釘在原地，1.5 秒後引爆，充能越多炸得越大。頭目釘不住，但照樣會炸。"
          "放上工程部的組裝線，加精密機構和 2 個動力熔岩電池，可以改成一匣 5 發。"),
         ("擴充箭匣", attachment_icon("egsf:large_bolt_case"), 6, CH6, "Ch6",
          ("attachment", "egsf:large_bolt_case"), 0, "一匣 8 發爆裂箭，少換幾次。"
          "放上工程部的組裝線，加精密機構和 2 個動力熔岩電池，可以改成一匣 12 發。"),
         ("破甲箭匣", attachment_icon("egsf:pierce_bolt_case"), 6, CH6, "Ch6",
          ("attachment", "egsf:pierce_bolt_case"), 0,
          "一匣 5 發，專打硬的。不會爆炸，但每中一箭護甲少 5%，最多疊 5 層；有充能時每發用 1 格，傷害再加四成。"),
     ]),
]


# 軍需處的版面：(分類頭的 x, 由上往下的分類)。左邊是大家都會買的，右邊是三職業的進修。
QM_LAYOUT = [
    (-6.4, ["補給課", "背包工坊", "藥劑櫃", "書架印記"]),
    (1.6, ["鍛造部：第一課", "鍛造部：第二課", "軍械部：第一課", "軍械部：第二課",
           "軍械部：保底彈藥", "軍械部：擴容彈匣", "軍械部：配件課", "軍械部：雷射指示器", "軍械部：落日箭匣", "奧術院：基礎進修", "奧術院：進階進修",
           "奧術院：墨水櫃"]),
]

# (部門, 開放的前置任務, 進駐的設施, 部門公告, 合約…)
# 前置是後勤設施的進駐任務（scripts/build_facilities.py，2026-12-12 起）：設施蓋好、
# 部門搬進本部，才開始收訂單。那邊的 ID 照產生順序編，這裡跟著寫死。
# 合約：(標題, 物品, 數量, 份量 1–5（PAY）, 描述)
DEPARTMENTS = [
    ("炊事部", "4500000000000002", "廚房",
     "炊事部的大鍋從早煮到晚，還是不夠遠征隊吃。交熟食來，一份一份算錢，不賒帳。",
     [
         ("訂單：雞肉三明治", "farmersdelight:chicken_sandwich", 16, 1,
          "遠征隊出門一趟要扛好幾份午餐。16 個雞肉三明治送來，炊事部按件計酬。"),
         ("訂單：菜湯", "farmersdelight:vegetable_soup", 8, 1,
          "炊事長說菜湯是最誠實的食物。8 碗，碗也要一起交。"),
         ("訂單：肉丸義麵", "farmersdelight:pasta_with_meatballs", 8, 2,
          "前鋒吵著要吃肉，奧術院吵著要吃麵，肉丸義麵剛好讓兩邊都閉嘴。8 份，後勤部的麵食線派得上用場。"),
         ("訂單：烤全雞", "farmersdelight:roast_chicken_block", 2, 3,
          "守城那晚要辦慶功宴。兩隻烤全雞，整隻交，炊事部負責切。"),
     ]),
    ("工程部", "4500000000000003", "工坊",
     "工程部的機器一直在擴建，零件永遠不夠。你家的 Create 產線有多的，就交來換錢。",
     [
         ("訂單：安山合金", "create:andesite_alloy", 32, 1,
          "工程部所有機器的地基。32 個安山合金，越多越好，但一次只收 32 個。"),
         ("訂單：齒輪", "create:cogwheel", 16, 2,
          "16 個齒輪。工程部長說齒輪跟隊友一樣，少一個整台就不轉。"),
         ("訂單：傳送帶", "create:belt_connector", 8, 2,
          "8 條傳送帶。據點的物流線要拉長了。"),
     ]),
    ("奧術院", "4500000000000004", "抄寫室",
     "奧術院的學徒每天都在練習抄寫捲軸，墨水和青金石消耗得很兇。",
     [
         ("訂單：青金石", "minecraft:lapis_lazuli", 32, 1,
          "32 顆青金石。院長說是研究用，學徒說是拿來畫壁畫。"),
         ("訂單：普通墨水", "irons_spellbooks:common_ink", 8, 2,
          "8 瓶普通墨水。Ch2 的攪拌機產線做得出來，不用去翻箱子。"),
         ("訂單：奧術精華", "irons_spellbooks:arcane_essence", 16, 3,
          "16 份奧術精華。拆捲軸、打法師都拿得到，奧術院照單全收。"),
     ]),
    ("軍械部", "4500000000000005", "軍械庫",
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


# 後來才加的合約（2026-12-20 起）。ID 接在軍需處所有商品的後面，前面的才不會移位；位置排在
# 那個部門那一列的最後。(部門, 額外的前置任務, 前置的說明, 合約)
CONTRACTS_LATE = [
    # `12` §1 討伐便當：做完 Ch3 的大訂單才開。比雞肉三明治多一道燻肉，量也多，所以算 2 份。
    ("炊事部", "3B00000000000016", "Ch3「大訂單：討伐便當」",
     ("訂單：培根三明治", "farmersdelight:bacon_sandwich", 24, 2,
      "上次那批便當在討伐課口碑很好，現在每個部門都想訂。一樣 24 個，燻肉線別停。")),
    # 2026-12-21（Project Maintainer，多人測試後）：每個部門補後面章節的合約，報酬 5–8 枚。
    ("炊事部", CH4, "Ch4",
     ("訂單：牧羊人派", "farmersdelight:shepherds_pie_block", 2, 4,
      "守完城的隔天，全公會都想吃點熱的。兩整盤牧羊人派，馬鈴薯泥要鋪滿。")),
    ("工程部", CH3, "Ch3",
     ("訂單：黃銅錠", "create:brass_ingot", 32, 3,
      "32 個黃銅錠。工程部要換一整排的齒輪箱，安山合金撐不住了。")),
    ("工程部", CH4, "Ch4",
     ("訂單：精密構件", "create:precision_mechanism", 4, 4,
      "4 個精密構件。序列組裝線拉好了，就交幾個來證明它真的會動。")),
    ("工程部", CH5, "Ch5",
     ("訂單：電動馬達", "createaddition:electric_motor", 2, 4,
      "2 台電動馬達。本部的廠房要通電了，工程部長說這次不想再爬上去換風車帆。")),
    ("奧術院", CH4, "Ch4",
     ("訂單：裂隙通量", "invmod:rift_flux", 8, 4,
      "8 個裂隙通量。守城留下的裂隙還在發光，院長想知道它們是從哪裡漏過來的。")),
    ("奧術院", CH5, "Ch5",
     ("訂單：奧術錠", "irons_spellbooks:arcane_ingot", 4, 4,
      "4 塊奧術錠。新進的學徒要打自己的第一根法杖，院長不想讓他們拿鐵棍湊合。")),
    ("軍械部", CH5, "Ch5",
     ("訂單：.308 彈殼", "createtaczauto:casing_308", 32, 3,
      "32 個 .308 彈殼。精準射手越來越多，軍械部的庫存一直見底。")),
    ("軍械部", CH6, "Ch6",
     ("訂單：龍骨", "iceandfire:dragonbone", 8, 5,
      "8 根龍骨。鍛造部想試試看龍骨能不能拿來做槍托，軍械部先幫他們收。")),
]

# 討伐課（2026-12-21，Project Maintainer，多人測試後）：合約板第五列，交的是戰果不是物品。
# 任務是擊殺數，接單之後才開始算，隊伍裡誰打的都算。(標題, 圖示, 怪物, 數量, 份量, 前置, 前置的說明, 描述)
HUNT_DEPARTMENT = ("討伐課", "minecraft:iron_sword",
                   "討伐課的夜班永遠缺人。外面有什麼就打什麼，數字到了就來領錢，不用交屍體。")
# 討伐課的櫃台由 Ch1「本部驗收：E 級」發（1.snbt，reward 4F00000000000306）。
# 軍需處的櫃台整隊一張，弄丟了可以合成。
QM_COUNTER = ("4F00000000000309", "egsf:guild_counter_quartermaster")
HUNTS = [
    ("夜班：殭屍", "minecraft:zombie_head", "minecraft:zombie", 30, 2, CH1, "Ch1",
     "30 隻殭屍。據點外圍每天晚上都有，打到天亮差不多就湊滿了。"),
    ("夜班：骷髏", "minecraft:skeleton_skull", "minecraft:skeleton", 20, 2, CH1, "Ch1",
     "20 隻骷髏。牠們會躲在暗處放冷箭，前鋒擋、銃士收。"),
    ("外勤：烈焰使者", "minecraft:blaze_rod", "minecraft:blaze", 10, 4, CH3, "Ch3",
     "10 隻烈焰使者。下界要塞裡的那種，工程部的燃燒室也等著牠們的棒子。"),
    ("外勤：凋零骷髏", "minecraft:wither_skeleton_skull", "minecraft:wither_skeleton", 10, 4, CH4, "Ch4",
     "10 隻凋零骷髏。牠們打到會讓人凋零，帶牛奶去。"),
    ("外勤：終界使者", "minecraft:ender_pearl", "minecraft:enderman", 16, 4, CH5, "Ch5",
     "16 隻終界使者。別盯著牠們的眼睛看，除非你已經準備好了。"),
]

# 討伐課之後才加的商品分類。ID 接在討伐課後面：加在 SHOP_LATE 會讓後加的合約整批位移。
SHOP_LATER = [
    # 2026-12-21（Project Maintainer，多人測試後）：所有槍包的雷射指示器都在這裡單買，不用從配件課的選單挑。
    # 一次買斷、不設冷卻，跟配件課一樣第 4 章開。裝不裝得上看槍，配件課的選單只放了三個。
    ("軍械部：雷射指示器", attachment_icon("tacz:laser_peq15"),
     "每一款雷射指示器都賣，一個 3 枚，買了自己挑槍裝。開著雷射，腰射的時候比較知道子彈會往哪裡去。"
     "不是每把槍都裝得上每一款，拿著槍按改裝鍵就看得到雷射那一格收不收。", [
         ("Militech 緊湊型", attachment_icon("tacz:laser_compact"), 3, CH4, "Ch4",
          ("attachment", "tacz:laser_compact"), 0, "Militech 緊湊型雷射指示器。"),
         ("Nightstick 緊湊型", attachment_icon("tacz:laser_nightstick"), 3, CH4, "Ch4",
          ("attachment", "tacz:laser_nightstick"), 0, "Nightstick 緊湊型雷射指示器。"),
         ("PEQ-15", attachment_icon("tacz:laser_peq15"), 3, CH4, "Ch4",
          ("attachment", "tacz:laser_peq15"), 0, "PEQ-15雷射指示器。"),
         ("PEQ-6 戰術燈與雷射", attachment_icon("tacz:laser_peq6"), 3, CH4, "Ch4",
          ("attachment", "tacz:laser_peq6"), 0, "PEQ-6 戰術燈與雷射雷射指示器。"),
         ("LoPro 戰術型", attachment_icon("tacz:laser_lopro"), 3, CH4, "Ch4",
          ("attachment", "tacz:laser_lopro"), 0, "LoPro 戰術型雷射指示器。"),
         ("NGAL", attachment_icon("tacz:laser_ngal"), 3, CH4, "Ch4",
          ("attachment", "tacz:laser_ngal"), 0, "NGAL雷射指示器。"),
         ("Daffa 戰術雷射", attachment_icon("daffas_arsenal:laser_regular"), 3, CH4, "Ch4",
          ("attachment", "daffas_arsenal:laser_regular"), 0, "Daffa 戰術雷射雷射指示器。"),
         ("Daffa 純雷射", attachment_icon("daffas_arsenal:laser_only"), 3, CH4, "Ch4",
          ("attachment", "daffas_arsenal:laser_only"), 0, "Daffa 純雷射雷射指示器。"),
         ("「民主」雷射", attachment_icon("helldiver2:laser_democracy"), 3, CH4, "Ch4",
          ("attachment", "helldiver2:laser_democracy"), 0, "「民主」雷射雷射指示器。"),
         ("「名正言順」戰術雷射", attachment_icon("zeta:laser_de"), 3, CH4, "Ch4",
          ("attachment", "zeta:laser_de"), 0, "「名正言順」戰術雷射雷射指示器。"),
     ]),
]

# 抗通膨（2026-12-10，Project Maintainer 之後要開玩家商店與拍賣所）：
# - 星輝幣只有合約板發得出來，沒有其他來源。
# - 每張合約交完要等 REPEAT_COOLDOWN 秒才能再接，所以一天能賺的錢有上限，
#   跟玩家刷多快無關。1200 秒＝一個遊戲日（20 分鐘）。
# - 報酬就是份量，不另外給後面章節的部門加成：章節越後面開放的合約越多，
#   收入本來就會跟著進度成長。全部合約都開放時，每 20 分鐘最多 25 枚
#   （2026-12-21 改了報酬、加了合約與討伐課之後是 113 枚，見 PAY）。
REPEAT_COOLDOWN = 1200


# 2026-12-21（Project Maintainer，多人測試後：星輝幣太難賺）：舊合約的份量 1–3 從原本的
# 1–3 枚調成 2／3／5 枚；後面章節的新合約用 4、5 兩級，6／8 枚。
PAY = {1: 2, 2: 3, 3: 5, 4: 6, 5: 8}


def star_coins(department: str, effort: int) -> int:
    """一張合約發幾枚星輝幣。effort 是 1（隨手）到 5（後面章節、要花時間做）。"""
    return PAY[effort]


# ---------------------------------------------------------------------------

def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def num(value: float) -> str:
    return f"{value:.1f}d"


def quest_block(*, qid, title, icon, desc, x, y, deps=None, repeat=False,
                cooldown=REPEAT_COOLDOWN, kind=None,
                tasks, rewards, hide=None) -> str:
    lines = ["\t{"]
    if repeat:
        lines.append("\t\tcan_repeat: true")
    if deps:
        lines.append("\t\tdependencies: [" + ", ".join(q(d) for d in deps) + "]")
    lines.append(f"\t\tdescription: [{q(desc)}]")
    if kind in HIDE_LINES:
        lines.append("\t\thide_dependency_lines: true")
    if hide == "hide_until_deps_visible":
        lines.append("\t\thide_until_deps_visible: true")
    lines.append(f"\t\ticon: {icon if icon.startswith('{') else q(icon)}")
    lines.append(f"\t\tid: {q(qid)}")
    if hide == "invisible":
        lines.append("\t\tinvisible: true")
    if repeat and cooldown:
        lines.append(f"\t\trepeat_cooldown: {cooldown}")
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


def item_task(tid, title, item, count) -> str:
    return ("{\n"
            "\t\t\tconsume_items: true\n"
            f"\t\t\tcount: {count}L\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\titem: {q(item)}\n"
            f"\t\t\ttitle: {q(title)}\n"
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def kill_task(tid, title, entity, count) -> str:
    # 寫法照 0.snbt「討伐課：夜班加給」的 kill task。
    return ("{\n"
            f"\t\t\tentity: {q(entity)}\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\ttitle: {q(title)}\n"
            "\t\t\ttype: \"kill\"\n"
            f"\t\t\tvalue: {count}L\n"
            "\t\t}")


def advancement_task(tid, title, advancement, icon) -> str:
    # 拿到某個標籤的任一件物品就完成，不收走。FTB Quests 2001.4.22 不認得 Item Filters 的
    # 過濾器，所以檢查隱藏進度（kubejs/data/egsf/advancements/guild/），見 VERIFIED_FORMATS.md。
    return ("{\n"
            f"\t\t\tadvancement: {q(advancement)}\n"
            "\t\t\tcriterion: \"\"\n"
            f"\t\t\ticon: {q(icon)}\n"
            f"\t\t\tid: {q(tid)}\n"
            f"\t\t\ttitle: {q(title)}\n"
            "\t\t\ttype: \"advancement\"\n"
            "\t\t}")


def item_reward(rid, item, count, team=False) -> str:
    return ("{\n"
            + (f"\t\t\tcount: {count}\n" if count > 1 or not team else "") +
            f"\t\t\tid: {q(rid)}\n"
            f"\t\t\titem: {q(item)}\n"
            + ("\t\t\tteam_reward: true\n" if team else "") +
            "\t\t\ttype: \"item\"\n"
            "\t\t}")


def shop_reward(rid, spec) -> str:
    kind = spec[0]
    if kind == "item":
        return item_reward(rid, spec[1], spec[2])
    if kind == "ammo":
        _, ammo_id, count = spec
        return ("{\n"
                f"\t\t\tcount: {count}\n"
                f"\t\t\tid: {q(rid)}\n"
                "\t\t\titem: {\n"
                "\t\t\t\tCount: 1\n"
                "\t\t\t\tid: \"tacz:ammo\"\n"
                "\t\t\t\ttag: {\n"
                f"\t\t\t\t\tAmmoId: {q(ammo_id)}\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\ttype: \"item\"\n"
                "\t\t}")
    if kind == "attachment":
        return ("{\n"
                f"\t\t\tid: {q(rid)}\n"
                "\t\t\titem: {\n"
                "\t\t\t\tCount: 1\n"
                "\t\t\t\tid: \"tacz:attachment\"\n"
                "\t\t\t\ttag: {\n"
                f"\t\t\t\t\tAttachmentId: {q(spec[1])}\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                "\t\t\ttype: \"item\"\n"
                "\t\t}")
    if kind == "choice":
        # 付一次錢、從選單挑一個配件（`VERIFIED_FORMATS.md`「FTB Quests 選擇獎勵」，內嵌 table_data）。
        # 選項的 ID 是 44 + 這個獎勵 ID 的後 12 碼 + 兩碼序號，跟著獎勵走，不會跟別的撞。
        _, attachment_ids, title = spec
        entries = []
        for i, attachment_id in enumerate(attachment_ids):
            entries.append("{\n"
                           f"\t\t\t\t\tid: {q('44' + rid[4:] + f'{i:02X}')}\n"
                           f"\t\t\t\t\titem: {attachment_icon(attachment_id)}\n"
                           "\t\t\t\t\ttype: \"item\"\n"
                           "\t\t\t\t}")
        return ("{\n"
                f"\t\t\tid: {q(rid)}\n"
                "\t\t\ttable_data: {\n"
                "\t\t\t\trewards: [" + ", ".join(entries) + "]\n"
                "\t\t\t}\n"
                f"\t\t\ttitle: {q(title)}\n"
                "\t\t\ttype: \"choice\"\n"
                "\t\t}")
    if kind == "book":
        _, ench, lvl, title = spec
        return ("{\n"
                f"\t\t\tid: {q(rid)}\n"
                "\t\t\titem: {\n"
                "\t\t\t\tCount: 1\n"
                "\t\t\t\tid: \"minecraft:enchanted_book\"\n"
                "\t\t\t\ttag: {\n"
                "\t\t\t\t\tStoredEnchantments: [{\n"
                f"\t\t\t\t\t\tid: {q(ench)}\n"
                f"\t\t\t\t\t\tlvl: {lvl}s\n"
                "\t\t\t\t\t}]\n"
                "\t\t\t\t\tegsf_guild_issued: 1b\n"
                "\t\t\t\t}\n"
                "\t\t\t}\n"
                f"\t\t\ttitle: {q(title)}\n"
                "\t\t\ttype: \"item\"\n"
                "\t\t}")
    if kind == "scroll":
        _, spell, lvl, title = spec
        return ("{\n"
                f"\t\t\tcommand: {q(f'createScroll {spell} {lvl}')}\n"
                "\t\t\televate_perms: true\n"
                "\t\t\ticon: \"irons_spellbooks:scroll\"\n"
                f"\t\t\tid: {q(rid)}\n"
                f"\t\t\ttitle: {q(title)}\n"
                "\t\t\ttype: \"command\"\n"
                "\t\t}")
    if kind == "random":
        return ("{\n"
                f"\t\t\tid: {q(rid)}\n"
                f"\t\t\ttable_id: {spec[1]}\n"
                "\t\t\ttype: \"random\"\n"
                "\t\t}")
    raise ValueError(spec)


# 版面（2026-12-12，Project Maintainer 照草圖定案）：一個分類一列，分類頭在左，項目往右排。
# 分類增加時往下長，寬度只看項目最多的那一列。列內的連線藏起來（依賴不變），
# 不然分類頭拉到第 5 個項目的線會穿過前面 4 個。形狀分三層：入口八角、分類六角、項目小圓。
# 鍵名來自 ftb-quests-forge-2001.4.22 `Quest#readData`（`shape`、`size`、`hide_dependency_lines`），
# 形狀名稱是 jar 裡 `textures/shapes/` 的資料夾名稱。
SHAPES = {"entry": ("octagon", 1.6), "head": ("hexagon", 1.2), "item": ("circle", 0.8)}
HIDE_LINES = {"head", "item"}
ROW = 1.4        # 列與列的距離
HEAD_GAP = 1.5   # 分類頭到第一個項目
STEP = 1.1       # 項目之間


def row_pos(ox, oy, r, i=None):
    """第 r 列的分類頭（i 是 None）或第 i 個項目的座標。"""
    y = oy + r * ROW
    return (ox, y) if i is None else (round(ox + HEAD_GAP + i * STEP, 2), y)


def chapter(filename, chapter_id, order, title, quests) -> str:
    body = ", ".join(block.lstrip("\t") for block in quests)
    return ("{\n"
            "\tdefault_hide_dependency_lines: false\n"
            "\tdefault_quest_shape: \"\"\n"
            f"\tfilename: {q(filename)}\n"
            f"\tgroup: {q(GROUP_ID)}\n"
            f"\ticon: {q(COIN)}\n"
            f"\tid: {q(chapter_id)}\n"
            f"\torder_index: {order}\n"
            "\tquest_links: [ ]\n"
            f"\tquests: [{body}]\n"
            f"\ttitle: {q(title)}\n"
            "}\n")


def build() -> dict[Path, str]:
    contracts = []
    qm = []
    shop = []
    n = 0

    def hidden(**quest):
        return quest_block(**{**quest, "deps": [*(quest.get("deps") or []), LOCK], "hide": "hide_until_deps_visible"})

    contracts.append(quest_block(
        qid=NEVER, title="不會完成", icon=COIN, desc="藏任務用的，見 scripts/build_contracts.py。", x=-6.0, y=-2.6, kind="item", hide="invisible",
        tasks=[checkmark_task("4F00000000000322", "不要勾")], rewards=None))
    contracts.append(quest_block(
        qid=LOCK, title="櫃台專用", icon=COIN, desc="藏任務用的，見 scripts/build_contracts.py。", x=-6.0, y=-1.0, deps=[NEVER], kind="item",
        hide="hide_until_deps_visible", tasks=[checkmark_task("4F00000000000323", "由櫃台勾")], rewards=None))

    def ids():
        nonlocal n
        n += 1
        return (f"41{n:014X}", f"42{n:014X}", f"43{n:014X}")

    entry_q, entry_t, _ = ids()
    contracts.append(hidden(
        qid=entry_q, title="公會合約板", icon="minecraft:writable_book",
        desc=("本部大廳的那面軟木板上，釘滿了各部門的訂單。交貨就發星輝幣，"
              "公會自己的錢，只有這裡發得出來。每張合約都能重複接，但交完要等一陣子，部門要等自己的設施在本部蓋好、搬進來，才開始接單（見「後勤設施」）。"
              "星輝幣拿去隔壁的軍需處花，換開大面額用 ATM。"),
        x=0.0, y=-2.6, deps=[ENTRY_AFTER], kind="entry",
        tasks=[checkmark_task(entry_t, "看過合約板")],
        rewards=None,                                 # 2 枚星輝幣搬到軍需處入口，這一題由櫃台代讀
    ))
    first_coins = item_reward(f"43{n:014X}", COIN, 2)

    # 版面：一個部門一列，公告在左，合約往右排。
    for row_i, (dept, after, facility, notice, items) in enumerate(DEPARTMENTS):
        hx, hy = row_pos(-2.6, -1.0, row_i)
        head_q, head_t, _ = ids()
        contracts.append(hidden(
            qid=head_q, title=f"{dept}公告", icon=items[0][1],
            desc=f"{notice}（「後勤設施」的{facility}蓋好、{dept}進駐後開放）",
            x=hx, y=hy, deps=[entry_q, after], kind="head",
            tasks=[checkmark_task(head_t, f"讀完{dept}公告")],
            rewards=None,
        ))
        for i, (title, item, count, effort, desc) in enumerate(items):
            cq, ct, cr = ids()
            pay = star_coins(dept, effort)
            x, y = row_pos(-2.6, -1.0, row_i, i)
            contracts.append(hidden(
                qid=cq, title=title, icon=item,
                desc=f"{desc}報酬 {pay} 枚星輝幣。交完要等 {REPEAT_COOLDOWN // 60} 分鐘才能再接。",
                x=x, y=y, deps=[head_q], repeat=True, kind="item",
                tasks=[item_task(ct, f"交出 {count} 個{title.split('：')[-1]}", item, count)],
                rewards=[item_reward(cr, COIN, pay)],
            ))

    # 拆掉的兌換櫃檯的 ID 在這裡照樣配掉（跟 2026-12-10 放在合約板時一樣），
    # 再配軍需處的入口。
    for _ in range(RETIRED_EXCHANGES):
        ids()
    qm_q, qm_t, qm_r = ids()
    qm.append(quest_block(
        qid=qm_q, title="軍需處", icon="minecraft:barrel",
        desc=("公會自己的錢叫星輝幣。部門搬進本部之後，把貨交到他們的櫃台，或是去討伐課接懸賞，都會當場付錢。"
              "獎勵有一張軍需處櫃台：擺在本部，軍需官就會站到後面。回城卷軸、藥水、彈匣到法術捲軸都有賣，東西會隨章節變多，裝備弄丟了也在那裡補發。"
              "下面這一排是交易所入門，教你錢包、ATM、玩家交易和拍賣所。"),
        x=0.0, y=-4.4, deps=[ENTRY_AFTER], kind="entry",
        tasks=[checkmark_task(qm_t, "看過軍需處")],
        rewards=[item_reward(*QM_COUNTER, 1, team=True), first_coins],
    ))
    # 版面：左邊「公共櫃檯」、右邊「職業進修」兩塊，一個分類一列。ID 照 SHOP 的順序配，
    # 這裡只決定位置，所以 QM_LAYOUT 的順序可以跟 SHOP 不同。
    placed = {cat: (ox, r) for ox, cats in QM_LAYOUT for r, cat in enumerate(cats)}
    missing = [cat for cat, *_ in SHOP + SHOP_LATE + SHOP_LATER if cat not in placed]
    if missing:
        raise SystemExit("QM_LAYOUT 少了：" + "、".join(missing))

    def shop_category(cat, icon, notice, items):
        ox, row_i = placed[cat]
        hx, hy = row_pos(ox, -1.2, row_i)
        head_q, head_t, _ = ids()
        shop.append(hidden(
            qid=head_q, title=cat, icon=icon, desc=notice,
            x=hx, y=hy, deps=[qm_q], kind="head",
            tasks=[checkmark_task(head_t, f"看過{cat}")],
            rewards=None,
        ))
        for i, (title, item_icon, price, gate, gate_name, spec, cooldown, desc) in enumerate(items):
            sq, st, sr = ids()
            x, y = row_pos(ox, -1.2, row_i, i)
            limit = (f"買完要等 {cooldown // 60} 分鐘才能再買。" if cooldown else "")
            shop.append(hidden(
                qid=sq, title=title, icon=item_icon,
                desc=f"{desc}價格 {price} 枚星輝幣。{limit}（{gate_name} 完成後開放）",
                x=x, y=y, deps=[head_q, gate] if gate != ENTRY_AFTER else [head_q],
                repeat=True, cooldown=cooldown, kind="item",
                tasks=[item_task(st, f"付 {price} 枚星輝幣", COIN, price)],
                rewards=[shop_reward(sr, spec)],
            ))

    for category in SHOP:
        shop_category(*category)

    # 交易所入門排在所有商品之後，新 ID 接在最後面。
    prev = qm_q
    for i, (title, icon, task, pay, extra, desc) in enumerate(TUTORIAL):
        tq, tt, tr = ids()
        deps = [prev] + ([CH3] if extra == "CH3" else [])
        gate = "（Ch3 完成後開放）" if extra == "CH3" else ""
        qm.append(quest_block(
            qid=tq, title=title, icon=icon, desc=f"{desc}{gate}",
            x=(i - (len(TUTORIAL) - 1) / 2) * 1.5, y=-2.9, deps=deps,
            tasks=[advancement_task(tt, task[2], task[1], icon) if task[0] == "advancement" else checkmark_task(tt, task[1])],
            rewards=[item_reward(tr, COIN, pay)],
        ))
        prev = tq

    for category in SHOP_LATE:
        shop_category(*category)

    added = {}      # 部門 -> 已經加了幾張
    for dept, after, after_name, (title, item, count, effort, desc) in CONTRACTS_LATE:
        row_i = [d[0] for d in DEPARTMENTS].index(dept)
        place = len(DEPARTMENTS[row_i][4]) + added.get(dept, 0)
        added[dept] = added.get(dept, 0) + 1
        # 部門公告的編號：入口是 1，前面每個部門佔公告 1 個加上它的合約
        head_n = 2 + sum(1 + len(d[4]) for d in DEPARTMENTS[:row_i])
        cq, ct, cr = ids()
        pay = star_coins(dept, effort)
        x, y = row_pos(-2.6, -1.0, row_i, place)
        contracts.append(hidden(
            qid=cq, title=title, icon=item,
            desc=f"{desc}報酬 {pay} 枚星輝幣。交完要等 {REPEAT_COOLDOWN // 60} 分鐘才能再接。（{after_name}完成後開放）",
            x=x, y=y, deps=[f"41{head_n:014X}", after], repeat=True, kind="item",
            tasks=[item_task(ct, f"交出 {count} 個{title.split('：')[-1]}", item, count)],
            rewards=[item_reward(cr, COIN, pay)],
        ))

    # 討伐課：ID 接在最後面，位置是部門下面那一列。
    hunt_row = len(DEPARTMENTS)
    dept, icon, notice = HUNT_DEPARTMENT
    hx, hy = row_pos(-2.6, -1.0, hunt_row)
    head_q, head_t, _ = ids()
    contracts.append(hidden(
        qid=head_q, title=f"{dept}公告", icon=icon, desc=notice,
        x=hx, y=hy, deps=[entry_q, CH1], kind="head",
        tasks=[checkmark_task(head_t, f"讀完{dept}公告")],
        rewards=None,
    ))
    for i, (title, icon, entity, count, effort, gate, gate_name, desc) in enumerate(HUNTS):
        cq, ct, cr = ids()
        pay = star_coins(dept, effort)
        x, y = row_pos(-2.6, -1.0, hunt_row, i)
        contracts.append(hidden(
            qid=cq, title=title, icon=icon,
            desc=(f"{desc}報酬 {pay} 枚星輝幣。接單後才開始算，隊伍裡誰打的都算。"
                  f"交完要等 {REPEAT_COOLDOWN // 60} 分鐘才能再接。（{gate_name} 完成後開放）"),
            x=x, y=y, deps=[head_q] if gate == CH1 else [head_q, gate], repeat=True, kind="item",
            tasks=[kill_task(ct, f"打倒 {count} 隻{title.split('：')[-1]}", entity, count)],
            rewards=[item_reward(cr, COIN, pay)],
        ))

    for category in SHOP_LATER:
        shop_category(*category)

    return {
        OUT: chapter("contracts", CHAPTER_ID, 1, "公會合約板", contracts),
        SHOP_OUT: chapter("shop", SHOP_CHAPTER_ID, 9, "軍需處商店", shop),
        QM_OUT: chapter("quartermaster", QM_CHAPTER_ID, 2, "軍需處", qm),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = parser.parse_args()
    outputs = build()
    if args.check:
        bad = [p for p, text in outputs.items()
               if not p.exists() or p.read_text(encoding="utf-8") != text]
        for p in bad:
            print(f"{p} 跟 scripts/build_contracts.py 對不上，請重跑產生器。")
        if not bad:
            print("contracts.snbt、shop.snbt、quartermaster.snbt OK")
        return 1 if bad else 0
    for p, text in outputs.items():
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
