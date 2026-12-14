# Progression Overview / 進度總覽

這份文件整理 Expedition Guild: Stellar Frontier 目前 FTB Quests 主線的實際內容：每一章玩家要做什麼、怎麼完成、拿到什麼、解鎖什麼。

- 內容依 `config/ftbquests/quests/chapters/*.snbt` 與 `kubejs/server_scripts/` 整理，最後核對：2026-12-01。
- 任務檔與 KubeJS 才是實作真相；這份文件和它們不一致時，以任務檔為準，並更新這份文件。
- 設計方向見 [`docs/design/INDEX.md`](design/INDEX.md)。設計文件寫的不等於已實作。

## 狀態

| 狀態 | 意思 |
| --- | --- |
| 可遊玩 | 任務、獎勵與需要的 mod／KubeJS 都已就位，可以從頭玩到完成。不代表已通過 runtime 測試，測試狀態見 [`PROGRESS.md`](../PROGRESS.md)。 |
| 預告 | 章節標題標示【預告】，只有任務層骨架（說明、少量提交任務、stage 獎勵），沒有對應的玩法。 |

`v1.0.0` 的範圍是 Ch0–5。Ch6 在 2026-12-12 開放（Project Maintainer 決定），Ch7–11 留到之後。

## v1.0.0 主線：Ch0–5

| 章 | 標題 | 玩家做什麼 | 完成條件 | 主要獎勵 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| 0 | 第 0 章：遠征啟程 | 報到，「公會的三件工具」一次介紹 JEI、Jade、地圖；入職手冊要交石鎬和熔爐；「名冊與地盤」教 FTB Teams／Chunks，「出發前檢查」講 Simple Voice Chat 和效能；「公會死亡保險」讓隊伍選擇全服 `keepInventory` 或墓碑，「公會切磋規則」切換全服 PvP（2026-12-12 從 13 則併成 8 則） | 「第一晚的補給」：火把、麵包，再打倒 3 隻殭屍 | 皮革背包、羅盤、回城卷軸、床與熟食等開局用品，教學任務給經驗；stage `eg.guild.joined`、`eg.chapter.0.handbook` | 可遊玩 |
| 1 | 第 1 章：職業訓練場 | 公共箱、在本部放 Waystone（看著它一秒），**三選一登記職業**，再通過職業試煉（前鋒打倒 5 隻殭屍、銃士 5 隻骷髏、奧術師 3 隻苦力怕，任一人通過就能驗收；2026-12-12 取代選址、名冊、圈地、座標四個打勾任務）；支線「工程部：總部藍圖」用 Create 藍圖加農炮蓋公會總部（`schematics/eg_guild_hq.nbt`），可重複的建材訂單把圓石一換一換成石磚、裂紋石磚 | 「本部驗收：E 級」 | 職業起始裝備（見下節）；Sophisticated Storage 箱子、傳送卷軸、背包工具替換升級、Farmer's Delight 煎鍋與燉牛肉、經驗；stage `eg.chapter.1.class_training` | 可遊玩 |
| 2 | 第 2 章：討伐前準備 | 工程部做出第一條 Create 加工線（安山合金 → 傳動軸、齒輪、水車 → 壓力機 → 鐵板），鍛造、炊事、探險三部門備料；支線「後勤部」用機械攪拌器拌出普通墨水（`eg_create_supply.js`）與麵團，再做成 Farmer's Delight 的肉丸義麵 | 四個部門的任務都完成（後勤部支線不在其中） | 鐵、銅、紅石等基礎材料；鍛造部給鐵砧、炊事部給 Farmer's Delight 烹飪鍋、探險部給背包鐵製堆疊升級，四個部門都點頭了給 2 個金蘋果與經驗；後勤部驗收給工程師護目鏡與扳手；stage `eg.chapter.2.boss_prep`、`eg.gate.first_hunt_ready` | 可遊玩 |
| 3 | 第 3 章：第一討伐令 | 三職業各自演習、準備撤退補給（回城卷軸），公會發鑽石讓隊伍開暮色森林傳送門；進入暮色森林拿魔法地圖，再找到 Naga 庭院（FTB Quests 的 `dimension`、`structure` 任務） | 擊殺 Twilight Forest 的 Naga | 前鋒演習給重甲（Immersive Armors）與鑽石武器三選一、銃士演習給 M870 霰彈槍／M1911 二選一與 9mm、奧術演習給鐵法術書；金蘋果；擊敗 Naga 後可用 Naga 鱗片換第二階武器與法術捲軸（見「三職業」）；stage `eg.chapter.3.first_hunt`；擊敗 Naga 後領「探險部：下界通行證」（`eg.gate.nether_permit`，下界在這之前被 `eg_dimension_gates.js` 擋下；終界要到 Ch5 終章才開），可選支線「下界勘查」與「地城實習」（Dungeon Crawl） | 可遊玩 |
| 4 | 第 4 章：守城演習 | 築石牆、三職業守城準備、長夜補給，公會發一張整隊共用的討伐令（Gateways to Eternity 的門 `egsf:ch4_dead_king`），隊伍自己挑地點開門；前四波是不死族先鋒，第五波是 Iron's Spells 的死者之王（3000 血）與 3 隻 Creeper Artillery 砲兵，每波掉裂隙通量，一場約 24 個；打輸可交 5 枚星輝幣重新申請（可重複任務）；可選「支線討伐：巫妖」（暮色森林的 Lich，2 個裂隙通量）；完成後可選「支線：裂隙防衛戰」，公會發 Invasion 的 Nexus 核心與 2 份催化劑（核心和所有催化劑都不能合成，可重複的「補充催化劑」交 5 枚星輝幣換 1 份），入侵怪會發光，撐完第 8 波結束，沒有 Boss；支線「子彈線」用公會發的烈焰使者燃燒室做黃銅，再用 Create: TaCZ Automation 壓 9mm 彈殼，可選的「多口徑子彈線」換樣品壓 12 鉛徑、.45、5.56（Ch5 另有可選的「步槍彈線」壓 7.62x54、7.62x39、.308；Ch3–5 的槍械任務都附對應口徑的彈殼樣品） | 擊敗死者之王，並交回 8 個 `invmod:rift_flux`（子彈線支線不在其中） | 鑽石、綠寶石；子彈線給 1 座烈焰使者燃燒室、1 個 9mm 彈殼樣品與 60 發 9mm；守住後可用裂隙通量換第三階武器與法術捲軸；stage `eg.chapter.4.first_defense` | 可遊玩 |
| 5 | 第 5 章：災變與龍 | 公告後先發一張整隊共用的「焦土先遣隊」討伐令（`egsf:ch5_scorched_vanguard`，五波火系小怪，第五波 2 個焦土隊長，一場約 26 個裂隙通量，用來換屠龍裝備）；屠龍備戰（盾、箭、抗火藥水）、防火與決戰糧食完成後，再發「火龍」討伐令（`egsf:ch5_fire_dragon`）：第一波爪牙，第二波出現無敵的「火龍的使者」，KubeJS 在 64 格外召喚一條第 4 階段、10000 生命值的火龍飛向門；龍死時清掉使者、門完成，限時 10 分鐘，逾時龍會飛走。兩張都可交 8 枚星輝幣重新申請 | 交回 `iceandfire:fire_dragon_heart` | 附魔金蘋果、屠龍紀念旗（帶圖案與 lore 的紅旗幟）、遺物鑑定所秘藏池抽一次；三職業第四階：前鋒的覺醒巫妖劍／爐火巨錘／雷霆烙印、銃士的屠龍槍械三選一、奧術師的雷暴；stage `eg.chapter.5.calamity_foreshadowing` | 可遊玩（結局） |

補充：

- Ch3 的鑽石是刻意的例外：開暮色森林傳送門就是那一章的目標。
- Ch4 的公告任務一開始就發放 `eg.gate.first_defense_ready`；Ch5 的公告任務發放 `eg.gate.calamity_reported`。
- Ch5 完成時發放的 stage 沿用 `eg_stages.js` 的舊名 `eg.chapter.5.calamity_foreshadowing`（災變前兆），名稱跟現在的結局內容不一致。
- 討伐令的詞綴獎勵（Apotheosis，2026-12-11）：每張主線討伐令打完多給一件詞綴裝備，Ch5 起再加一顆寶石（Ch4 uncommon、Ch5 rare、Ch6 rare／小機率 epic）。Ch5、Ch6 終章後可重複申請「詞綴懸賞」（8／12 枚星輝幣），三波詞綴 Boss，掉 Boss 身上的詞綴裝備，打完送一顆寶石，外加星紋碎片（Ch5 50%、Ch6 固定一枚）；Ch6 另有 4% 掉一枚星紋（2026-12-13）。稀有星紋（彼岸、齊射、月蝕）只從焰魔、獄髓巨獸的討伐令（1%）和 Ch6 詞綴懸賞（0.5%）掉，沒有保底，掉落時全服公告。
- 龍的實作見 `kubejs/server_scripts/eg_dragon_finale.js`。自然生成的龍穴、龍巢與龍的破壞方塊都已關閉（`config/iceandfire/iaf-common.json`），世界上唯一的龍就是這一條。

## 遺物鑑定所（「公會設施」群組）

放在主線章節下面的「公會設施」群組（`chapters/relic_appraisal.snbt`、`chapter_groups.snbt`），開新世界就看得到。收 Boss 討伐獎章（2026-12-12 起，Project Maintainer 決定）：Boss 倒下時，48 格內的每位玩家各拿一枚（`kubejs/server_scripts/eg_boss_medals.js`）：暮色森林 8 隻 Boss 照原本頭像的池，加上 Warden（金）與 Terramity 的 Gob、Super Sniffer（銀）、暗影巫師、Ultra Sniffer（金）。Lich 的影分身不算；Knight Phantom 和暗影巫師要整組最後一隻倒下才發。一枚換一次 Artifacts 飾品抽獎，任務可以重複完成，交出的獎章會被收走。銅、銀、金三種獎章（`kubejs/startup_scripts/eg_boss_medals.js`）各對應一個池。以前收的戰利品頭像和 Terramity 靈魂（Lost Soul、Chthonic Crystal、Accursed Soul、Spectral Soul、Warden Soul）不再收：頭像留給戰利品殿堂；Accursed Soul 挖生怪磚就掉 3–5 個（Terramity 覆寫了 `minecraft:blocks/spawner`），太好刷。

| 獎池 | 獎章（Boss） | 內容 |
| --- | --- | --- |
| 基本池（`reward_tables/6f000000000000a1.snbt`） | 銅（Naga、Lich） | 28 種 Artifacts 生活、探索與輕度戰鬥飾品；整蠱坐墊權重 0.5，當作「銘謝惠顧」 |
| 進階池（`reward_tables/6f000000000000a2.snbt`） | 銀（Minoshroom、Knight Phantom、Hydra、Ur-Ghast、Gob、Super Sniffer） | 12 種直接影響戰鬥或機動的 Artifacts 飾品，例如雲朵瓶、生命水晶、吸血手套、隱身圍巾 |
| 秘藏池（`reward_tables/6f000000000000a3.snbt`） | 金（Alpha Yeti、Snow Queen、Warden、暗影巫師、Ultra Sniffer） | 13 種 Enigmatic Legacy 遺物：5 顆法術石（魔像之心、星雲之眼、虛空珍珠、海洋意志、天使之祝）、神秘護身符、怪物獵人勳章、獵寶者護符、磁力之戒、錯位之戒、末影之戒、永恆智慧卷軸、死後召回卷軸。Enigmatic Legacy 其他取得方式全部關閉，這些遺物只能從這裡拿到 |
| 星界池（`reward_tables/6f000000000000a4.snbt`，2026-12-12） | 紫（目前只有 Ch6 終章「龍族的回應」每人發一枚，之後再選 Boss） | 20 種 Celestial Artifacts 飾品：前鋒（末影庇佑者、騎士庇護、水蛭劍鞘、泰坦劍鞘）、銃士（精靈項鍊、精靈花冠、精靈箭袋）、奧術師（天使珍珠、天使之心、珍鑽手環）、通用（星星項鍊、毒牙項鍊、珍鑽項鍊、眷蝶之戒、紫水晶戒指、神聖項鍊、叢林披風）、生活（家傳項鍊、旅行者卷軸、小黃鴨） |

刻意不放進獎池：永恆牛排、持久牛肉（無限食物會讓炊事部與麵團線失去意義）、下沉護符（沒用）、寶箱怪生怪蛋（不是飾品）；Enigmatic Legacy 的烈焰之核（免疫火焰，會讓 Ch5 火龍失去威脅）、只有戴七詛咒之戒才能用的遺物、等於飛行的鞘翅與卷軸、創造之心。Celestial Artifacts 只在 CurseForge，`.mrpack` 放不進去，還沒加入。

## 詞綴與寶石教學

`chapters/affix_guide.snbt`（公會設施，完成 Ch4 後開放，2026-12-13）：17 個教學任務，三排是重鑄、寶石、規矩與附魔。只教公會管道拿得到的東西，獎勵是少量寶石粉、經驗瓶和星輝幣，不發詞綴裝備、珍寶材料或寶石。詞綴規則改了（`eg_reforge_rules.js`、`eg_guild_gear_sockets.js`），這一章的文字要一起改。

## 公會合約板（「公會設施」群組）

`chapters/contracts.snbt`，由 `scripts/build_contracts.py` 產生（只改 script，不要在任務書編輯器裡改）。Ch1「本部驗收：E 級」之後開放入口，看過入口送 2 枚星輝幣（`egsf:star_coin`，`kubejs/startup_scripts/eg_star_coin.js`）。各部門要等「後勤設施」的進駐任務完成才開放（2026-12-12），合約都是可重複的交物品任務，報酬是星輝幣，交完要等 1200 秒（一個遊戲日）才能再接。星輝幣只有合約板發。花費：軍需處補發 Ch1–3（3／5／6 枚）、討伐令重新申請（Ch4 5、Ch5 8、Ch6 冰龍與雷龍 10、焰魔與獄髓巨獸 15）、補充催化劑 5。這些原本收綠寶石，2026-12-10 改掉（村民交易所能無限產綠寶石）；任務的一次性綠寶石獎勵（Naga、Ch4 守城、火龍心）不變。

面額：星輝幣（1，uncommon）、白金星輝幣 `egsf:star_coin_platinum`（10，rare）、星界星輝幣 `egsf:star_coin_astral`（100，epic），邊框顏色和幣面圖案代表面額（四芒星、星軌、八芒星）。「軍需處」章節的「兌換櫃檯」有 4 張不冷卻的可重複任務，10 換 1、1 換 10（工作台只有 9 格，做不出 10 換 1 的配方）。軍需處和討伐令只收星輝幣。

| 部門 | 開放 | 合約（數量 → 星輝幣） |
| --- | --- | --- |
| 炊事部 | 廚房（Ch1 完成後可蓋） | 雞肉三明治 16 → 1、菜湯 8 → 1、肉丸義麵 8 → 2、烤全雞 2 → 3（2026-12-12 從原版食物改成 Farmer's Delight 料理） |
| 工程部 | 工坊（Ch2 完成後可蓋） | 安山合金 32 → 1、齒輪 16 → 2、傳送帶 8 → 2 |
| 奧術院 | 抄寫室（Ch2 完成後可蓋） | 青金石 32 → 1、普通墨水 8 → 2、奧術精華 16 → 3 |
| 軍械部 | 軍械庫（Ch4 完成後可蓋） | 火藥 32 → 1、9mm 彈殼 64 → 2、5.56 彈殼 32 → 2 |

全部開放時，每 20 分鐘最多發 23 枚。之後要開玩家商店與拍賣所，所以發幣量刻意用冷卻壓住（Project Maintainer 2026-12-10）。

## 軍需處（「公會設施」群組）

`chapters/quartermaster.snbt`，跟合約板由同一支 `scripts/build_contracts.py` 產生（2026-12-11）。Ch1「本部驗收：E 級」之後開放。上方是「交易所入門」五個教學任務（2026-12-12，取代原本的兌換櫃檯；換面額改用 Lightman's 的 ATM）：錢包、ATM、`/lctrade` 面對面交易、開店、拍賣所，依序解鎖，物品任務不收走東西，報酬共 6 枚星輝幣，拍賣所那一步做拍賣台就好，一開始就開放（Project Maintainer 2026-12-12 決定）。兌換櫃檯原本的 4 個任務 ID 保留不用。下方是商店，所有商品都是可重複任務，付星輝幣換東西。合約板收的東西這裡不賣（避免來回套利），有戰力的商品用 `repeat_cooldown` 限購。

| 分類 | 商品（開放章節，價格） |
| --- | --- |
| 補給課 | 回城卷軸 ×2（Ch1，2）、經驗瓶 ×16（Ch1，3）、傳送卷軸（Ch2，4）、金蘋果 ×2（Ch3，6，每 20 分鐘一次）、遺物鑑定基本池（Ch3，20，每 60 分鐘一次） |
| 背包工坊 | 磁吸、自動進食升級（Ch1，4）；進階磁吸、進階自動進食升級（Ch3，10） |
| 軍械部：第一課 | 公會核發的槍械附魔書，空尖彈 II、淬毒、輕量化、照明（Ch3，8） |
| 軍械部：第二課 | 穿甲 III、燃燒彈、震撼彈、重裝 II（Ch4，12） |
| 奧術院：基礎進修 | 治療術、遲緩術、魔法飛彈的 2 級捲軸（Ch2，6） |
| 奧術院：進階進修 | 火牆術、召喚惱鬼、治愈之環、雷鳴長槍、刺骨寒風、神聖守護的 2 級捲軸（Ch4，10） |
| 藥劑櫃 | Iron's 橡木皮、閃避、隱身藥劑（Ch2，2）；強效橡木皮、強效閃避（Ch4，5） |
| 書架印記 | Apotheosis 書架配方要用的公會印記，一次 4 枚：熔潮（Ch2，6）、熾晶（Ch3，10）、深淵（Ch4，14）、終界（Ch5，20）。附魔台的上限跟著書架走：原版 30 級、熔潮 45（灌注後 54）、熾晶 60、深淵 80、終界 100 |
| 鍛造部：第一課 | 前鋒用的原版附魔書，等級壓在那一章附魔台打得到的範圍內：鋒利 IV、保護 III、耐久 III（Ch2，6）、火焰附加 II（Ch3，8） |
| 鍛造部：第二課 | 鋒利 V、保護 IV、冰刺 II（Ch4，12）、狂戰士之怒 I（Ch5，16）。冰刺和狂戰士之怒是 Apotheosis 的胸甲附魔；狂戰士之怒每次發動自傷 2.5^等級，所以只賣 I |

附魔書跟 Ch3、Ch4 的軍械改裝任務發的一樣，帶 `egsf_guild_issued`，所以 `eg_gun_enchant_gates.js` 不會沒收。前鋒還沒有專屬的商品，等附魔 mod 評估完再補。

## 公會圖鑑（「公會設施」群組）

`chapters/codex.snbt`，由 `scripts/build_codex.py` 產生（2026-12-12，只改 script，不要在任務書編輯器裡改）。記錄主線沒要求、但世界裡找得到的結構、怪物與材料，設計見 [`backlog`](design/backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md) §2.1。一章一頁，第 0 頁一開始就開放，第 N 頁要先完成前一章（`hide_until_deps_complete`，不劇透）。第一版 Ch0–5 共 30 條：結構 task（村莊用 `#minecraft:village` tag）、kill 1 隻、物品 task 不收走東西。每條 1 枚星輝幣，整頁登錄完再發 5 枚，全部約 60 枚，不發物品。Boss 頭像不在圖鑑裡，留給之後的戰利品殿堂。

## 後勤設施（「公會設施」群組）

`chapters/facilities.snbt`，由 `scripts/build_facilities.py` 產生（2026-12-12，只改 script，不要在任務書編輯器裡改）。部門要在本部有自己的設施才會進駐，進駐後合約板才開放那個部門的訂單。每題用 `observation` task：看著擺好的方塊 1 秒就完成，不另發獎勵。

| 設施 | 方塊 | 前置 | 開放 |
| --- | --- | --- | --- |
| 廚房 | `farmersdelight:cooking_pot`（烹飪鍋） | Ch1「本部驗收：E 級」 | 炊事部合約 |
| 工坊 | `create:mechanical_press`（機械衝壓機） | Ch2「四個部門都點頭了」 | 工程部合約 |
| 抄寫室 | `irons_spellbooks:inscription_table`（法術抄寫台） | Ch2「四個部門都點頭了」 | 奧術院合約 |
| 軍械庫 | `tacz:gun_pegboard`（穿孔板） | Ch4「討伐完成：死者之王」 | 軍械部合約 |

## 戰利品殿堂（「公會設施」群組）

`chapters/hall.snbt` 與 `kubejs/data/egsf/tags/blocks/hall/*.json`，由 `scripts/build_hall.py` 產生（2026-12-12，只改 script）。玩家在本部自己蓋展示牆，擺好 Boss 的頭像或頭骨、看著它 1 秒就完成（`observation` task），不發物品。擺完可以挖起來拿去遺物鑑定所。

| 展示品 | 偵測 | 前置 |
| --- | --- | --- |
| Naga 頭像 | tag `egsf:hall/naga` | Ch2「四個部門都點頭了」 |
| 凋零骷髏頭顱 | tag `egsf:hall/wither_skull` | Ch2「四個部門都點頭了」 |
| Lich 頭像 | tag `egsf:hall/lich` | Ch3「討伐：Naga」 |
| 火龍頭骨 | 實體 `iceandfire:dragon_skull` | Ch4「討伐完成：死者之王」 |


## 失竊軍械（「公會設施」群組）

`chapters/stolen_arms.snbt` 與 `kubejs/data/egsf/loot_tables/stolen_arms/`，由 `scripts/build_stolen_arms.py` 產生（2026-12-14，只改 script）。打完 Ch5 終章開放。公會戰備箱（Ch5、Ch6）右鍵開箱，先抽職業再抽裝備；公會特許券 10 張換自己職業自選一件，Ch6 的要打完 Ch6 終章；稀有軍械碎片 3 枚右鍵抽稀有混池，由 Ch6 版的失竊軍械、焰魔、獄髓巨獸的討伐令掉（25%）。戰備箱與特許券來自兩張可重複的討伐令：Ch5（10 枚星輝幣，頭目提洛斯）與 Ch6（15 枚，頭目徘徊者，要打完 Ch6 終章）。頭目材料可以打造雙持 MAC10 與 MG3。設計見 [`04`](design/04_EGSF_System_Integration.md) §13.13。

## 三職業

Ch1 從三個職業中登記一個。登記會移除另外兩個職業的 stage，所以同時只能有一個職業（`kubejs/server_scripts/eg_classes.js`）。被動加成在登入時重新套用。

登記與轉職（2026-12-04）：

- 登記任務的獎勵是 `function egsf:class/register/<職業>`。起始裝備只在**每個人第一次登記**時發（entity tag `eg.class.registered`），所以隊友完成登記任務後，其他人不能再領走另外兩份裝備。前鋒的武器三選一拆成「鍛造部：前鋒武器」，只有第一次就登記前鋒的人（tag `eg.class.first.vanguard`）能領。
- 之後要換職業，接 Ch1 可重複的「轉職申請」，在選擇獎勵挑新職業（`function egsf:class/switch/<職業>`）。只換 stage，不發裝備。
- 手續費從領獎的人自己的背包扣（`class/switch/pay.mcfunction`）：新人試用期（領 Ch3「討伐：Naga」獎勵之前，tag `eg.class.trial_over`）可以免費轉一次；之後每次 8 個裂隙通量。

| 職業 | 登記要交 | 登記獎勵 | 被動加成 | 後續 |
| --- | --- | --- | --- | --- |
| Vanguard（前鋒） | 盾牌 | Simply Swords 鐵長劍、鐵巨錘、鐵戟三選一，鐵胸甲、戰號角（山羊角）、試驗假人 | 最大生命 +6、護甲 +4、擊退抗性 +0.3、法術抗性 +5%；公會每升一段（完成 Ch1–5 各一段，與難度分級同一套）再加最大生命 +3、盔甲韌性 +1、擊退抗性 +0.1、法術抗性 +5%，到第 5 段是最大生命 +21、韌性 +5、擊退抗性 +0.8、法術抗性 +30% | 戰吼：吹戰號角讓 12 格內的怪物鎖定自己 6 秒（被拉的怪會發光）並獲得抗性 I，20 格內的玩家（含自己）獲得回復 II 5 秒，冷卻 12 秒（`eg_vanguard_war_cry.js`）。號角改名為「前鋒戰號角」，稀有度和附魔金蘋果一樣（EPIC），tooltip 寫出效果。Ch3 演習拿鑽石胸甲，並從鑽石長劍、巨錘、戟三選一（只比鐵的多 1 點傷害，打完 Naga 的進化武器仍然更強）。戰吼拉住的龍會被強制降落 6 秒，並被拖到前鋒 8 格內，龍的拉怪範圍 64 格。武器進化（交出舊武器，面板 DPS Ch3 階 15、Ch4 階 22、Ch5 階 30；巨錘線慢，2026-12-08 起單發傷害加重，DPS 多 15%：17.3、25.3、34.5）：長劍 → 正義遺劍 → 日炎 → 覺醒巫妖劍；巨錘 → 聚魂 → 蜂巢之心 → 爐火巨錘；戟 → 魂焰 → 冰語 → 雷霆烙印。Ch5 的第四階交出 Ch4 武器與 6 個裂隙通量。屠龍後「鍛造部：日冕誓約」交其中一把和 8 根龍骨，換公會神裝日冕誓約 · 燎原（Celestisynth 的 `celestisynth:solaris`，材質不改，面板 DPS 36；用 `function egsf:forge/ch5_solaris` 收武器，可重複；軍需處補發不給） |
| Gunner（銃士） | 弓與箭 | TaCZ 格洛克 17 與 60 發 9mm、十字弓與箭、試驗假人 | 移動速度 +8%；射出的箭基礎傷害 ×1.25（`eg_gunner_arrows.js`）；打中怪物時，若 8 格內有前鋒，50% 機率讓怪改追前鋒 3 秒，每隻怪 3 秒內只判定一次（`eg_gunner_threat.js`）；穿滿偵察服／狙擊服時，怪物發現你的距離 ×0.6／×0.5（`eg_gunner_stealth.js`） | 槍匠工作台的配方已移除，槍只從任務取得，全自動的步槍與機槍要等擊敗 Ch5 火龍之後才出現（2026-12-08 從「Ch6 之後」放寬，屠龍獎勵可以是全自動）。槍械路線：Ch1 格洛克 17 → Ch2「軍械部：衝鋒槍」交 4 片鐵板換 MP5A5 → Ch3 銃士演習 M870／M1911 二選一 → Ch4「銃士：火力點」M16A4（三連發）→ Ch5 屠龍槍械三選一。彈藥在彈藥組裝台自己做（銅錠＋火藥），Ch1「軍械部：自己做子彈」教玩家做組裝台，Ch4 子彈線再把彈殼自動化。Enchanted Arsenal 的槍械附魔書只從任務取得（`eg_gun_enchant_gates.js` 會回收其他來源的書，保留同一本書上的原版附魔），用鐵砧合到槍上：Ch3「軍械改裝：第一課」交 4 片 Naga 鱗片，給空尖彈 II，再從淬毒、輕量化 I、照明三選一；Ch4「軍械改裝：第二課」交 4 個裂隙通量，給穿甲 III，再從燃燒彈、震撼彈、重裝 II 三選一。Ch5「軍械部：屠龍槍械」交 6 個裂隙通量，從 SVD、SKS Tactical、SCAR Mk 20 三選一；屠龍後「鍛造部：日冕軍令」交其中一把和 8 根龍骨，換公會神裝日冕軍令 · 貫日（`egsf:corona_decree`，全自動步槍，EGSF 自己的槍包 `tacz/egsf_armory`；用 `function egsf:forge/ch5_corona_decree` 收槍，可重複）。Ch6（隱藏）雷龍鋼分三條線：突擊「蒼雷天威 · 霆鳴」交 M16A4、精準「蒼雷天威 · 天罰」交 Ch5 的槍、弓「蒼雷天威 · 雷弦」交弓或十字弓，各加 2 錠雷龍鋼；換線交另一條線的 Ch6 武器加 1 錠（`function egsf:forge/ch6_thunder_<線>`，可重複） |
| Arcanist（奧術師） | 書與青金石 | Iron's Spells 初學者日誌，治療、遲緩、魔法飛彈捲軸，試驗假人 | 最大法力 +100、法力恢復 +25% | 稀有以上墨水的釀造配方已移除。Ch3 擊敗 Naga 後換火牆術、召喚惱鬼、治愈之環；Ch4 討伐死者之王後換雷鳴長槍、刺骨寒風、神聖守護；Ch5 用卓越墨水換 5 級雷暴（2026-12-08 從 1 級調高，避免被元素湧現比下去）。法杖階梯（配方已移除，每一階交回前一根，`eg_iss_gates.js`）：Ch2「奧術院：長者手杖」交 2 鐵錠 → Ch3「奧術院：匠師之杖」交 2 金錠 → Ch4 帶著同系法袍胸甲，交 4 個裂隙通量換熾金魔杖／冰霜魔杖／雷霆之杖 → Ch5 屠龍後交 8 根龍骨換日冕聖裁 · 焚天（`egsf:corona_judgment`）。法術書階梯（2026-12-13，跟著各章任務發，合成配方不變）：Ch1 初學者日誌 5 格 → Ch3 演習鐵箍書卷 6 格 → Ch3 第一課學徒法術書 8 格 → Ch4 第二課附魔法術書 10 格 → Ch5 雷暴龍鱗法術書 12 格 → Ch6「奧術院：遠古法典」交 1 錠冰龍鋼（12 格、冷卻 -20%）。死者之王不掉猩紅神杖（`kubejs/data/irons_spellbooks/loot_tables/entities/dead_king.json`） |

### 防具線

每章由職業任務發一整套（套裝效果要穿滿 4 件才會觸發）。穿別職業的套裝，或在完成前一章之前就穿上，每件扣 1/4 的懲罰，四件都不對時護甲、韌性和法術強度只剩 25%（`eg_weapon_penalty.js`，套裝效果不受影響）；描述欄會寫出「裝備等級」和「公會權限要求」（`eg_gear_tier_tooltip.js`）。這些套裝的配方由 `kubejs/server_scripts/eg_armor_gates.js` 移除，只從任務拿得到；Iron's Spells 的法袍維持原本的合成方式。

| 章節 | 前鋒（Immersive Armors） | 銃士（LesRaisins Armor） | 奧術師（Iron's Spells） |
| --- | --- | --- | --- |
| Ch2 | 「鍛造部：戰士甲」交 8 鐵錠：殘血最多 +20% 傷害 | 「鍛造部：偵察服」交 8 皮革：移動速度提升 | 「鍛造部：法師袍」交 8 青金石：流浪法師袍 |
| Ch3 | 前鋒演習：重甲（擊退 −50%） | 銃士演習：突擊服（韌性 +15） | 奧術演習：祭司袍 |
| Ch4 | 前鋒：守門：海晶甲（反傷） | 銃士：火力點：醫護服（低血量自動回復） | 奧術師：後援：火／冰／雷系法袍三選一 |
| Ch5 | 「鍛造部：屠龍神聖甲」交 4 裂隙通量：每 60 秒擋一次攻擊 | 「軍械部：屠龍防禦服」交 4 裂隙通量：受到傷害 ×0.85 | 「奧術院：雷系法袍」交 4 裂隙通量 |

Ch6 不分職業，全員同一套「曜星龍魂鎧甲」（`egsf:dragon_soul_<slot>`，2026-12-13 Project Maintainer 決定）：護甲 24、韌性 12，不收 Ch5 防具，一件對應一隻 Boss。

| 部位 | Boss | 材料（`function egsf:forge/ch6_dragon_soul_<slot>`，可重複） |
| --- | --- | --- |
| 靴 | 冰龍 | 火龍鋼 1、冰龍鋼 1 |
| 護腿 | 雷龍 | 火龍鋼 1、雷龍鋼 1 |
| 盔 | 焰魔 | 冰龍鋼 1、雷龍鋼 1、焰魔錠 1 |
| 鎧 | 獄髓巨獸 | 火、冰、雷龍鋼各 1、動力熔岩電池 4 |

穿滿四件且完成 Ch5：受到傷害 ×0.85，再依登記職業加成（前鋒最大生命 +10、銃士移動速度 +10%、奧術師法術強度 +35% 與法力 +500，`eg_dragon_soul_armor.js`）。軍需處不補發，弄丟了再打一件。

每章的公告後面都有一張可重複的「軍需處：補發配給」（`kubejs/data/egsf/functions/quartermaster/`）：選一份那一章的職業配給，檢查職業後從領取人的背包扣費（Ch1–3 星輝幣 3／5／6，Ch4–6 裂隙通量 8／12／15；Ch6 補發的是 Ch5 公會神裝，給弄丟的人拿去龍爐重鑄，2026-12-12），給轉職或弄丟裝備的人用。武器的 NBT 照抄任務獎勵，改任務數值時要一起改。

Vanguard 有一個職業技能（戰吼），Gunner 和 Arcanist 目前只有起始裝備與被動加成。Arcanist 的法術是 Iron's Spells 本身的內容。進化任務沒有限制職業，任何人交得出材料都能領；Simply Swords 的獨特武器不會隨機掉落，只從進化任務取得。

## 章節解鎖

- Ch0–3：每章的第一個任務**沒有**依賴前一章，開新世界就能看到並開始 Ch0–3 的任何一章。章內任務照順序解鎖。
- Ch4：第一個任務依賴 Ch3 擊敗 Naga。
- Ch5：第一個任務依賴 Ch4「討伐完成：死者之王」。
- Ch6–11：沒有依賴 Ch5。

**維度門檻**（`kubejs/startup_scripts/eg_dimension_gates.js`）：

- 進入暮色森林需要 `eg.gate.first_hunt_ready`，也就是領過 Ch2「四個部門都點頭了」的獎勵。Ch3 的任務雖然一開始就看得到，但沒完成 Ch2 開不了傳送門。
- 進入 Ad Astra 的任何星球或軌道需要 `eg.gate.astral_license_preapproved`。目前沒有任務發這個 stage（Ch7 預告章節原本會發，已拿掉），所以 v1.0.0 不能上太空。

**職業限定任務**：三職業的演習（Ch3）、守城準備（Ch4）、遺兵覺醒、法器調律、軍械改裝與奧術院的法術任務（雷暴、焚城、震獄），都多了一個 FTB Quests 的 `gamestage` 條件，只有對應職業能完成。「演習完成」與「職業就位」是任一完成即可，單人不會卡住。`eg_classes.js` 會把職業 stage 同步成同名的實體標籤，因為 FTB Quests 的 `gamestage` 任務在這個 pack 讀的是實體標籤。

Ch1–3 要不要改成依序解鎖，還沒決定。

## Ch6–11

這幾章只有說明文字與少量提交任務，完成後發放 stage，但沒有對應的玩法、Boss 或系統。

例外是 Ch6「龍族的回應」，2026-12-12 開放（Project Maintainer 決定），接在 Ch5「終章：災變與龍」之後：用 Create 做龍爐建材與胚料、點燃火龍爐、灌注火龍鋼，再同時開放冰龍封境、雷龍空襲兩張討伐令（`egsf_warrant ch6_ice_dragon`、`ch6_lightning_dragon`），各自換冰龍鋼、雷龍鋼與職業裝備；兩種龍鋼都拿到後開放 Cataclysm 的焰魔、獄髓巨獸討伐令，兩隻都打倒就是終章。版面從左到右是龍爐 → 冰龍與雷龍 → Cataclysm → 終章，銃士的三條武器線排在最下面。

2026-12-04 決定：v1.0.0 先隱藏這六章（章節檔的 `always_invisible: true`），玩家的任務書看不到；Ch6 已於 2026-12-12 拿掉這一行。檔案和任務 ID 都保留，之後要重新開放時，刪掉那一行即可。開了編輯模式的管理員還是看得到。

| 章 | 標題 | 預告的方向 | 發放的 stage |
| --- | --- | --- | --- |
| 6 | 第 6 章：龍族的回應（已開放） | 龍鋼灌注（火、冰、雷龍鋼）、冰龍與雷龍討伐令、換職業裝備（前鋒餘燼終誓 · 星焰、銃士蒼雷天威三條線、奧術師霜淵聖諭 · 凜冬）、全職業防具「曜星龍魂鎧甲」、Cataclysm 升階 Boss 討伐令（焰魔、獄髓巨獸）與它們的奧術師法術（奧術院：焚城、震獄，2026-12-13）、終章「龍族的回應」（兩隻都打倒，kill task 全隊共用）；備戰「炊事部：屠龍宴」（牧羊人派、壽司拼盤）、「工程部：避雷與補牆」（避雷針、深板岩圓石）與軍需處補發（2026-12-12） | `eg.chapter.6.mid_gear`（終章發，公會階級 C★ · 曜星）與每人一枚紫討伐獎章（遺物鑑定所星界池） |
| 7 | 【預告】第 7 章：星界遠征準備 | Ad Astra 發射準備、材料分艙、Create 加工計畫 | `eg.chapter.7.astral_prep`（`eg.gate.astral_license_preapproved` 留給正式的 Ch7，預告章節不再發） |
| 8 | 【預告】第 8 章：月球 / 火星前哨站 | 降落點、短期生存、前哨站評級 | `eg.chapter.8.outpost_rating` |
| 9 | 【預告】第 9 章：跨職業融合 | Spellblade、Arcane Ballistics 等融合職業、星界灌注 | `eg.chapter.9.hybridization`、`eg.gate.fusion_certified` |
| 10 | 【預告】第 10 章：終局災厄 | 禁忌研究、星界兵站、終局 gate | `eg.chapter.10.endgame_calamity`、`eg.gate.endgame_preapproved` |
| 11 | 【預告】第 11 章：後終局挑戰 | 神格化兵裝、太空電梯、稱號收藏、重複挑戰 | `eg.chapter.11.postgame`、`eg.gate.postgame_archived` |

## 設計有、實作還沒有

以下是設計文件提過、但 Ch0–5 目前沒有的東西，避免把設計當成已實作：

- **Guild Tier**（`03` §3）：公會共同的進度階級。目前只有 Ch1「本部驗收：E 級」這個名字，沒有階級系統。
- **Class Setup 簡報**（`03` §4）：每個大階段告訴三職業各自該準備什麼。Ch3、Ch4 有三職業分開的準備任務，Ch2、Ch5 沒有。
- **職業技能、裝備鎖、轉職與融合職業**（`03` §5–6）：目前只有 Vanguard 的戰吼；進化任務也沒有限制職業。
- **龍災的分段戰鬥**（`04` §5）：設計是警告 → 準備 → 波次 → 空戰 → 破甲 → 元素盾 → 核心階段。目前是第 8 波召喚一條龍，由龍自己的 AI 戰鬥。
