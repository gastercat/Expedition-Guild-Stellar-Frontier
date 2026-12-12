# 相容性（Compatibility）

本文件彙整 Expedition Guild: Stellar Frontier 目前的相容性策略。內容以本次文件整理時的 Repo 狀態為基礎，尤其是 `pack.toml`、`mods/*.pw.toml`、Release notes 與既有文件。

## 證據與狀態標籤

- `CURRENTLY_INSTALLED`：目前 `index.toml` 與對應的 `mods/*.pw.toml` metadata 中存在。
- `TESTED`：有具名 runtime test 或 Release 紀錄支持；只有 metadata 存在不構成 runtime evidence。
- `PLANNED`：設計或 roadmap 方向，不是目前安裝狀態的事實。
- `DEFERRED`：刻意排除於目前已授權範圍之外。
- `HISTORICAL`：保留較早 baseline 的證據，不是目前的相容性權威。

目前安裝狀態的權威來源是 `pack.toml`、`index.toml` 與 `mods/*.pw.toml`。歷史筆記與設計文件不得覆蓋這些檔案。`CURRENTLY_INSTALLED` 不代表已完整整合、完成平衡或通過 runtime verification。

## Minecraft／Loader

- Minecraft：`1.20.1`
- Loader：Forge
- Forge：`47.4.10`
- Java 目標版本：17
- Mod 管理器／pack format：packwiz（`packwiz:1.1.0`）

## 核心相容性原則

- 優先維持 Minecraft 1.20.1 Forge 相容性。
- 讓 Create 維持後勤主軸，而不是完整工業過載路線。
- 避免加入會把 Create 擠出原定角色的大型高複雜度工業模組組合。
- 避免早期 loot 跳過 Boss Gate、defense gate、Create 後勤或 Ad Astra 進度。
- 避免單一 Mod 的裝備數值壓過主要進度線。
- 優先採用能透過 FTB Quests、KubeJS 與 GameStages 說明並控制節奏的 Mod。
- 高風險內容應以小批次加入並執行 smoke test，避免一次大量加入 Mod。

## 已知核心系統

### 任務／進度（Quest／Progression）

- FTB Quests
- Item Filters
- Game Stages
- KubeJS
- Rhino
- Bookshelf

目前說明：FTB Quests Chapter 0-11 已存在。GameStages 獎勵與職業 stage 基礎已存在。KubeJS 目前是 passive stage naming skeleton，不是完整 gameplay automation layer。

### 效能

- Embeddium
- ModernFix
- FerriteCore
- Entity Culling
- Clumps
- spark（`spark-1.10.53-forge.jar`，GPL-3.0-only，Modrinth `l6YH9Als`／`4FXHDE9F`）為 `CURRENTLY_INSTALLED`。效能 profiler，本身不優化任何東西，用來判斷卡頓在 server（`/spark tps`）還是 client，以及卡在哪個 mod（`/spark profiler`）。`profiler stop` 會把報告上傳到 spark 的公開網站。沒有前置，`side = "both"`，兩端都能分析。沒有覆寫設定。
- Chunky（`Chunky-1.3.146.jar`，GPL-3.0-only，Modrinth `fALzjamp`／`4FTDk9wv`）為 `CURRENTLY_INSTALLED`。預先生成地圖，開服前用 `chunky spawn`、`chunky radius`、`chunky start` 把出生點附近生成好，多人跑圖時 server 比較不會卡。只有指令，不影響玩法。沒有前置。Modrinth 標成 client 與 server 都可選，設 `side = "both"`，單人遊戲也能用。沒有覆寫設定。
- ImmediatelyFast（`ImmediatelyFast-Forge-1.5.5+1.20.4.jar`，LGPL-3.0-or-later，Modrinth `5ZwdcRci`／`rvsLEEZU`）為 `CURRENTLY_INSTALLED`。把文字、HUD、地圖這類 immediate mode 渲染合併成較少的 draw call。檔名寫 1.20.4，但 `mods.toml` 的 Minecraft 範圍是 `[1.20,1.20.4]`，Modrinth 也標了 1.20.1。沒有前置，`side = "client"`。39 個 mixin 都在改渲染，屬於 client 端高風險，需要在 Windows 內顯確認。沒有覆寫設定。
- Gnetum（`gnetum-2.5.2+1.20.1-forge.jar`，LGPL-3.0-only，Modrinth `7MoE34WK`／`hAhtTdKX`）為 `CURRENTLY_INSTALLED`。把 HUD 先畫進 framebuffer，再分散到好幾個 frame 更新，降低每個 frame 畫 HUD 的成本。作者在 Modrinth 頁面註明 1.20.1 和 ImmediatelyFast 完全相容而且推薦一起用。沒有前置，`clientSideOnly=true`，`side = "client"`。13 個 mixin 改 HUD 渲染，屬於 client 端高風險：HUD 會比畫面晚幾個 frame 更新，如果看到 HUD 閃爍、殘影或某個 mod 的 HUD 不見，先移除 Gnetum 再測。沒有覆寫設定。

### 工具／地圖／多人

- JEI
- Jade
- AppleSkin
- Xaero's Minimap（`xaerominimap-forge-1.20.1-26.6.0.jar`）與 Xaero's World Map（`xaeroworldmap-forge-1.20.1-1.47.0.jar`）為 `CURRENTLY_INSTALLED`，All Rights Reserved（packwiz 只記錄下載連結）。2026-12-02 從 CurseForge 的 Minimap `25.3.13`／World Map `1.40.16` 一起升級並改為 Modrinth 來源：World Map `1.47.0` 只要有裝 Minimap，就要求 Minimap `>=26.4.0`，Minimap `26.6.0` 也要求 World Map `>=1.44.0`，所以兩個必須同時升級。必要前置 XaeroLib `1.7.3` 已用 jar-in-jar 包在兩個 jar 裡，不另外安裝。作者 changelog 在這段期間沒有改設定鍵或地圖存檔格式；Minimap `26.2.0` 起內建 Waystones 支援，會自動把傳送石加成路標。有改動渲染，屬於 client 端高風險。沒有覆寫設定。
- Waystones
- GraveStone Mod（`gravestone-forge-1.20.1-1.0.35.jar`，All Rights Reserved，Modrinth `gravestone-mod`／`q9kZE5Xo`）與 Gravestone x Curios API Compat（`gravestonecurioscompat-1.20.1-Forge-4.2.1.jar`，MIT，`gravestone-x-curios-api-compat`／`7AyO4kKS`）、前置 BaguetteLib（`baguettelib-1.20.1-Forge-2.0.7.jar`，MIT，`baguettelib`／`mq1VyENB`）為 `CURRENTLY_INSTALLED`。Compat 需要 gravestone `[1.0.2,)`、Curios `[1.20.1,)`、BaguetteLib `[1.0.0,)`，pack 內都符合。Modrinth 把 compat 與 BaguetteLib 標成 client unsupported，但單人與區網遊戲的 server 跑在 client 裡，所以兩者都設 `side = "both"`。用途：死亡時背包與 Curios 飾品欄收進墓碑。Gravestone 在 `keepInventory` 開啟時不放墓碑（`DeathEvents` 先檢查 gamerule），所以 Ch0「公會死亡保險」可以讓隊伍選擇：選擇獎勵執行 `egsf:death/keep_on`／`keep_off`，切換 `keepInventory` 並全服公告。沒有覆寫設定，維持 1.0.35 預設：`break_pickup = true`（敲掉墓碑放回背包）、`only_owners_can_break = false`（隊友也能敲）、`sneak_pickup = false`、`spawn_ghost = false`、`enable_obituary = true`。
- ClientSort（`clientsort-forge-3.82.2+1.20.1.jar`，Apache-2.0，Modrinth `K0AkAin6`／`QPYhscAG`）為 `CURRENTLY_INSTALLED`。背包與箱子整理：畫面上的按鈕或滑鼠中鍵整理、補滿堆疊、轉移物品。選它而不是 Quark，因為 Quark 1.20.1 只會用到 150 多個模組裡的一兩個。前置 Cloth Config 是可選（`[11,)`，pack 內為 `11.1.136`），用來開設定畫面。Modrinth 標成 server 可選；server 也裝時，整理改由 server 一次完成，不用 client 模擬一連串點擊，多人有延遲時比較不容易出錯，所以設 `side = "both"`。mixin 只改容器畫面與 slot，不動渲染。Sophisticated Backpacks 在背包畫面也用中鍵整理，兩者可能同時觸發，需要在 client 確認。沒有覆寫設定，所有快捷鍵預設都沒綁。
- Better Zoom（`betterzoom-forge-1.20.1-3.1.1.jar`，MIT，Modrinth `rOY9XqdO`／`fZ9eDToF`）為 `CURRENTLY_INSTALLED`。按住鍵放大視角，放大時可以用滾輪調倍率。沒有前置，`clientSideOnly=true`，`side = "client"`。選它而不是 Just Zoom，因為 Just Zoom 要多裝 Konkrete，授權也是自訂條款。預設按鍵會衝突：放大 `C` 跟 TACZ 趴下、Sophisticated Backpacks 背包互動、Terramity slam 撞在一起，調倍率的數字鍵盤 `+` 跟 Xaero 立刻加路標撞在一起。所以 pack 用 Default Options 改預設：放大改成 `;`，調倍率的兩個鍵解除綁定（滾輪還是可以調）。開放給所有職業會不會削弱銃士瞄準鏡的價值，RC 後再看回饋。沒有覆寫設定。
- Default Options（`defaultoptions-forge-1.20.1-18.0.5.jar`，All Rights Reserved，packwiz 只記錄下載連結，Modrinth `WEg59z5b`／`AVz3mvZZ`）為 `CURRENTLY_INSTALLED`。讓 pack 自訂 mod 的預設按鍵。前置 Balm `[7.0.0,)`，pack 內為 `7.3.38`。`side = "client"`。預設檔是 `config/defaultoptions/keybindings.txt`，格式和 `options.txt` 一樣是 `key_<名稱>:<按鍵>[:<修飾鍵>]`（`KeyMappingDefaultsHandler` 的正規表示式 `key_([^:]+):([^:]+)(?::(.+))?`）。只會改玩家還停在原本預設的鍵，玩家自己改過的會跳過。2026-12-08 起放整個 pack 的 206 個按鍵：以 Project Maintainer 整理好的 `options.txt` 為準，只取 `key_` 開頭的行（音量、畫面、語言等個人設定不放），再照 Project Maintainer 的決定拆開三組衝突：FTB Chunks 的地圖不綁鍵（M 只開 Xaero 世界地圖，圈地從背包側邊按鈕進）、Enigmatic Legacy 的法術石技能從 K 改成 `'`（K 只切換視角）、TaCZ 的瞄具倍率從 V 改成 `.`（V 只剩近戰）。拿槍時 G（切換射擊模式／飾品欄）、Z（改裝／放大小地圖），Terramity 的技能鍵，以及 Alt（Create 工具帶／Iron's 法術欄）維持重疊，測到真的撞到再改。原版按鍵中，切換視角（F5 → K）與全螢幕（F11 → `\`）也改了。
- Balm
- Simple Voice Chat
- FTB Teams
- FTB Ultimine（`ftb-ultimine-forge-2001.1.8.jar`，All Rights Reserved，經 CurseForge 下載，project／file `386134`／`7880472`；需求 Architectury `>=9.2.14`、FTB Library `>=2001.2.1`，pack 內為 `9.2.14`、`2001.2.12`）為 `CURRENTLY_INSTALLED`。連鎖挖礦：按住連鎖鍵（預設 `` ` ``）挖礦、砍樹，也能一次收成作物、犁田、剝樹皮。2026-12-02 生存試玩回饋後加入。沒有覆寫設定：預設一次最多 64 格、每格消耗飢餓值（`exhaustion_per_block` 20）、不消耗經驗、不需要工具。設定在 `world/serverconfig/ftbultimine-server.snbt`，要改預設值時放 `defaultconfigs/ftbultimine/`；上限也可以用實體屬性 `ftbultimine:max_blocks_modifier` 個別調整。
- FTB Chunks
- FTB Library
- Architectury API
- Item Borders（`ItemBorders-1.20.1-forge-1.2.2.jar`，CC BY-NC-ND 4.0，經 Modrinth 下載，project／version `item-borders`／`JUW31p4D`，2024-11）為 `CURRENTLY_INSTALLED`，`side = "client"`。前置 Iceberg `>=1.1.16`、Prism `>=1.0.5` 已在 pack 裡，Legendary Tooltips 為選用相依。背包格子外框，改動物品欄渲染，屬於 client 端高風險，需要在 Windows 內顯確認。覆寫 `config/itemborders-common.toml`（Iceberg 註冊為 `COMMON` 類型）：`auto_borders` 由 `true` 改 `false`、`legendary_tooltips_sync` 由 `true` 改 `false`，只讓 `manual_borders` 列出的公會裝備有外框，顏色照第一次發放那一章的公會階級（`04` §13.5，Project Maintainer 2026-12-06 決定）。槍都是 `tacz:modern_kinetic_gun`，用 Iceberg 的 NBT selector `&GunId=<槍>` 區分；公會附魔書用 `&egsf_guild_issued`。
- Legendary Tooltips（`LegendaryTooltips-1.20.1-forge-1.4.5.jar`，CC BY-NC-ND 4.0）與前置 Iceberg（`Iceberg-1.20.1-forge-1.1.25.jar`，需求 `>=1.1.13`）、Prism（`Prism-1.20.1-forge-1.0.5.jar`，需求 `>=1.0.3`）為 `CURRENTLY_INSTALLED`。依物品稀有度幫 tooltip 加上邊框，讓 Boss 掉落與進化武器看起來更特別。三個都設 `side = "client"`，dedicated server 不會載入，所以 CI 的 server smoke test 看不到它們的問題。改動 tooltip 渲染，屬於 client 端高風險，需要在 Windows 內顯確認。沒有覆寫設定；公會裝備的框用 resource pack 的 `kubejs/assets/legendarytooltips/frame_definitions.json`（2026-12-08）：材質 `kubejs/assets/egsf/textures/gui/tooltip_frames.png`（`scripts/art/build_tooltip_frames.py` 產生），selector 用 `^裝備等級：<字母>` 比對 `eg_gear_tier_tooltip.js` 加的那一行，日冕聖裁用物品 ID、優先度較高。設定檔的 `priorities` 沒有 `-1` 時，資料定義的框會排在最前面（`LegendaryTooltipsConfig`，javap），所以不用改設定。
- Enchantment Descriptions（`EnchantmentDescriptions-Forge-1.20.1-17.1.21.jar`，LGPL-2.1，Modrinth `enchantment-descriptions`／`OPgBRfTQ`，2026-02）為 `CURRENTLY_INSTALLED`（2026-12-11）。附魔書和附魔過的裝備，tooltip 會多一行附魔說明，讓玩家看得懂軍需處賣的附魔書在做什麼。前置 Bookshelf `[20,)`，pack 內為 `20.2.15`；`mods.toml` 的三個相依都是 `side="CLIENT"`，所以設 `side = "client"`，dedicated server 不會載入，CI 的 smoke test 看不到它的問題。沒有 mixin，只改 tooltip 文字。說明來自各 mod lang 檔的 `enchantment.<id>.desc`：原版附魔的繁中由本 mod 提供；Enchanted Arsenal（10 條）只有 `en_us`，槍械附魔的說明會是英文。沒有覆寫設定。
- 中文語系橋接模組｜ChineseBridge（`ChineseBridge-forge-1.20.x-260731.jar`，MIT，CurseForge `chinesebridge`／project `1636457`、file `8562508`，2026-07）為 `CURRENTLY_INSTALLED`（2026-12-12）。pack 裡 85 個語系 namespace 只有 7 個有完整繁中，缺 23,003 條，其中 19,172 條 mod 自己有簡中；Minecraft 找不到 zh_tw 時直接退回 en_us，不會用 zh_cn。這個 mod 在 client 啟動時掃描 `mods/` 與 `resourcepacks/` 的中文語系，用內建的 opencc4j 1.8.1 加一張原版官方譯名對照表（例如生態域、生怪磚、殭屍豬布林）產生缺少的 zh_tw／zh_hk／zh_cn，寫成 `resourcepacks/ChineseBridge-*.zip`，並把它加進 `options.txt` 的 `resourcePacks`、放在最高優先。來源沒變時用 `ChineseBridge-state.json` 的 hash 快取略過。只依賴 Forge 與 Minecraft；進入點先檢查是不是 client，所以設 `side = "client"`（2026-12-12 用 `side = "both"` 在本機 dedicated server 試過：jar 裡三個舊 package 都標 `@Mod("tchineseb")`，Forge 照樣當成一個 mod 載入，沒有錯誤）。授權 MIT，packwiz 匯出時把 jar 包進 `.mrpack` 的 `overrides/mods/`。待遊戲內確認：產生的資源包放在最高優先，會不會蓋過 `kubejs/assets/*/lang/zh_tw.json`（之後自己翻的公會譯名要贏）；有沒有跟 Default Options 的 `options.txt` 打架。沒有覆寫設定。 連簡中都沒有的 namespace 由 pack 自己翻，放 `kubejs/assets/<namespace>/lang/zh_tw.json`（2026-12-12 第一批：`invmod`、`enchanted_arsenal`、`createtaczauto`、`ftbteams`、`ftbultimine`、`customglint`、`aggroindicator`、`betterzoom`）。2026-12-12 第二批：`xaerominimap`、`xaeroworldmap`、`mcwroofs`、`mcwpaths`、`mcwwindows`、`mcwfurnitures`、`mcwdoors`、`mcwbridges`，只寫 mod 的 zh_cn／zh_tw 都沒有的 key；語言檔是逐 key 合併的，其餘照樣由 mod 自帶或 ChineseBridge 提供。2026-12-12 第三批：其他 42 個 namespace 剩下的 key（Celestisynth、Waystones、Gateways、Iron's Lib、Embeddium 等）。Enchantment Descriptions 只翻提示訊息，其他是 pack 沒裝的 mod 的附魔說明，不翻。Celestisynth 的武器名沿用 mod zh_cn（炎日、初月、肆風、嚎鬼、蓮華、謐靜星落），zh_cn 沒有的 Frostbound、Keres 譯成「霜縛」「噬血」。2026-12-12 第四批：ChineseBridge 只轉「沒有自帶 zh_tw」的 mod，自帶 zh_tw 但沒翻完的 mod（缺 key，或 key 在但值還是英文）不會被補到。暮色森林 1,286 條、Create 278、Sophisticated Backpacks 110、Create Connected 91、Iron's Spells 88、Jade 70，以及 JEI、Waystones、TaCZ、Farmer's Delight、Entity Culling 的零星幾條，共 1,956 條，從各 mod 自己的 zh_cn 用 ChineseBridge 內建的 OpenCC 字典（`opencc4j-1.8.1` 的 STPhrases／STCharacters／TWPhrases／TWVariants）轉成繁中，再修正 OpenCC 的誤轉（側麵、被髮送、專案這類）與台灣用語。暮色森林的 Boss 名字（Naga、Hydra、Minoshroom、Ur-Ghast）照任務書維持英文。Lightman's Currency 另見上面那一條。這些 namespace 已經有 zh_tw，ChineseBridge 不會再產生。Enchanted Arsenal 的穿甲說明在原檔用錯 key（`armour_peircing.desc`），所以兩個 key 都寫。 2026-12-12 遊戲內發現：第一次啟動時它只在記憶體裡選了資源包、沒有存進 `options.txt`，第二次起又因為來源沒變而略過，資源包一直沒啟用，靠它轉的 mod 全是英文（Project Maintainer 在資源包畫面手動啟用後就變中文）。`kubejs/client_scripts/eg_chinese_bridge_enable.js` 在進世界時檢查，沒選就把它加到已選清單最上層，用 `Options#updateResourcePacks` 存檔並重新載入一次。它在 `mod_resources` 之上，所以 ChineseBridge 有轉的 namespace，`kubejs/assets` 的 zh_tw 會輸給它。
- Glint & Glamour（`Glint-and-Glamour-1.9.0-1.20.1.jar`，MIT（要標註作者 TunaMods），Modrinth `EPurgfyc`／`X6p7lSQb`，2026-10；mod ID `customglint`，內含 jarJar 的 `glint-and-glamour-api` 1.9.0，沒有其他前置）為 `CURRENTLY_INSTALLED`（2026-12-09）。只用來給公會神裝寫自己的光澤：物品 NBT 的 `customglint:{layers:[...],glowing:1b}`，目前只有前鋒 Ch6 的「餘燼終誓 · 星焰」（`function egsf:forge/ch6_fire_dragonsteel_starforged`），因為它跟 Ch5 的日冕誓約是同一個物品 id，Solaris 本身又會發光。玩家自己做光澤的東西全部關掉（`eg_glint_gates.js`）：移除全部 20 個配方（光澤工作台、光澤袋、光澤／發光鑲飾、鑲飾粉、淚滴），往所有 `chests/` 戰利品表塞光澤鑲飾的 `glint_trim_loot_modifier` 用 `kubejs/data/customglint/loot_modifiers/` 覆寫成 `random_chance 0.0`。`/glint` 指令需要權限等級 2。它有 9 組 client 端 mixin（GeckoLib 防具、Ice and Fire、Artifacts 等，`required:false`），算 client 端高風險；它自己的成就分頁還在，但拿不到物品，不會觸發。
- FancyMenu（`fancymenu_forge_3.11.0_MC_1.20.1.jar`，DSMSL v3.1（作者自訂，禁止重新上傳 jar；packwiz 只記 Modrinth 下載連結），project／version `fancymenu`／`4VcHUFQp`，2026-11）與前置 Konkrete（`konkrete_forge_1.8.0_MC_1.20-1.20.1.jar`，Apache-2.0，`>=1.6.1`）、Melody（`melody_forge_1.0.3_MC_1.20.1-1.20.4.jar`，MIT，`>=1.0.0`）為 `CURRENTLY_INSTALLED`，三個都是 `side = "client"`。用途：主選單門面（Project Maintainer 2026-12-06 決定排在 v1.0.0 前）。版面 `config/fancymenu/customization/egsf_title_screen.txt`：背景圖、左上 logo、中文副標（文字元件，預設白字），單人／多人／模組／選項／離開五顆按鈕移到左側並換成深底金框的九宮格材質，語言與協助工具按鈕只移位置（圖示畫在原版材質上），隱藏 Realms 按鈕、原版 logo 與閃爍標語；副標關掉捲動（`user_scrolling = false`，預設 `true`，否則文字框右邊會出現捲軸）；`customizablemenus.txt` 啟用 `TitleScreen` 的自訂。座標是 GUI 單位、錨點左上，1080p 自動縮放（480×270）與 768p（455×256）都放得下。素材在 `config/fancymenu/assets/`：背景由 Project Maintainer 用 GPT 產生、logo 用 Gemini 產生，Claude 用程式補上「EXPEDITION GUILD」中間的空格、去背、裁成 16:9 並把左側壓暗；按鈕材質由程式產生。版面格式取自 3.11.0 jar（`ElementBuilder` 對缺少的鍵用預設值、`TextElement$SourceMode` 為 `direct`／`resource`）與其他 FancyMenu 3.x 模組包的編輯器輸出，第一次使用，需要遊戲內確認。改動選單渲染，屬於 client 端高風險，需要在 Windows 內顯確認。覆寫 `config/fancymenu/options.txt`（Konkrete config 格式，只寫要改的鍵，其餘由 `Config#syncConfig` 補預設值）：`show_customization_overlay` 由 `true` 改 `false`，玩家不會看到給包作者用的編輯工具列；編版面時按 `Ctrl+Alt+C` 叫出來。鍵名與預設值取自 3.11.0 jar 的 `de.keksuccino.fancymenu.Options`。
- Lightman's Currency（`lightmanscurrency-1.20.1-2.3.0.6.jar`，Apache-2.0，Modrinth `lightmans-currency`／`CmqiNDe3`，2026-10）為 `CURRENTLY_INSTALLED`（2026-12-11）。玩家商店（自動販賣機、交易終端）、拍賣所、錢包、銀行與 ATM。沒有必要前置，Patchouli、Curios 為選用且已在 pack 裡；選用的 Lightman's Discord 不裝。`side = "both"`。覆寫 `config/lightmanscurrency/MasterCoinList.json`：只留一條 `main` 鏈，三種星輝幣 1:10:10，附自己的 ATM 兌換按鈕；預設的銅幣到獄髓幣、`emeralds` 鏈與巧克力幣副鏈都拿掉（`CoinAPIImpl` 只要求至少一條 `main`）。覆寫 `config/lightmanscurrency-common.txt`（由 `true` 改 `false`）：`crafting.coin_mint` 的 `canCraftCoinMint`、`canMint`、`canMelt`（`canMelt` 預設已是 `false`），`events` 的 `chocolate`、`startingRewards`、`lootReplacements`，`villagers` 的 `piglinsBarterCoins`、`addCustomWanderingTrades`、`addBanker`、`addCashier`，`loot.entities.enabled`、`loot.chests.enabled`，`structures` 的 `villageHouses`、`ancientCity`、`idasStructures`。村民改價（`villagers.modification.change*Trades`）預設已是 `false`。覆寫 `config/lightmanscurrency-server.txt`：`auction_house.auctionFeeRate` 由 `0` 改 `5`、`auctionSubmitFee` 由 `"null;empty"` 改 `"coin;1-egsf:star_coin"`（格式照 config 註解的範例）、`storeFeeInServerTax` 由 `true` 改 `false`，讓手續費直接消失；`bank_accounts.interest` 預設已是 `0.0`。預設用 Lightman's 幣標價的選項改成星輝幣，否則載入時報 `is not a valid coin`：`enchantments.moneyMendingRepairCost` 改 1 枚星輝幣、`moneyMendingBonusForEnchantments` 改 4 枚、`compat.claim_purchasing.claimPrice` 改 1 白金、`forceloadPrice` 改 1 星界（買領地預設關閉）。金錢修補是寶藏附魔（`isTreasureOnly`），每點耐久扣 1 枚星輝幣，是玩家自選的回收管道。`SeasonalEvents.json` 清空（內建的聖誕節活動會發巧克力幣）。理由：星輝幣只從合約板發出，玩家之間的交易只是換手，拍賣手續費是回收管道（`PROGRESS.md`「公會本身」）。Lightman's 載入時會整份重寫自己的 config（`ConfigFile.reload`），檔內註解留不住，給服主的建議範圍寫在 `.claude/skills/server-pack/SERVER_README.txt`，`/server-pack` 打包時放進 zip。錢包、ATM、販賣機的配方用錠和皮革，不用 Lightman's 的幣，拿掉預設幣不影響合成。2026-12-12 精簡（Project Maintainer 決定）：`kubejs/startup_scripts/eg_lc_simplify.js` 的 `global.egsfLcHidden` 決定哪些物品要藏，`server_scripts/eg_lc_simplify.js` 拿掉它們的配方，`client_scripts/eg_lc_simplify.js` 用 `JEIEvents.hideItems` 從 JEI 藏起來；已經放下去的方塊照常運作。一定藏的是舊的預設幣（含巧克力幣、錢幣堆、錢幣方塊）、鑄幣機、指令商店、非橡木的木頭版本與非預設顏色；另外藏掉扭蛋、拉霸、付費門、票券、稅收器、商店介面、存錢筒、冰箱、卡片桌、書櫃店、2x2 架子、盔甲架。拍賣台保留，拍賣所一開始就開放（「交易所入門」的拍賣那一步改成做拍賣台）。ChineseBridge 會跳過自己有附 zh_tw 的 mod，Lightman's 的 zh_tw 只翻了一半（2,268 條缺 1,116 條），所以 `kubejs/assets/lightmanscurrency/lang/zh_tw.json` 補上玩家看得到的 349 條（config 畫面、被藏起來的功能與遠古幣不翻），並把拍賣、ATM、販賣機分頁的 47 條改寫成白話。2026-12-12 加 `config/lightmanscurrency-client.txt`（從遊戲產生的完整檔案改 4 項）：`time.timeFormatting` 由 `"MM/dd/yy hh:mmaa"` 改 `"yyyy/MM/dd HH:mm"`；`network_terminal.defaultSortMode` 由 `"lightmanscurrency:name"` 改 `"lightmanscurrency:recent"`，交易終端先列最近有交易的店；`tax_warnings` 的 `serverTaxWarning`、`playerTaxWarning` 由 `true` 改 `false`（稅收器已經藏起來）。錢包餘額的 HUD（`wallet_hud.enabled`）預設就開著，不用改。2026-12-12 介面換成公會交易所風格（Project Maintainer 從 GPT 概念圖挑 A 方向：羊皮紙、金框、夜藍星角飾）：`scripts/art/build_lc_gui.py` 從 jar 讀原圖，只依原版灰階逐色替換，版面不動，輸出 48 張到 `kubejs/assets/lightmanscurrency/textures/gui/`（Lightman's 是 Apache License 2.0，這些是改作）。底板維持淺色，因為畫面文字固定畫成 `0x404040`；`generic_background.png` 是九宮格、邊框 16 像素，角飾 7 像素放得下。分頁被選中時圖示會變暗一半（`TabButton`），所以選中的分頁用羊皮紙、其他用夜藍。成交按鈕維持綠色，只把亮邊改成金色。`transaction_register.png` 是白色收據，沒有改。升級 Lightman's 後要重跑 script，看新版有沒有改貼圖。

### Create 後勤

- 狀態：`CURRENTLY_INSTALLED`
- Metadata：`create-1.20.1-6.0.8.jar`
- Modrinth project／version：`LNytGWDc`／`8amzvn9x`
- 目前 metadata 中沒有明示的 `pin` 欄位。
- 測試狀態：v0.8.1 RC smoke-test 紀錄中為 `TESTED`。
- 設定：`config/create-client.toml` 只覆寫 `client.mainMenuConfigButtonRow` 為 `0`（預設 `2`），拿掉主選單上的 Create 設定按鈕（護目鏡圖示），它會插進 FancyMenu 排好的按鈕之間；Create 的設定仍可從「模組」清單打開。Forge config 缺少的鍵會自動補上預設值。2026-12-06 smoke test 確認。
- Create: TaCZ Automation（`createtaczauto-1.4.8-forge-1.20.1.jar`，All Rights Reserved，作者允許 CurseForge／Modrinth 模組包使用，經 Modrinth 下載，project／version `ODSZapix`／`3MDrzPVe`）為 `CURRENTLY_INSTALLED`。CurseForge 上有 1.5.0，但 Modrinth 的 1.20.1 Forge 最新版是 1.4.8。Ch4 子彈線用它把黃銅粒壓成彈殼，6 個彈殼加 1 小撮火藥合成 6 發子彈；**沒有任何配方會產出槍**，所以不會繞過 `eg_tacz_gates.js`。`mods.toml` 只宣告依賴 `minecraft`，Create 與 TaCZ 由 pack 自己保證。jar 只註冊物品，沒有 mixin。17 種彈殼都由黃銅粒壓成，靠工作盆的過濾格選口徑（`BasinRecipe` 用 `basin.getFilter().test(產出)` 過濾，bytecode 確認）。`kubejs/server_scripts/eg_create_supply.js` 移除 `emxarms` 槍包的 14 條配方（子彈與彈殼），因為它們沒有載入條件，會在 JEI 做出無效的子彈。`fibers` 與 `lradd` 的配方帶 `forge:mod_loaded` 條件，沒裝對應 mod 就不會載入，不用刪；`lradd` 的會在之後加 CIBR 槍包與 LesRaisins 時自動生效。server log 會留 3 條無害的警告：`pile_to_pinch`、`pinch_to_pile_recipe` 用到 Create Big Cannons 的物品（加 CBC 後就會正常），`large_gunpowder_recipe_2` 是 mod 本身 JSON 寫錯。沒有覆寫設定。
- Create: Connected（`create_connected-1.2.4-mc1.20.1-all.jar`，mod ID `create_connected`，AGPL-3.0-or-later，經 Modrinth 下載，project／version `create-connected`／`WVKJEmNH`，2026-11）為 `CURRENTLY_INSTALLED`，`side = "both"`。Project Maintainer 2026-12-08 要求加入。Create 的生活品質方塊：六向與平行齒輪箱、各種離合器（超載、單向、離心）、剪切銷、曲柄輪、儲能電池、物品倉、連動發信器、流體容器、仿製方塊等，讓 Ch1 總部到 Ch4 後勤的 Create 機構更好蓋。必要前置只有 Create `[6.0.8,)`（pack 內剛好是 6.0.8，**升級 Create 前不用動它，但降級會壞**）；JEI 是選用相依。jar 內嵌 mixinextras 0.4.1（jarjar，Forge 會選 pack 內較新的版本），有 1 個 mixin 設定檔（`create_connected.mixins.json`）。沒有世界生成、寶箱注入或戰利品修改；配方都是 Create 的合成、填充、裝配類型，材料來自原版與 Create，不會讓玩家跳過章節。功能開關在 `CFeatures`（每個方塊都能個別關掉），沒有覆寫，全部維持預設。本機 dedicated server 載入無錯誤，log 會留兩條無害的警告 `@Mixin target com.copycatsplus.copycats...CopycatSlabBlock/CopycatBoardBlock was not found`，是給 Copycats+ 的相容 mixin，那個 mod 沒裝。改動 Create 的渲染，屬於 client 端風險。

### 太空探索

- 狀態：`CURRENTLY_INSTALLED`
- Ad Astra
- Botarium
- Resourceful Lib
- Resourceful Config
- Cloth Config API

- Metadata：`ad_astra-forge-1.20.1-1.15.20.jar`
- Modrinth project／version：`3ufwT9JF`／`Qf7QFXk2`
- 目前 metadata 中沒有明示的 `pin` 欄位。
- 測試狀態：v0.8.1 RC smoke-test 紀錄中為 `TESTED`。

### 建築／家具

- 狀態：`CURRENTLY_INSTALLED`
- Macaw's Furniture、Bridges、Doors、Fences and Walls、Lights and Lamps、Paths and Pavings、Roofs、Trapdoors 與 Windows 均存在於目前 metadata。
- `metadata` 的存在不代表已完成最終建築平衡或完整的面向玩家整合。

### 儲存

- 狀態：`CURRENTLY_INSTALLED`
- Sophisticated Backpacks、Sophisticated Core 與 Sophisticated Storage 均存在於目前 metadata。
- 測試狀態：v0.8.1 RC smoke-test 紀錄將 Sophisticated Storage／Backpacks 標記為 `TESTED`。
- Refined Storage、Applied Energistics 2 與 Storage Drawers 不存在於目前 metadata。

### 食物／農業

- 狀態：`CURRENTLY_INSTALLED`
- AppleSkin 與 Farmer's Delight 均存在於目前 metadata。
- 這項 `metadata` 證據不代表 Farmer's Delight 已通過目前 Release 的 runtime validation 或完成最終食物進度平衡。
- Touhou Little Maid（`touhoulittlemaid-1.5.3-forge+mc1.20.1.jar`，mod ID `touhou_little_maid`，MIT／CC BY-NC-SA 4.0，Modrinth `R0bDWFAW`／`g1SKoGQJ`，2026-05）為 `CURRENTLY_INSTALLED`（2026-12-12）。只需要 Forge `[46,)` 與 Minecraft `[1.20,1.20.2)`，沒有其他前置，`side = "both"`。生活與後勤支線（`05` §6）：女僕用祭壇和 P 點召喚，種田、餵動物、釣魚、插火把這些生活模式不擋。戰鬥模式（近戰、弓、弩、三叉戟、彈幕、TaCZ 槍）由 `kubejs/server_scripts/eg_maid_combat.js` 跟著主人的章節 stage 開放：近戰 Ch1、弓弩 Ch2、三叉戟 Ch3、彈幕 Ch4、槍 Ch5（屠龍後，跟槍的階梯一致）。做法是取消 server 端的 `MaidEvents.maidTaskEnable`（`MaidTaskMessage` 在切換前發這個事件，被取消就不切換）。覆寫 `config/touhou_little_maid-common.toml` 的 `[ai]`：`LLMEnabled`、`AutoGenSettingEnabled`、`TTSEnabled`、`STTEnabled` 預設都是 `true`，改成 `false`，女僕不會把對話送到外部的 AI、語音服務；其他設定維持預設。它的 20 個 global loot modifier 往原版箱子（含獎勵箱）塞女僕背包、女僕飾品、P 點、神龕和棋盤，全是女僕專用的東西，不會讓玩家跳章，沒有擋。jar 自帶繁中。有 mixin 並改動實體渲染，屬於 client 端中風險。
- RightClickHarvest（`rightclickharvest-forge-4.7.2-1.20.1.jar`，MIT，Modrinth `Cnejf5xM`／`TEHCKvbp`）與新前置 JamLib（`jamlib-forge-1.3.6+1.20.1-patch.1.jar`，MIT，`IYY9Siz8`／`PDIowNff`）為 `CURRENTLY_INSTALLED`。右鍵成熟作物直接收成並自動補種。兩者都需要 Forge `[47.4.0,)`、Architectury `[9.2.14,)`，RightClickHarvest 另需 JamLib `[1.3.2+1.20.1,)`，pack 內都符合。Modrinth 把 RightClickHarvest 標成 client unsupported，但單人與區網遊戲的 server 跑在 client 裡，所以設 `side = "both"`；JamLib 本來就是 `both`。packwiz 加前置時會把 Architectury 從 CurseForge 來源改成 Modrinth（同一個 jar），這次沒有採用。沒有覆寫設定，維持 4.7.2 預設：`requireHoe = false`、`harvestInRadius = true`（拿鋤頭會一起收周圍一圈）、`hungerLevel = NONE`、`experienceType = NONE`。FTB Ultimine 也能連鎖收成，兩者不衝突。

### 戰鬥／RPG

目前 metadata 包含一層小型 RPG 與探索內容：

- Lootr、Simply Swords、Artifacts 與 Curios API 為 `CURRENTLY_INSTALLED`。
- Artifacts（`artifacts-forge-9.5.19.jar`）只從遺物鑑定所拿（2026-12-09，Project Maintainer 決定）：`config/artifacts/common.json5` 覆寫 `artifactRarity` `1.0` → `10000.0`（官方註解：設成 10000 就不出現在箱子；涵蓋 29 個原版箱子注入與地底營地的箱子）、`archaeologyChance` `0.0625` → `0.0`（可疑的沙子、礫石）、`campsite.mimicChance` `0.3` → `0.0`（寶箱怪的掉落表 `artifacts:artifact` 保證掉一個飾品，不受 rarity 影響）、`entityEquipmentChance` `0.001` → `0.0`（殭屍、骷髏、豬布林戴飾品生成）、`everlastingBeefChance` `0.002` → `0.0`（鑑定所刻意不放永恆牛排，理由見 `PROGRESSION_OVERVIEW.md`）。地底營地本身照常生成（`campsite.count` 4），箱子只剩原版等級的工具、鐵裝、礦石。同日另外覆寫 `kubejs/data/artifacts/loot_tables/chests/campsite_chest.json`：拿掉附魔金蘋果（原本約 2.3%／箱，但營地數量很多，Ch0 最容易拿到的來源），權重併給普通金蘋果，細節見 `kubejs/data/artifacts/README.md`。
- Creeper Artillery（`creeper_artillery-0.3.4.jar`，MIT，Project Maintainer 自製，`packwiz url add` 加入，來源 GitHub Release `gastercat/creeperartillery` `v0.3.4-alpha`）為 `CURRENTLY_INSTALLED`。只需要 Forge `[47,)`、Minecraft `[1.20.1,1.21)`；renderer 都在 `Dist.CLIENT` 的 `CAClient`，2026-12-04 在本機 dedicated server 載入並召喚 Creeper Gunner、Payload Creeper、Lightning Rod Creeper，沒有錯誤或 crash。不會自然生成，只在 Ch4 討伐令（`egsf:ch4_dead_king`）的第五波出現 3 隻 Creeper Gunner 陪死者之王（2026-12-07 前由已刪除的 `eg_ch4_dead_king.js` 在入侵第五波召喚）。沒有覆寫設定，維持預設：`break_blocks`、`set_fire` 及各種 payload 的同名設定都是 `false`（不破壞方塊、不起火），彈藥系統、煙火鞘翅 payload、迫擊砲彈道、Lightning Rod Creeper 都關閉。
- Simply Swords 覆寫 `config/simplyswords_main/loot.json5`：所有獨特武器的 `enableXxx` 掉落開關設為 `false`、`uniqueLootTableWeight` 設為 `0.0`（預設 `0.001`，另外預設會從凋零 5%、終界龍 50% 掉落）。獨特武器只從 Ch3、Ch4 的進化任務取得，避免玩家撿到後面章節的武器。一般的鐵到獄髓武器與符文石板照常掉落。這些開關只在掉落注入（`util/ModLootTableModifiers`）讀取，不影響物品註冊。`kubejs/server_scripts/eg_simplyswords_gates.js` 另外移除正義遺劍、魔化遺劍、日炎、噩兆的升級配方，避免用 Ch3 的武器直接合成 Ch4 的武器。進化任務發的武器在 NBT 裡帶自己的 `AttributeModifiers`，面板 DPS 對到 Ch3 階 15、Ch4 階 22、Ch5 階 30（巨錘線攻速慢，DPS 多 15%，2026-12-08），所以不改 `weapon_attributes.json5`。
- 既有專案紀錄描述了較早的 Lootr、Simply Swords 與 Artifacts 測試，但安裝狀態本身不會把那些結果延伸到所有目前組態。
- Better Combat（`bettercombat-forge-1.9.0+1.20.1.jar`，All Rights Reserved，經 Modrinth 下載；需求 playerAnimator `>=1`、Cloth Config `>=11.0.0`，pack 內為 `1.0.2-rc1+1.20` 與 `11.1.136`）為 `CURRENTLY_INSTALLED`。Vanguard 前期成長路線的一部分：近戰武器改成有動作的連擊，揮砍可以同時打中多個目標。Simply Swords（443 個）、Iron's Spells（20 個）、Terramity（25 個）與 Farmer's Delight（2 個）的 jar 內附 `weapon_attributes`；其他近戰武器由 Better Combat 依物品 ID 的關鍵字（`sword`、`halberd`、`staff` 等）套用預設動作。TaCZ 的槍不會被套用。server 與 client 都要裝。改動玩家動畫與攻擊輸入，屬於 client 端高風險。沒有覆寫設定。
- Dungeon Crawl、Twilight Forest 與 Terramity 為 `CURRENTLY_INSTALLED`，並在 v0.8.1 RC smoke-test 紀錄中另行標記為 `TESTED`。2026-12-09 Project Maintainer 決定：Terramity 的試煉尖塔不生成（清空 `kubejs/data/terramity/tags/worldgen/biome/has_structure/trial_spire_biomes.json`；尖塔的怪掉鑰匙，Ch0 就能召喚試煉守護者），主世界的箱子由 `scripts/build_terramity_chest_loot.py` 產生，拿掉「+」系列飾品、淚石戒指、獵頭護符、抗投射物護符、焦慮護符、遠古殘骸與獄髓碎片。下界結構與樂譜注入不動。同日另外用 `kubejs/startup_scripts/eg_sniffer_lightning.js` 取消 `minecraft:sniffer`、`terramity:super_sniffer` 的 `EntityStruckByLightningEvent`，嗅探獸被雷打到不會變成超級／究極嗅探獸（Boss）。細節見 `kubejs/data/terramity/README.md`。
- Twilight Forest `4.3.2508` 在 Intel 內顯（Iris Xe、UHD，驅動 `32.0.101.708x`）上會在啟動時閃退：極光 shader `aurora.fsh` 用陣列索引改寫向量分量（`cuboct[int(hash / 16.0)] = 0.0`），Intel 的 GLSL 編譯器在 `glLinkProgram` 崩潰（`igxelpicd64.dll`，見 TeamTwilight/twilightforest#2516、#2559、#2666、#2700）。上游只在 1.21.1 修正，1.20.1 不會再更新。`kubejs/assets/twilightforest/shaders/core/aurora/aurora.fsh` 是改過的副本（LGPL-2.1，檔頭註明來源），只把那一行改成 `if/else` 分別設定 `.x`／`.y`／`.z`，結果相同。升級 Twilight Forest 時要重新比對原檔，上游改了 shader 就要重做或移除這份覆蓋。
- Twilight Forest 的拆解台關閉（2026-12-05，Project Maintainer 決定）：`config/twilightforest-common.toml` 的 `["Uncrafting Table"]` `disableUncraftingTable = true`（預設 `false`）。拆解台不能合成（配方 `twilightforest:uncrafting_table` 帶 `twilightforest:uncrafting_table_enabled` 條件），也不會出現在戰利品裡，已放下的也不能用。拆解台會把合成品拆回材料，還能修理、重新附魔，容易繞過任務限定裝備與配方平衡。關掉後少掉的拆解限定配方只有 `uncrafting/tipped_arrow` 和 `uncrafting/written_book` 兩個，不影響主線。另一個選項 `disableUncrafting` 只關「拆回材料」、保留修理與重新附魔，沒有採用。設定檔是 server 第一次啟動產生的完整檔案，只改這一個值；鍵名與預設值來自 `TFConfig$Common$UncraftingStuff`（javap）。

- Invasion-Mod (Fork)（`invasion-4.6.0-1.20.1forge-neoforge.jar`，mod ID `invmod`，GPL-3.0）為 `CURRENTLY_INSTALLED`，沒有必要相依；選用相依（Tiny Skeletons、Mutant Monsters、Variants & Ventures、AttributeFix、Friends & Foes）都沒有安裝。用 Nexus 核心（`invmod:nexus_core`）與催化劑啟動一波波入侵。2026-12-07 起主線守城改用 Gateways to Eternity，Invasion 只剩 Ch4 之後的支線「支線：裂隙防衛戰」：Nexus 核心與所有催化劑的配方都被 `eg_siege_control.js` 移除，只由任務發放一般催化劑（可重複任務交 5 枚星輝幣換 1 份）。其他催化劑不適合「撐完第 8 波就結束」的支線（`Nexus#tickInventory`，javap）：強效催化劑從第 10 波開始、穩定催化劑是每晚一波的持續模式且會禁止睡覺、玩家催化劑與跳波有關、對戰催化劑是 PvP。一般／穩定／強效催化劑在入侵中投入分別跳 1／5／10 波。另外，裂隙通量本身的 tooltip 是「讓所有已載入的入侵怪發光 10 分鐘」，Nexus 介面也能花通量賭博和買怪。風險：Modrinth 下載量約 2,100，作者說明移植時使用 AI 工具，版本更新頻繁，多人與 dedicated server 穩定性要另外測。入侵怪物會破壞方塊。`invmod:rift_flux` 可以合成鑽石等資源，Ch4 設計時要注意經濟影響。 這個 fork 有幾份 1.21 格式的資料，在 1.20.1 讀不到：`kubejs/server_scripts/eg_invasion_compat.js` 補上 `c:stones`／`c:cobblestones` 方塊標籤，讓 `invmod:solid_construction_materials` 等標籤能載入；`kubejs/data/invmod/loot_tables/entities/` 覆寫 5 個掉落表（`value` 改為 `name`）。PvP 用的 `invmod:versus_catalyst` 配方同樣讀不到，沒有修，戰役用不到。
- Invasion 守城控制（2026-12-06，Project Maintainer 決定，設計筆記在已關閉的 draft PR #116 §5）：`kubejs/server_scripts/eg_siege_control.js` 每秒透過 mod 的 Java API（`WorldNexusStorage.of(level).getNexus()`）讀進行中的 Nexus。清完第 8 波就 `stop(true)`（2026-12-07 起支線不召喚 Boss，原本的 Boss 結束條件與 Ch4 第 6 波、Ch5 第 9 波的分章上限一起拿掉）；Nexus 生成半徑外加 16 格內 30 秒沒有玩家就暫停，有人回來就繼續，自動暫停 10 分鐘視為撤退並停止。新一波與 Nexus 血量 50%／25% 會通知所有線上玩家。只處理自己發起的暫停，OP 手動的 `/invasion pause` 不動。入侵怪生成後 1 tick 用 `effect give <uuid> minecraft:glowing infinite 0 true` 永久發光。入侵怪包含兩種（2026-12-07，PR #150 的 /smoke）：波次怪（ForgeData 有 `invmodWaveNumber`，任何 entity type，例如殭屍馬），以及所有 `invmod:` 的怪。Nexus 運作時，`VanillaMobSpawnReplacement` 會把附近自然生成的殭屍、骷髏換成 IM 怪，這些怪不算在波次裡，但一樣會挖地道；沒有 Nexus 時這個替換不會發生（`hasActiveNexus`，javap）。Boss（`activeBossTypes`，例如 `invmod:wither`）要第 15 波以後才會加入（`BudgetWavePlan`），支線在第 8 波就結束，跳波超過第 8 波也會結束，所以自動產生的 `config/invasion_mod_mobs.json` 維持 mod 預設，不放進 repo。
- AttributeFix（`AttributeFix-Forge-1.20.1-21.0.5.jar`，LGPL-2.1，沒有必要相依）為 `CURRENTLY_INSTALLED`：解除原版屬性上限（預設把 `generic.max_health` 等上限提高到 1,000,000），讓 Ch5 的火龍可以有 10000 生命值。
- Gateways to Eternity（`GatewaysToEternity-1.20.1-4.2.6.jar`，mod ID `gateways`，jar 內標示 MIT，Modrinth 頁面標示 All Rights Reserved）為 `CURRENTLY_INSTALLED`，試用中（2026-12-07，Project Maintainer 決定試用，branch `claude/gateways-trial`）。必要相依：Placebo `[8.5.8,)`、Apothic Attributes `[1.1.4,)`。用途：主線守城改用它，Invasion-Mod 降為可選支線、保留安裝（見 `05` §7.1）。RC 三人守城時，入侵怪從 Nexus 外 80～90 格的地底挖上來，前鋒無法預判方向，最後三個人各自混戰。Gateways 的怪只從門的周圍生成，跑出 `leash_range` 會被放回生成點，戰場位置可以控制。公會的門放在 `kubejs/data/egsf/gateways/`：Ch4 的 `ch4_dead_king`（死者之王討伐令）。`kubejs/server_scripts/eg_gateways.js` 移除 mod 附帶的 7 個門配方，門只由任務發放，每張討伐令分成單人、小隊（2–3 人）、滿隊（4 人以上）三道門（2026-12-08，Project Maintainer 決定）：任務執行 `egsf_warrant <id>`，依領取當下 FTB 隊伍在線的人數發對應的珍珠；小隊、滿隊的門由 `scripts/build_gateway_variants.py` 從單人版產生，怪與獎勵 ×1.5／×2、有加量的波次時限 ×1.25／×1.5。小怪的血量不再依人數乘上 1.4／1.7／2.0。Iron's Spells 的死者之王在 `finalizeSpawn` 會自己依 60 格內的玩家加血（`1 + 0.4n + 0.1n²`，n 為人數減 1），三道門都只有 1 隻，只限制最多 10000 血；`eg_difficulty_tiers.js` 跳過門的波次怪（Forge 持久資料有 `gateways.owner`），難度由門的 JSON 決定。Invasion-Mod 仍保留。
- Placebo（`Placebo-1.20.1-8.6.3.jar`，mod ID `placebo`，MIT）為 `CURRENTLY_INSTALLED`：Gateways to Eternity 與 Apothic Attributes 的前置函式庫。
- Apothic Attributes（`ApothicAttributes-1.20.1-1.3.7.jar`，mod ID `attributeslib`，jar 內標示 MIT，必要相依 Placebo `[8.6.0,)`）為 `CURRENTLY_INSTALLED`：Gateways to Eternity 的前置。它會新增屬性並改動屬性的計算與顯示，和 AttributeFix、Iron's Spells 的屬性、公會的職業屬性加成可能互相影響，要在 client 確認數值與 tooltip。
- Apotheosis（`Apotheosis-1.20.1-7.4.8.jar`，mod ID `apotheosis`，jar 內 `mods.toml` 標示 MIT，Modrinth 頁面標示 All Rights Reserved，經 Modrinth 下載，project／version `rqFWfVlz`／`tT3CLYvK`；必要相依 Placebo `[8.6.2,)`、Apothic Attributes `[1.3.5,)`，都已安裝）為 `CURRENTLY_INSTALLED`（2026-12-11）。Project Maintainer 決定開附魔與 Adventure 兩個模組：`config/apotheosis/apotheosis.cfg` 把 Spawner（絲綢之觸生怪籠、生怪籠改造，會變成刷怪場）、Potion、Village、Garden 設為 `false`（預設全部 `true`）。這個檔案 client 和 server 必須一致。
  - 附魔台的等級上限由書架決定（每種書架的 `maxEterna`，見 jar 的 `data/apotheosis/enchanting_stats/`）：原版書架 15（30 級）、地獄／海洋書架 22.5（灌注後 27）、熾焰／輝光／水晶／海心 30、深淵／幽匿 35–40、終界 45–50（100 級）。書架材料從 Ch1 就拿得到，所以 `kubejs/server_scripts/eg_shelf_seal_recipes.js` 讓地獄書架以上的 14 個書架配方各吃一枚公會書架印記（`kubejs/startup_scripts/eg_shelf_seals.js`），印記在軍需處照章節賣：熔潮（Ch2 後）、熾晶（Ch3 後）、深淵（Ch4 後）、終界（Ch5 後）。其中 8 個書架配方是 Apotheosis 透過 Placebo `RecipeHelper` 在程式裡註冊的，KubeJS 的 `event.remove` 看不到；Placebo 遇到同 ID 的 JSON 配方會跳過自己的（`Skipping registration for code recipe … as a json recipe already exists`），所以用同一個 ID 加新配方就能取代。
  - `config/apotheosis/enchantments.cfg` 只寫要改的項目，其他附魔由 Placebo 補上預設值（預設會把大部分附魔的上限拉高，例如鋒利 5 → 9、保護 4 → 8）。改動：搶奪、幸運的上限維持 3（預設 8；會讓 Boss 任務材料和礦物翻倍）；拾荒者、古老知識（會讓 Boss 任務材料翻倍或消失）、捕捉（生怪蛋）、大地恩賜（挖石頭掉礦）的 `Discoverable`、`Lootable`、`Tradeable` 都設 `false`；Enchanted Arsenal 的 10 個槍械附魔維持原本的上限，三個來源也都關掉，從源頭擋住，`eg_gun_enchant_gates.js` 變成第二道防線。
  - Adventure 模組（2026-12-11 開啟，Project Maintainer 決定）：詞綴裝備和寶石只從公會管道拿（之後的討伐令獎勵、遺物鑑定），世界上的來源全部關掉。`config/apotheosis/adventure.cfg` 只寫要改的鍵：`Random Affix Chance`（預設 0.075）、`Gem Drop Chance`（0.045）、`Gem Boss Bonus`（0.33）歸零，`Affix Item Loot Rules`、`Affix Convert Loot Rules`、`Gem Loot Rules`、`Boss Spawn Dimensions`、`Generation Dimension Whitelist`（預設各有一串規則或維度）清空；最後一項同時關掉 Boss 地城和 rogue spawner。`kubejs/data/apotheosis/` 清空 4 個塔的 biome tag，並用 `forge:false` 條件停用 5 隻 miniboss 和 3 筆流浪商人的詞綴交易（流浪商人的交易表不受 village 模組開關影響，探針沒關之前讀到 3 筆），細節見該資料夾的 `README.md`。只對新區塊有效。
    - 探針（本機 dedicated server，每張表抽 300 次，用 `FakePlayerFactory` 塞進 `THIS_ENTITY`）：simple_dungeon、village_weaponsmith、ancient_city、bastion_treasure、end_city_treasure、Twilight Forest darktower_cache 的詞綴裝備與寶石都是 0；對照組 `apotheosis:chests/chest_valuable` 出 118 件詞綴裝備、61 顆寶石；換回預設 config，同幾張表各出 187–399 件詞綴、51–77 顆寶石。4 種塔 `biomes=0`、miniboss 0、流浪商人詞綴交易 0。怪物生成時的詞綴裝備與寶石掉落探針測不到，留給遊戲內測試。
    - 公會裝備的寶石孔數依裝備章節給（`kubejs/startup_scripts/eg_guild_gear_sockets.js` 接 `GetItemSocketsEvent`）：Ch1–4 0 孔、Ch5–8 1 孔、Ch9–10 2 孔、Ch11 3 孔。神裝可以鑲寶石，但不能重鑄詞條、重鑄寶石孔或用 Sigil of Socketing 打孔：`kubejs/server_scripts/eg_guild_gear_affix_lock.js` 在重鑄台、強化台、鍛造台放進公會裝備時退回背包，進背包的公會裝備身上若有詞綴也會被拆掉（寶石保留）。介面攔截在 dedicated server 上測不到。
    - 鍛造部進化或換線（2026-12-11，Project Maintainer 決定退回背包）：7 個 `kubejs/data/egsf/functions/forge/*.mcfunction` 在每次 `clear` 舊裝備前，先用同一個物品條件呼叫 `egsf_refund_gems`（`kubejs/server_scripts/eg_guild_gear_gem_refund.js`），把舊裝備 `affix_data.gems` 的寶石放回背包（滿了掉在腳邊）。玩家再到鍛造台鑲進新裝備，不花錢。探針（FakePlayer 跑 function）：冰龍鋼法器、火龍鋼星鑄、SVD→天罰都退回 1 顆，材料不夠時什麼都不動、寶石留在舊裝備上。
    - 討伐令獎勵（2026-12-11，PR2）：主線討伐令打完時多抽一次 `kubejs/data/egsf/loot_tables/gateway_rewards/<章>.json`，Ch4 一件 uncommon 詞綴裝備；Ch5 一件 rare 詞綴裝備＋一顆 uncommon～rare 寶石；Ch6 詞綴裝備與寶石各一，rare 85%、epic 15%。小隊與滿隊抽 2 次。稀有度階梯（Project Maintainer 決定，表定到 Ch11）：Ch4 uncommon、Ch5 rare、Ch6–7 rare（小機率 epic）、Ch8–9 epic、Ch10–11 mythic。主線 Boss 不加詞綴：它們的難度是照章節與人數調過的，而且龍和 Cataclysm 的 Boss 沒有裝備欄。
    - 詞綴懸賞（討伐課）：`egsf:ch5_affix_bounty`（Ch5 終章後，8 枚星輝幣）、`egsf:ch6_affix_bounty`（Ch6 終章後，12 枚），可重複申請。三波各有 Apotheosis 的詞綴 Boss（Ch5 殭屍、骷髏、女巫；Ch6 屍殼、骷髏、衛道士＋女巫，血量與攻擊加成），Boss 身上的詞綴裝備掉落率 2.0，一定會掉；打完再給一顆寶石。主世界 Boss 的稀有度上限都是 rare，跟 Ch5–7 的階梯一致。流髑 Boss 會騎蜘蛛，所以沒有用。Ch4 沒有懸賞：Boss 有三成機率是 rare，會超過 Ch4 的 uncommon。
    - 探針（本機 dedicated server，各抽 300 次、FakePlayer）：ch4 表 300 件全是 uncommon；ch5 詞綴 300 件 rare、寶石 212 uncommon／88 rare；ch6 詞綴 263 rare／37 epic、寶石 267 rare／33 epic。每種 Boss 生成 40 次：殭屍、骷髏、屍殼 uncommon 約 3／4、rare 約 1／4，女巫、衛道士全是 rare，全部帶詞綴裝備與抗火；流髑 0（回傳的是蜘蛛）。34 道門全部讀到，`rolls` 小隊與滿隊是 2。
  - Apotheosis Modern Ragnarok: Zero（`apotheosis_modern_ragnarok-forge-1.20.1-tacz1.2.0-8.0.1.jar`，mod ID `apotheosis_modern_ragnarok`，GPL-3.0，**只在 CurseForge**，project／file `966582`／`10106373`，packwiz `metadata:curseforge`；必要相依 Apotheosis `[7.4,)`、TaCZ `[1.2.0,)`，都已安裝；jar 內嵌 `gunsmithlib-forge-1.20.1-tacz1.2.0-7.0.1` 與 `mixinextras-forge-0.4.1`，會 mixin TaCZ，屬 client 端高風險）為 `CURRENTLY_INSTALLED`（2026-12-11）。讓 TaCZ 的槍成為 Apotheosis 的 loot category（`semi_auto`、`full_auto` 等），寶石鑲在槍上有槍專用效果（`amr_gem_injections` 補 13 種寶石，另加 `magnum`、`verdant_ruin` 兩顆），暴擊等屬性對槍傷害生效。它沒有 `affix_loot_entries`，所以 `random_affix_item`（討伐令獎勵）不會抽出槍。
    - `config/apotheosis_modern_ragnarok-common.toml`：`inject_chest_loot_tables`、`inject_archeology_loot_tables` 設 `false`（預設 `true`，會把槍塞進 21 張原版與 Apotheosis 箱子、考古表，以及 Dungeons Arise 的表；槍只從公會任務拿）。`enable_instant_kill` 維持預設 `false`（完美招架打破架勢後不會一擊秒殺 Boss）。檔案和 Forge 寫出來的版本一字不差：加了註解，Forge 會判定不正確並整份改寫。
    - `config/gunsmithlib-common.toml`：`use_attack_damage` 設 `false`（預設 `true`，攻擊力屬性會加到每一發子彈上，例如力量 II 讓格洛克 6 → 12，打亂槍械階梯的傷害）。詞綴與寶石走 `gunsmithlib:bullet_damage`，不受影響。
    - `config/apotheosis/enchantments.cfg`：「投影魔術」（彈匣自動再生彈藥）、「求生本能」（擊殺掉彈藥）三個來源全關，上限維持原本的 3（Placebo 預設把求生本能拉到 8），理由是會取代 Ch4 子彈線。其他 5 個附魔（穩重、應急護具、激流勇進、臨死一搏、完美招架）照 Apotheosis 預設從附魔台取得。
    - 公會的槍：`eg_guild_gear_sockets.js` 用 `GunId` 查 `WP_GUN_CHAPTER`，孔數跟其他神裝同一張表（Ch5 SVD／SKS／SCAR／日冕軍令、Ch6 蒼雷天威 1 孔，Ch1–4 的槍與表外的槍 0 孔）；`eg_guild_gear_affix_lock.js` 把所有 TaCZ 槍當成公會裝備，重鑄、強化、打孔都退回。
    - Iron's Spells 的寶石不能鑲進槍（2026-12-11，smoke test 發現，Project Maintainer 決定擋掉）：Modern Ragnarok 的 `EnderSurgeGemCompatMixin` 會把四種槍類別加進所有鍵為 `anything` 的寶石類別；Iron's Spells 3.16.4 的 13 種寶石有 12 種用這個鍵（只有 `spell_resist` 是 `armor`），但只列了四種防具，所以法術強度、冷卻、施法時間、法力、召喚傷害的寶石都變成能鑲進槍，對銃士沒用、鑲了又拆不下來。`eg_guild_gear_sockets.js` 監聽 `ItemSocketingEvent.CanSocket`，槍＋`irons_spellbooks:` 的寶石回 `DENY`。探針（`SocketingRecipe#matches`）：SVD、日冕軍令擋掉鮮血與冷卻寶石，ballast、lunar 照常；鑽石頭盔照常能鑲 Iron's 寶石。
    - 已知上游問題：`clip_expansion`、`magnum` 兩個詞綴引用了 8.0.1 沒註冊的類型（`ammo_capacity`、`damage_bonus`），啟動時 Apotheosis 記一筆 ERROR 並略過，其他 116 個詞綴、36 顆寶石正常。
    - 探針（本機 dedicated server，各表 300 次）：simple_dungeon、abandoned_mineshaft、pillager_outpost、ruined_portal、ancient_city、`apotheosis:chests/chest_valuable`、兩張考古表都是 0 把槍；把注入打開的對照組是 32／31／32／300／69／77／0／75。孔數：格洛克、M16A4、AK47（表外）0，SVD、SCAR、日冕軍令、霆鳴 1。兩個彈藥附魔的三個來源都是 `false`。
    - TaCZ 預設槍包自己會在出生獎勵箱放一把 Taurus 943 與子彈（`tacz_loot_injectors/spawn_bonus_chest_taurus943.json`），跟 Modern Ragnarok 無關，單人建世界勾「獎勵箱」才會出現。2026-12-11 用 `kubejs/data/tacz/loot_modifiers/loot_table_injector.json` 關掉整個 `tacz:loot_table_injector`（條件 `random_chance` 0.0，原本 `conditions` 為空），探針 300 次從 300 把槍降到 0，細節見 `kubejs/data/tacz/README.md`。
  - 無盡箭袋 `apotheosis:endless_quiver` 維持預設（可取得），等 Project Maintainer 決定。Terramity 的槍械附魔（`sharper_rounds` 等）沒有被槍械附魔的沒收 script 擋住，這是原本就有的狀況，之後另外處理。
- IceAndFire Community Edition（`IceAndFireCE-1.2.7-1.20.1-forge.jar`，LGPL-3.0）與前置 Jupiter（`jupiter-2.3.7-1.20.1-forge.jar`）、Uranus（`uranus-2.2.6-bugfix.2-1.20.1-forge.jar`，需求 Architectury `>=9.2.14`，pack 內為 `9.2.14`）為 `CURRENTLY_INSTALLED`。設定檔 `config/iceandfire/iaf-common.json` 覆寫 `worldgen.dangerousDistanceLimit` 為 2000（預設 1000）：龍穴、龍巢與其他危險結構不會在出生點約 2000 格內生成。2026-11-29 遊戲內確認：設定 2000 時 `/locate` 找到 1945 格的冰龍巢，改成 5000 時最近的龍巢移到 5000 格外，表示限制有作用；`/locate` 量的是結構 chunk 與玩家位置，Ice and Fire 檢查的是偏移後的生成點與世界出生點，所以界線有幾十格誤差。依 `docs/design/04_EGSF_System_Integration.md` §5（龍不應隨機破壞玩家基地），2026-11-30 起另外覆寫 `dragon.griefing` 為 `false`（預設 `true`，同時影響終局召喚的龍），以及火、冰、雷三種龍穴與龍巢的 `generate*DragonCaveChance`／`generate*DragonRoostChance` 為 `0.0`（預設 `0.5`），世界不會自然出現龍，龍只在 Ch5 終局由 KubeJS 召喚。鍵名與預設值取自 1.2.7 jar 的 `IafCommonConfig$DragonConfig`／`$WorldGenConfig`，尚未遊戲內確認。其他危險結構生成率維持預設。2026-12-09 Project Maintainer 決定另外關掉蛇髮女妖神殿（蛇髮女妖之首一擊石化非 Boss 怪物）與九頭蛇洞穴（野外小 Boss、附魔金蘋果、九頭蛇之心持續回血）：改用 `kubejs/data/iceandfire/tags/worldgen/biome/structure_gen/` 清空 biome tag，不用 config 的生成機率，因為機率是在 `findGenerationPoint` 裡判斷，設 0 會讓 `/locate` 掃完整個範圍（本機實測機率 0 的火龍穴 `/locate` 讓 server 卡約 40 秒）。同一個 PR 也把 6 個龍穴、龍巢的結構檔覆寫成 `biomes: []`（config 的機率 0 保留），`/locate` 改成 0.1 秒內回「找不到」；這三個龍的 tag 不能清空，因為百合花與龍骸骨也用它們。陵墓保留，箱子覆寫拿掉冰龍之血、冰龍之心（Ch6 龍鋼要從討伐令拿）。細節見 `kubejs/data/iceandfire/README.md`。另外覆寫 `config/iceandfire/iaf-client.json` 的 `client.customMainMenu` 為 `false`（預設 `true`）：Ice and Fire 的書本主選單會蓋掉 FancyMenu 的背景，還會在左下重畫一次版本文字；鍵名取自 1.2.7 jar 的 `IafClientConfig`，2026-12-06 smoke test 確認關掉後主選單正常。
- Iron's Spells 'n Spellbooks（`irons_spellbooks-1.20.1-3.16.4.jar`，All Rights Reserved）與前置 Iron's Lib（`irons_lib-1.20.1-2.4.0.jar`）、playerAnimator（`player-animation-lib-forge-1.0.2-rc1+1.20.jar`）為 `CURRENTLY_INSTALLED`；Curios 與 GeckoLib 已在 pack 內且版本符合需求。煉藥釜的稀有、史詩、傳說墨水釀造配方由 `kubejs/server_scripts/eg_iss_gates.js` 移除。原版寶箱的法術捲軸掉落維持 mod 預設。 結構與箱子（2026-12-09，Project Maintainer 決定）：地下墓穴、破冰船殘骸、城塞、古戰場不生成（前兩個清空 biome tag，後兩個借用原版 `bastion_remnant` tag，所以覆寫結構 `biomes: []`）；其他 Iron's 結構的箱子與 Iron's 注入原版箱子的戰利品由 `scripts/build_iss_chest_loot.py` 從 jar 產生覆寫檔，高級墨水池換成只有普通、罕見墨水的 `egsf:iss/*`，捲軸 `randomize_spell` 品質上限 0.5；同一支 script 也覆寫法師類怪物（祭司、火焰法師、冰霜法師、喚魔大師、藥劑師、邪教徒）的掉落表，原檔沒有任何條件，每殺一隻就掉捲軸加高級墨水。墨水池本身沒改，死者之王的 `reward_ink` 掉落不受影響。升級 Iron's 後重跑那支 script，細節見 `kubejs/data/irons_spellbooks/README.md`。
- KubeJS Iron's Spells（`irons_spells_js-1.20.1-6.5-3.16-r3-release.jar`，MIT，Modrinth project／version `XLsvc8Ld`／`tW0HiAWr`；需求 Iron's Spells `>=1.20.1-3.16.3`、Curios `>=5.7.0`，pack 內為 `3.16.4` 與 `5.14.1+1.20.1`）為 `CURRENTLY_INSTALLED`。讓 KubeJS 註冊自訂的 Iron's 法術，目前只用來做奧術師的職業技能「元素湧現」（`egsf:elemental_surge`，`kubejs/startup_scripts/eg_elemental_surge.js` 註冊、`kubejs/server_scripts/eg_elemental_surge.js` 寫效果）。法術的圖示和名稱放在 `kubejs/assets/egsf/`，所以 server 與 client 都要裝。沒有覆寫設定。2026-12-08 起，元素湧現的火、冰、雷直接呼叫 Iron's 的熱浪、冰霜波、連鎖閃電（`AbstractSpell.onCast`，法術等級為元素湧現等級 + 1，跳過讀條與魔力），聖光由 script 打傷害、對不死族加倍，再加上烈陽射線的特效，隊友另外拿暮色森林的暫時性巫妖護盾（`twilightforest shield <uuid> add <n> true`）。所以 Iron's Spells 或暮色森林改了法術 ID、`onCast` 簽名或 `ShieldCommand`，元素湧現都要重新測。
- edsMCJE Gunpack（`edsmcje_gunpack_v1.zip`，namespace `edsmcje`，CC BY-NC 4.0，經 Modrinth 下載，project／version `tacz-edsmcje-gunpack`／`iSRHo2e5`，2026-09）為 `CURRENTLY_INSTALLED`，`side = "both"`。它不是 mod，是 TaCZ 的槍包 zip：TaCZ 會掃描 `<遊戲目錄>/tacz/` 底下有 `gunpack.meta.json` 的資料夾與 zip（`GunPackLoader#discoverExtensions`，bytecode 確認），所以 metadata 放在 `tacz/tacz-edsmcje-gunpack.pw.toml`（`packwiz modrinth add --meta-folder tacz`），packwiz-installer 與 `.mrpack` 都會把 zip 裝到 `tacz/edsmcje_gunpack_v1.zip`。10 把以 Call of Duty 為題材的槍（其中 OSA、Type 2 為全自動步槍，M60E4、OHM 為機槍），彈藥全部用 TaCZ 預設口徑；只有槍的配方，一樣走已移除的槍匠工作台，所以槍只能從任務取得。本機 dedicated server 與 Daffa's Arsenal 一起載入後共 137 把槍（`tacz` 70、`daffas_arsenal` 57、`edsmcje` 10），沒有錯誤或警告。給之後規劃槍械用。CC BY-NC 允許改作，材質放進 repo 時要附授權與出處。沒有覆寫設定。
- Daffa's Arsenal（`daffas_arsenal-3.8.0.2.jar`，mod ID `daffas_arsenal`，CC BY-NC 4.0，作者 DaffaTheOne，經 Modrinth 下載，project／version `daffasarsenal`／`4hBwXEsM`，2026-10）為 `CURRENTLY_INSTALLED`，`side = "both"`。TaCZ 槍包 mod：啟動時把 `addon/daffas` 槍包匯出到 `tacz/`，57 把槍（25 把全自動步槍與機槍）、6 種自訂彈藥與一批配件。`mods.toml` 需求 TaCZ `[1.1.5,)`。槍的配方都是 `tacz:gun_smith_table_crafting`，槍匠工作台已由 `eg_tacz_gates.js` 移除，所以槍一樣只能從任務取得；彈藥與配件的配方走彈藥組裝台與配件工作台，維持可以合成。本機 dedicated server 載入後共 127 把槍（TaCZ 預設 70、Daffa's 57），server log 會留一條無害的警告 `Failed to read script file: daffas_arsenal:bulb_logic`，是槍包本身少了那個 Lua 檔。放進 pack 是給之後規劃用的槍械素材庫：第一個用途是銃士屠龍後的公會神裝，以 `aksopmod` 的模型為底（Project Maintainer 2026-12-08）。CC BY-NC 允許改作：之後重新上色的材質放進 repo 時，要附上授權、註明原作者，並說明改了什麼。沒有覆寫設定。
- EGSF 自己的槍包 `tacz/egsf_armory/`（namespace `egsf`，不是 mod，是放在 repo 裡、經 overrides 安裝的 TaCZ 槍包資料夾）為 `CURRENTLY_INSTALLED`。目前有三把：銃士的 Ch5 公會神裝「日冕軍令 · 貫日」（`egsf:corona_decree`，另有 5% 彩蛋淬火版），以及 Ch6 的「蒼雷天威 · 霆鳴」（`egsf:thunder_assault`，以 Daffa's `scarhahaha` 為底）和「蒼雷天威 · 天罰」（`egsf:thunder_marksman`，以 `wawan2000` 為底）。兩把的模型與 state machine 跟日冕軍令一樣，由 `scripts/art/build_thunder_models.py` 從 jar 複製後修改（加擴容彈匣骨架、SCAR-H 槍托改名、移動 SCAR-H 握把與 WA2000 槍口的掛點），霆鳴開全部配件槽，天罰開瞄具、槍口、擴容彈匣；動畫仍引用 Daffa's。Ch6 兩把的材質由 `scripts/art/build_thunder_guns.py` 從 Daffa's 的 `gun/uv/scarhaha.png`、`gun/uv/wawan2000.png` 重新上色，數值以原槍的 data 為底改傷害、射速、彈匣。模型、動畫、HUD 圖、音效與槍口火光直接引用 Daffa's Arsenal（`daffas_arsenal:gun/aksopmod_geo` 等），沒有複製進 repo，所以**這個槍包需要 Daffa's Arsenal**，移除 Daffa's Arsenal 前要先處理它。材質與物品欄圖示是 Daffa's `gun/uv/ak47.png` 的重新上色，由 `scripts/art/build_corona_decree.py` 從 jar 產生；授權與出處寫在 `tacz/egsf_armory/credits.txt`（CC BY-NC 4.0，非商業）。槍的數值以 `daffas_arsenal:aksopmod_data` 為底，只改子彈。本機 dedicated server 確認槍包載入（`GunPackFinder` 列出 `egsf_armory`），`TimelessAPI.getCommonGunIndex` 讀得到這把槍。client 的模型與材質還沒在遊戲裡看過。
- TaCZ（Timeless and Classics Zero，`tacz-forge-1.20.1-1.2.0-hotfix.jar`，GPL-3.0）為 `CURRENTLY_INSTALLED`，沒有必要相依。槍匠工作台的合成配方由 `kubejs/server_scripts/eg_tacz_gates.js` 移除，槍只從任務取得；彈藥組裝台與配件工作台維持可合成。Gunner 的箭矢加成不會套用到子彈。
  - 槍包的戰利品注入（2026-12-11）：`kubejs/data/tacz/loot_modifiers/loot_table_injector.json` 用永遠不成立的條件關掉 `tacz:loot_table_injector`，預設槍包不會再往出生獎勵箱放 Taurus 943（探針 300 → 0）。之後加的槍包如果有 `tacz_loot_injectors`，也一樣被擋。
- Enigmatic Legacy（`EnigmaticLegacy-2.30.1.jar`，`LicenseRef-Custom`／Enigmatic Legacy License II Edition，經 Modrinth 下載，project／version `enigmatic-legacy`／`yUuDfmnk`）為 `CURRENTLY_INSTALLED`。前置 Curios `[1.19.2-5.1.1.0,)`、Patchouli `[1.19.2-77,)`、Caelus `[1.19.2-3.0.0.6,)` 已在 pack 內（`5.14.1+1.20.1`、`1.20.1-85`、`3.2.0+1.20.1`）。用途只有一個：遺物鑑定所的秘藏池（`reward_tables/6f000000000000a3.snbt`，Alpha Yeti、Snow Queen 的頭像）。`config/enigmaticlegacy-common.omniconf` 是 2.30.1 在 dedicated server 產生的完整預設檔，只把「Accessibility Options」區塊的 99 個 `<物品>Enabled` 全部改成 `false`（預設 `true`），包括 `CustomDungeonLootEnabled`（寶箱掉落）、`RingoftheSevenCursesEnabled` 與 `EnigmaticAmuletEnabled`（出生贈送）。設定檔說明這些開關只停用原本的取得方式，不刪除物品，任務發放仍然有效。2026-12-02 用臨時 KubeJS 在本機 server 確認：秘藏池物品（例如 `magnet_ring`、`super_magnet_ring`、`golem_heart`）的配方不在 `RecipeManager`；仍有 29 條 Enigmatic 配方載入，都是燈具、材料互拆（原料取得方式已關）、特殊配方與迷人徽章、末地錨等沒有戰鬥用途的物品。server 載入後沒有改寫設定檔。授權注意：`.mrpack` 只記錄 Modrinth 下載連結，不散布 jar；授權裡「依賴其作品的專案需開源」一條，本 repo 只有 config 與任務、沒有依賴它的程式碼，由 Project Maintainer 判斷。`09` 號設計文件「第一版不開放其他遺物」是七詛咒戒指提案的邊界，這次改為只開放 13 種非詛咒、非飛行的遺物給秘藏池（2026-12-02 Yoi 決定）。
- Enchanted Arsenal（`enchanted_arsenal-1.0.1-forge-1.20.1.jar`，All Rights Reserved，經 Modrinth 下載，project／version `enchanted-arsenal`／`Lob7MI5r`，2024-09）為 `CURRENTLY_INSTALLED`。10 種槍用附魔（8 正 2 詛咒），MCreator 製，沒有 mixin。`mods.toml` 只宣告 `minecraft`；程式沒有引用任何 TaCZ class，靠物品 tag `enchantedarsenal:guns`（`tacz:modern_kinetic_gun`）與實體 ID `tacz:bullet` 判斷，兩者在 TaCZ 1.2.0 仍存在（`com/tacz/guns/init/ModEntities`），本機 dedicated server 載入無錯誤。空尖彈、穿甲是寶藏型附魔（最高 5 級，稀有度 COMMON），其他可以出現在附魔台的書上。TaCZ 的槍沒有覆寫附魔相關方法（附魔值 0、沒有耐久），附魔台不能直接附魔槍，只能用鐵砧合附魔書。mod 沒有設定檔，1.20.1 也沒有附魔 tag 能過濾隨機附魔，所以 `kubejs/server_scripts/eg_gun_enchant_gates.js` 在附魔書進入玩家背包時檢查：沒有 `egsf_guild_issued: 1b` 標記的書，移除 `enchanted_arsenal:` 附魔、保留其他附魔，沒附魔了就換成普通的書，並提示玩家。任務發的書都帶這個標記（Ch3、Ch4「軍械改裝」）。沒有覆寫設定。
- MmmMmmMmmMmm（Target Dummy，`dummmmmmy-1.20-2.0.12-forge.jar`）與前置 Moonlight Lib（`moonlight-1.20-2.16.39-forge.jar`，需求 `>=1.20-2.16.19`）為 `CURRENTLY_INSTALLED`。試驗假人是 Ch1 職業登記獎勵，用來確認職業加成與武器傷害；本身不產生 loot，也不影響進度。
- LesRaisins Armor（`lrarmor-1.20.1-0.1.4.4.jar`，mod ID `lrarmor`，All Rights Reserved，經 Modrinth 下載，project／version `iSupMfXz`／`ATTGMqiB`，2025-12）為 `CURRENTLY_INSTALLED`，給 Gunner 的戰術風格防具線。必要前置 GeckoLib `>=4.4.4`（pack 內為 4.8.4）；Epic Fight 是選用相依，沒裝。防具數值由 datapack 載入（`data/lrarmor/armor_data/<套裝>.json`），`kubejs/data/lrarmor/armor_data/` 覆寫偵察、突擊、醫護 3 套（2026-12-05）：jar 內有 9 件的修理材料寫成不存在的 `minecraft:iron`，鐵砧不能用材料修理，改成 `minecraft:iron_ingot`（皮革的照舊）；耐久度原本只有 42–312（醫護服靴子 42、偵察服頭盔 56），對齊同章前鋒防具（Immersive Armors 的耐久倍率 × 原版基礎 13／15／16／11）：偵察 = 戰士甲 ×15（165／240／225／195），突擊 = 重甲 ×20（220／320／300／260），醫護 = 海晶甲 ×18（198／288／270／234）。其他數值照抄原檔。耐久度與修理判定由 `LrArmorItem#getMaxDamage`、`isValidRepairItem` 讀 `ArmorDataManager`（`SimplePreparableReloadListener`，資料夾 `armor_data`），所以 datapack 覆寫有效。防禦服原本就是 295–496、用鑽石修，沒有改。4 件套效果寫在程式裡（javap `init/ModEffects`、`handler/SuitHandler`）：突擊 盔甲韌性 +15、擊退抗性 +0.25；偵察 移動速度 +0.025；防禦 移動速度 −0.02、受到傷害 ×0.85；醫護 血量低於 30% 時觸發 5 秒回復 IV，冷卻 30 秒；其他套裝沒有效果。依 Project Maintainer 的規則（便宜的能合成，強的只從任務拿），`kubejs/server_scripts/eg_armor_gates.js` 移除突擊、防禦、偵察、醫護 4 套共 16 條配方；狙擊、兩套化學防護服保留合成。FBI／ATF／IRS／DEA／Joker 造型服（含 `_vest`、`_armed` 變體，總護甲 7–13、沒有套裝效果）用了真實機構名稱和有商標的角色，2026-12-09 Project Maintainer 決定在正式發佈前移除全部 34 條配方；jar 裡沒有任務、戰利品表或其他配方會做出它們，物品本身還在。jar 有 1 個 mixin（`EffectInstanceMixin`，不是渲染相關），防具模型用 GeckoLib 渲染，屬於 client 端風險。設定檔 `lrarmor-common.toml` 只有 `enableArmorSetEffect`、`enableArmorAttribute` 兩個開關（預設都是 `true`），沒有覆寫。
- Immersive Armors（`immersive_armors-1.7.3+1.20.1-forge.jar`，GPL-3.0，經 Modrinth 下載，project／version `eE2Db4YU`／`dTMWVRD0`，2026-11）為 `CURRENTLY_INSTALLED`，沒有必要相依。給前鋒的特色防具（重甲、戰士甲、神聖甲），也有便宜的木甲、骨甲、法袍、史萊姆甲。依 Project Maintainer 的規則（便宜的能合成，強的只從任務拿），`kubejs/server_scripts/eg_armor_gates.js` 移除戰士、重甲、神聖、海晶、蒸汽龐克 5 套共 20 條配方；蒸汽龐克甲總護甲只有 14，但二段跳加上免摔落傷害太適合前期探索，所以也鎖起來。覆寫 `config/immersive_armors.json` 的 `lootChance`（預設 `0.025`，會把防具注入所有寶箱）與 `mobEntityUseImmersiveArmorChance`（預設 `0.5`，怪物生成時有一半機率改穿這個 mod 的防具），都設為 `0.0`，讓鎖起來的套裝不會從寶箱或怪物身上拿到；其他設定照預設寫出完整檔案。Forge 版的寶箱注入其實沒有作用：server log 會留一條無害的警告 `Could not decode GlobalLootModifier ... immersive_armors:armor_modifier_serializer`（mod 本身的 loot modifier serializer 沒有註冊），`lootChance` 設 0 是保險。`overwriteValues` 可以逐套調整護甲數值，會從 server 同步。jar 有 14 個 mixin，其中 6 個是 client 渲染（盔甲、披風、物品渲染、HUD），屬於 client 端高風險。
- Aggro Indicator（`aggroindicator-1.1.5+forge1.20.1.jar`，MIT，經 Modrinth 下載，project／version `aggroindicator`／`wBZ89Dkf`，2026-02，沒有必要相依）為 `CURRENTLY_INSTALLED`，`side = "both"`：server 端接 Forge 的 `LivingChangeTargetEvent`（原版 `Mob.setTarget` 會發）與 Brain 記憶的 mixin，偵測到怪物鎖定玩家後用封包通知那位玩家，玩家端在怪物頭上畫警示圖示。只有被鎖定的人看得到。前鋒戰吼（`eg_vanguard_war_cry.js`）用 `setTarget` 拉怪，所以吹完戰號角就看得出拉到幾隻。有 `LevelRendererMixin`，屬於 client 端高風險，需要在 Windows 內顯確認。沒有覆寫設定；`05` §7 原本記成 client-only，2026-12-06 讀 `mods.toml` 與 jar 後改正。
- 前鋒的法術抗性（2026-12-08，Project Maintainer 決定）：`kubejs/server_scripts/eg_classes.js` 的前鋒職業加成給 `irons_spellbooks:spell_resist` `multiply_base` 0.05，每升一段公會階級再 +0.05（第 3 段 20%、第 4 段 25%）。2026-12-05 到 12-08 原本綁在前鋒四套 Immersive Armors 防具上（`eg_vanguard_spell_resist.js`，已移除），但 RC 時前鋒穿 LesRaisins Defender，完全沒有法術抗性，所以改綁職業。
- Cosmetic Armor Reworked（`cosmeticarmorreworked-1.20.1-v1a.jar`，mod ID `cosmeticarmorreworked`，Minecraft Mod Public License 1.0.1，經 CurseForge 下載，project／file `237307`／`4600191`，2023-07，CurseForge 上唯一的 1.20.1 版）為 `CURRENTLY_INSTALLED`，只需要 Forge `[47,)`，`side = "both"`（mods.toml 為 BOTH，裝飾欄要在 server 存檔）。用途：RC 時 Project Maintainer 要求的職業外觀，背包多一組裝飾盔甲欄，放進去的盔甲只顯示外觀、不給護甲或屬性，實際防禦仍看一般盔甲欄，所以不影響 `eg_armor_gates.js` 的防具階梯。覆寫 `config/cosmeticarmorreworked-common.toml` 的 `CosArmorKeepThroughDeath`：預設 `false`（死亡時裝飾欄的東西掉在地上，GraveStone 不會收），改成 `true`，死掉時裝飾欄留在身上，不用跑屍撿外觀。其他設定維持預設（`/coshat` 指令開啟、背包按鈕顯示）。2026-12-06 `/smoke`（main `24509d0`，單人本機）標記為 `TESTED`：裝飾欄只換外觀、護甲值與法術抗性不變，死亡後留在身上。
- Celestial Artifacts（`celestial_artifacts-1.6.5.jar`，LGPL-2.1，CurseForge `celestial-artifacts`）與前置 Celestial Core（`celestial_core-1.6.1.jar`，LGPL-2.1，CurseForge `celestial-core`）、L2 Library（`l2library-2.5.7.jar`，Modrinth `l2library`／`sQK4WsgJ`）為 `CURRENTLY_INSTALLED`（2026-12-12，Ch6 之後的飾品層）。CurseForge 的依賴資料沒寫 L2 Library，要讀 Celestial Core 的 `mods.toml` 才看得到；`packwiz mr export` 會把兩個 CurseForge jar 放進 `overrides/mods/`（LGPL 允許原樣再散布）。只能從遺物鑑定所的星界池拿：`kubejs/server_scripts/eg_celestial_artifacts_gates.js` 移除兩個 mod 全部 119 條配方；`kubejs/data/celestial_artifacts/loot_modifiers/**` 與 `kubejs/data/celestial_core/loot_modifiers/**` 把 47 個 global loot modifier（箱子、釣魚、怪物掉落）的條件改成永遠不成立；`config/celestial_configs/celestial_artifacts-common.toml` 的 `giveItemsOnStart` 改成 `false`（預設 `true`，新玩家會拿到家傳項鍊和災厄之冊）。星界池刻意排除：緋紅寶石手環（火焰減傷 90%）、深淵之核（單次傷害上限 12）、詛咒系統、多一條命類、飛行類。翻譯只有 zh_cn，由 ChineseBridge 接到繁中。
- Celestisynth（`celestisynth-1.20.1-1.3.4-all.jar`，mod ID `celestisynth`，經 Modrinth 下載，project／version `celestisynth`／`33ckEfkl`，2026-02）為 `CURRENTLY_INSTALLED`，`side = "both"`。授權：jar 的 `mods.toml` 與 Modrinth 寫 MIT，但原始碼 repo 2026 年的 LICENSE 改成 All Rights Reserved（素材不得修改或擷取），所以**不改材質、不把素材放進 repo**，只用 packwiz 的下載連結。上游已標為停止開發（等待重寫），1.20.1 不會再更新。必要前置 GeckoLib `[4.4.2,)`、playerAnimator `[1,)`（pack 內為 4.8.4 與 1.0.2-rc1+1.20）；jar 內嵌 capabilitysyncer 4.0.1 與 mixinextras 0.5.0（jarjar）。跟 Epic Fight 衝突（Keres 會閃退），Epic Fight 已拒絕；jar 內附 Better Combat 的 `weapon_attributes`。用途只有 Solaris（`celestisynth:solaris`）一把：前鋒的 Ch5 公會神裝「日冕誓約 · 燎原」（`function egsf:forge/ch5_solaris`），以及 Ch6 用火龍鋼重鑄的「餘燼終誓 · 星焰」（`function egsf:forge/ch6_fire_dragonsteel_starforged`，2026-12-09）。兩把都是 NBT 帶自己的 `AttributeModifiers`；Ch6 那把另外帶 `EgGear:"fire_dragonsteel_starforged"`，讓 `eg_weapon_penalty.js`、tooltip 與外框分得出章節，外觀差異只靠附魔光澤、名稱與外框，不改素材。Solaris 的技能傷害由 `CSWeaponUtil#calculateAttributeDependentDamage` 讀玩家的攻擊力屬性，所以 `eg_weapon_penalty.js` 的懲罰對技能一樣有效。其他 7 把武器、兩套盔甲與法術書留給之後的章節，現在全部關掉：`kubejs/server_scripts/eg_celestisynth_gates.js` 移除這個 mod 的 30 條配方（包括 Starlit Factory 與 Celestial Workbench）；`kubejs/data/celestisynth/forge/biome_modifier/` 的 4 個檔案與 `structure_modifier/nether_fortress_spawns.json` 用 `forge:none` 蓋掉隕石坑、冰刺與下界要塞的 Star Monolith（它會召喚 Traverser）；`loot_tables/chests/` 的兩個表蓋成空表，讓 mod 的兩個 global loot modifier 不再往地城與下界寶箱塞東西。mod 的設定檔（`CSCommonConfig`）只有 Keres 會不會破壞方塊一個選項，沒有覆寫。改動玩家動畫與物品渲染（GeckoLib），屬於 client 端高風險。

這是預覽相容性（preview compatibility），不是最終平衡或完整整合。Better Combat 不存在於目前 metadata，且在目前專案狀態下維持 `DEFERRED`。Touhou Little Maid 已於 2026-12-12 加入，見「食物／農業」。

Vanguard／Gunner／Arcanist 仍是設計方向與 quest／stage framework，不是已完成的 class skill systems。

### 維度／結構

Ad Astra 與 Twilight Forest 為 `CURRENTLY_INSTALLED`。Dungeon Crawl 也以結構內容存在。

- L_Ender's Cataclysm（`L_Enders_Cataclysm-3.31.jar`，mod ID `cataclysm`，CC BY-NC-ND 4.0，經 Modrinth 下載，project／version `l_enders-cataclysm`／`C3H0azzB`，2026-06）與前置 Lionfish API（`lionfishapi-3.0.jar`，mod ID `lionfishapi`，LGPL-3.0，project／version `lionfish-api`／`CPftDBcY`，需求 `[3.0,)`）為 `CURRENTLY_INSTALLED`，`side = "both"`。Curios（已安裝）是 Modrinth 上標的必要相依，`mods.toml` 沒有列。角色：Ch6／Ch7 比 Ice and Fire 的龍更強的 Boss（焰魔、咒翼靈骸、斯庫拉等 9 隻），之後由公會討伐令召喚。2026-12-09 Project Maintainer 決定**世界生成全關**：大部分結構在主世界（Ch0 就到得了）或下界（Ch3 Naga 之後），比火龍還早，所以 `kubejs/data/cataclysm/` 清空 8 個 `has_structure` biome tag（涵蓋 13 個結構），紫水晶巢的結構定義 `biomes` 改成空清單，`forge/biome_modifier` 與 `forge/structure_modifier` 改成 `forge:none`（關掉深淵使者、骸龍衛兵、紫水晶巨蟹等自然生成；深淵祭司與術士會掉武器）。細節與「不要用 structure set 的 `frequency: 0`」的理由見該資料夾的 `README.md`。Cataclysm 的 config 沒有關結構的開關；每隻 Boss 有 `health_multiplier`、`damage_cap`、`dps_cap`、`respawner`、`ignore_mobgriefing`。2026-12-10 Ch6 討伐令（焰魔、獄髓巨獸）覆寫 `config/cataclysm-common.toml`（整份是 mod 產生的預設值，只改下面幾個鍵；Forge 存檔時會重寫整份，所以理由寫在這裡）：兩隻的 `damage_cap` 與 `dps_cap` ×2（焰魔 20／14 → 40／28，獄髓巨獸 25／20 → 50／40；Project Maintainer 決定，讓重弓與公會神裝在 Cataclysm Boss 身上也有感），`ignore_mobgriefing` 改成 false，再由 `kubejs/startup_scripts/eg_cataclysm_griefing.js` 在 Forge 的 `EntityMobGriefingEvent` 對這兩隻回答 DENY（Project Maintainer 決定不拆方塊，門的戰場和公會據點才不會被打穿；其他生物照 `mobGriefing` 遊戲規則）。`health_multiplier` 1.0 → 6.0（焰魔 450 → 2700、獄髓巨獸 600 → 3600；Project Maintainer 遊戲內試打後決定，每秒傷害上限下最快約 96／90 秒），門的 Boss 波時限跟著從 6000 拉到 9000 tick。這兩隻的掉落與配方 2026-12-10 盤點過：焚化者（攻擊 14）、煉獄鍛錘（13）都比 Ch6 公會武器弱，焰魔盔甲要用獄髓盔甲升級，融合武器（布龍忒斯、虛空熔爐）還要其他 Boss 的素材，Project Maintainer 決定照常掉、不鎖。其他 Cataclysm 配方的材料仍只從已關掉的 Boss 與結構來，做 Ch7 討伐令時再依章節檢查。jar 有 1 個石材切割配方讀不進去（`azure_seastone_brick_stair_from_stonecutting`，結果為空），是 mod 本身的問題。授權 ND：只用 packwiz 連結下載，材質與模型不能改作。

Blue Skies、Terralith、YUNG's series 與 When Dungeons Arise 不存在於目前 metadata。不得從 metadata 存在推論已完成最終維度進度或平衡。

## 整合風險等級

| 類別 | 風險 | 原因 | 說明 |
|---|---|---|---|
| 大型工業系統 | 高 | 可能壓過 Create、增加 recipe 複雜度，或使模組包偏離公會遠征節奏。 | 只能在有明確 progression design 時加入。 |
| 高數值裝備／endgame equipment | 高 | 可能跳過 Boss Gate、defense gate 與 Ad Astra 準備。 | 需要 loot 與 stage control。 |
| Loot table 大幅改寫 | 高 | 早期結構 loot 可能繞過規劃中的進度。 | 需要 FTB Quests／KubeJS／GameStages review。 |
| 維度／Boss mega-mods | 高 | 會增加 worldgen、loot、scaling 與 progression conflicts。 | 以獨立批次測試。 |
| 武器／遺物／飾品 | 中 | 支援 RPG 目標，但可能快速扭曲平衡。 | 需要 class identity 與 loot pacing。 |
| 地城／結構內容 | 中 | 適合探索，但必須檢查 loot density 與 generation load。 | 需要新世界測試。 |
| 食物／農業 addons | 中 | 通常風險較低，但可能影響生存壓力與 Create automation。 | 保持 rewards 保守。 |
| QoL／地圖／資訊 Mod | 低 | 通常只有較低的進度風險。 | 仍須驗證 client／server side requirements。 |
| 效能 Mod | 低 | 是重要 baseline，但仍可能發生 mixin conflicts。 | 變更後執行 smoke test。 |
| 家具／建築內容 | 低 | 以低進度風險支援基地識別。 | 注意 recipe conflicts 與 block count。 |

## 明確設計決策

由目前 Repo metadata 或文件確認：

- Minecraft 鎖定為 `1.20.1`。
- Loader 為 Forge。
- Forge metadata 為 `47.4.10`。
- Java `17` 是文件記錄的 runtime target。
- Create metadata 為 `create-1.20.1-6.0.8.jar`，沒有明示的 `pin` 欄位。
- Ad Astra metadata 為 `ad_astra-forge-1.20.1-1.15.20.jar`，沒有明示的 `pin` 欄位。
- Create: Ad Astra Compatibility 不存在於目前 metadata，且在 Phase 1 發生相容性問題後被 deferred。
- KubeJS 已存在，但目前 Release notes 表示 Chapter 3-5 MVP gates 沒有新增 KubeJS gameplay logic。
- Refined Storage 不存在於目前 pack metadata。
- Applied Energistics 2 不存在於目前 pack metadata。
- Botania 不存在於目前 pack metadata。

## Create／Ad Astra 歷史相容性紀錄

狀態：`HISTORICAL`

- 在較早的 Create `0.5.1j` baseline 下，Ad Astra `1.15.20` 曾發生涉及 `com/simibubi/create/api/registry/CreateRegistries` 的 startup crash。
- 當時的歷史處置是將 Ad Astra 降級至 `1.15.19`，並從該 Phase 1 組合移除 Create: Ad Astra Compatibility。
- 舊 crash、error class 與降級處置仍是相關歷史證據，但不得覆蓋目前 Create `6.0.8`／Ad Astra `1.15.20` 的 packwiz metadata。

## 規劃中／延後內容

以下項目是 roadmap 或 planning references；除非未來 metadata 另有證據，否則不是目前已安裝系統：

- 正式 class skill tree、class gear locks 與 active class skills。
- Palladium 或 Pufferfish's Skills 評估。
- Gunner firearm line。
- Arcanist spell curve 與 magic expansion。
- 完整 Boss chain 與 Boss Gate enforcement。
- 完整 defense／wave／invasion system。
- Guild Threat 與 Dragon Disaster systems。
- Endgame calamity、divine gear 與 postgame boss rush。
- 額外維度、大型 structure mods 與 major combat content。

## 測試政策

新增、移除 Mod 或變更版本時，使用乾淨的測試流程：

1. Client 可進入 main menu。
2. Dedicated server 可以啟動。
3. 可以生成新世界。
4. Player 可以進入並保持連線。
5. JEI 顯示核心 recipes。
6. FTB Quests 可以開啟，且相關 chapters 可正確 parse。
7. GameStages rewards 可在預期位置授予。
8. Create 與 Ad Astra 核心互動仍可載入。
9. 儲存、退出、重新啟動並再次進入世界。
10. 檢查 logs 中是否有 mod loading errors、FTB Quests errors、GameStages errors、KubeJS errors 與 fatal crashes。
