# EG:SF 輕量生活 RPG 系統（Hypixel 風格）｜backlog

最後更新：2026-12-12
狀態：backlog，尚未實作。2026-12-12 Project Maintainer 決定四個系統都要做，方向見 §2，細節還沒設計。
用途：停放四個參考 Hypixel SkyBlock 的輕量公會系統，避免它們在其他工作時悄悄混進範圍。
不能用來：當成已核准的工作清單，或做真正的技能經驗、寵物、僕從系統。

## 0. 摘要

- 四個系統：公會研究圖鑑、公會後勤設施、女僕／遺物夥伴／職業輔助、公會戰利品殿堂。
- 2026-11-29 決定延到 v1.0 之後。
- 2026-12-10 Project Maintainer 決定先補「公會本身」：合約板 → 公會核心 → 研究圖鑑與戰利品殿堂。後勤設施與女僕／遺物夥伴沒有跟著提前。
- 經濟這塊已經另外做了（星輝幣、合約板、軍需處、Lightman's Currency 的玩家商店與拍賣所），這四個系統不要再做一套。
- 2026-12-12 Project Maintainer 決定四個系統都做，各自的方向見 §2。原本「第一版接在 Ch1、不新開章節、只用 FTB Quests」的限制作廢：合約板、軍需處與遺物鑑定所都已經是獨立章節。

## 1. 四個系統

| 系統 | 內容 | 想給玩家的感覺 |
| --- | --- | --- |
| 公會研究圖鑑（Guild Research Codex） | 用打勾清單記錄發現過的東西、材料、Boss、遺物或路線 | 進度有被公會記下來，但不是真的研究系統 |
| 公會後勤設施（Guild Logistics Facilities） | 用簡單的任務表現公會廚房、倉庫、工坊、軍械庫或補給區 | 據點像一個正在運作的公會設施 |
| 女僕／遺物夥伴／職業輔助 | 給 Touhou Little Maid、遺物或職業輔助一個輕量的支援定位 | 保留生活與支援的味道，但不是第四職業，也不是寵物系統 |
| 公會戰利品殿堂（Guild Loot Hall） | 展示或清點 Boss 頭像、稀有掉落、遺物與遠征紀念 | 戰利品與勝利讓全隊看得到 |

## 2. 實作方向（2026-12-12，Project Maintainer 決定）

| 系統 | 方向 | 還沒決定 |
| --- | --- | --- |
| 公會研究圖鑑 | 獨立的「公會圖鑑」章節，每章一排登錄任務（材料、怪物、結構），用 repo 已驗證的 `item`、`kill`、`structure`、`dimension` task | 登錄要不要收走物品、獎勵給多少星輝幣 |
| 公會後勤設施 | 獨立的設施章節，部門「進駐」：蓋好設施，部門搬進來，合約板才開這個部門的訂單（見 §2.2） | — |
| 女僕／遺物夥伴／職業輔助 | 2026-12-12 已加入 Touhou Little Maid 1.5.3：女僕一開始就能召喚，生活模式不擋；戰鬥模式跟著章節開（近戰 Ch1、弓弩 Ch2、三叉戟 Ch3、彈幕 Ch4、TaCZ 槍 Ch5，`kubejs/server_scripts/eg_maid_combat.js`）；AI 聊天、語音關掉 | 女僕支線任務還沒做：怎麼引導玩家召喚、跟後勤設施（例如女僕宿舍）怎麼接 |
| 公會戰利品殿堂 | 獨立的「戰利品殿堂」章節：玩家在本部自己蓋展示牆，擺出 Boss 頭像與頭骨（見 §2.3） | 展示獎勵要發什麼（Project Maintainer 之後再評估） |

### 2.1 公會圖鑑（2026-12-12，Project Maintainer 定案）

- 定位：主線記「做了什麼」，圖鑑記「見過什麼」。只收主線沒要求、但世界裡找得到的結構、怪物與材料，不重複登錄主線已經有的任務（例如 Naga 庭院、擊敗巫妖）。
- 版面：一章一列，每列四格（地點 `structure`／`dimension`、生物 `kill` 1 隻、材料 `item`、遺跡紀念 `item`），每格 1–2 條，最後一格「整頁完成」依賴前面全部。
- 登錄不收走：`item` task 不寫 `consume_items`，照 `data.snbt` 的 `default_consume_items: false`，持有就算完成。（2026-12-12 起鑑定所改收討伐獎章，頭像不會被收走。）
- 解鎖：跟著章節開放，第 N 章那一列依賴前一章的完成任務（照 `scripts/build_contracts.py` 的 `CH1`–`CH5` 寫法），不劇透後面的地點。
- 獎勵：每條 1 枚星輝幣，整頁完成 5 枚，加一行職員評語，不發物品（不會跳章）。Ch0–5 約 40 條，全部做完約 70 枚。
- 第一個 PR 做 Ch0–Ch5。Ch6 等章節解除隱藏再補。
- 第一版條目（2026-12-12 Project Maintainer 定案，30 條，ID 都從 jar 查過）：

| 章 | 主題 | 地點 | 生物 | 材料／紀念 |
| --- | --- | --- | --- | --- |
| Ch0 | 主世界地表 | `#minecraft:village`、`minecraft:pillager_outpost` | `minecraft:witch` | `minecraft:amethyst_shard` |
| Ch1 | 法師與奇幻結構 | `irons_spellbooks:pyromancer_tower`、`irons_spellbooks:mountain_tower` | `irons_spellbooks:pyromancer` | `iceandfire:pixie_dust` |
| Ch2 | 地底與 Create 的礦 | `minecraft:mineshaft`、`terramity:court_of_gnomes` | `terramity:cave_gnome` | `create:raw_zinc` |
| Ch3 | 暮色森林外圍與下界 | `twilightforest:hedge_maze`、`minecraft:fortress` | `twilightforest:kobold`、`minecraft:wither_skeleton` | `twilightforest:raven_feather` |
| Ch4 | Terramity 異常樣本 | `terramity:chthonic_cathedral`、`terramity:infested_laboratory` | `terramity:hellrok`、`terramity:megabite` | `terramity:ruby`、`terramity:sapphire` |
| Ch5 | 海、奇獸 | `iceandfire:cyclops_cave`、`iceandfire:siren_island` | `iceandfire:sea_serpent`、`iceandfire:cockatrice` | `iceandfire:siren_tear`、`iceandfire:cyclops_eye` |

  - 排除：loot-gate 關掉的結構（Cataclysm、Iron's 地下墓穴等、蛇髮女妖神殿、九頭蛇洞穴、龍穴龍巢、試煉尖塔、Apotheosis 高塔）、主線已有的（Naga 庭院、地城、暮色森林維度、主線 Boss、龍骨）、合約板與鑑定所會收的（奧術精華、`terramity:chthonic_crystal` 與靈魂）、Boss 頭像（留給戰利品殿堂）。
  - Ch4 原本是暮色森林深處，跟 Ch3 重複，改成 Terramity；Ch2 的地精保留，當 Terramity 的入門。
- 做法：比照合約板，用 script 產生章節檔並加 `--check` 給 CI 跑，放在「公會設施」分組。結構 ID 動工時用 `scripts/find_in_jars.py` 從 jar 查，不憑記憶寫。

### 2.2 部門名冊與後勤設施（2026-12-12，Project Maintainer 定案）

起因：任務書裡的部門沒有被介紹過就直接出場（Ch1 一次冒出五個，Ch2 公告直接說「四個部門」），還有補給部、討伐部這些重複的名字。

- 部門（8 個）：工程部（機器、建築）、後勤部（把各部門要的東西做成 Create 產線）、鍛造部（武器、盔甲，對應前鋒）、軍械部（槍、子彈，對應銃士）、奧術院（捲軸、墨水、藥劑，對應奧術師）、炊事部（伙食）、探險部（地圖、偵查）、討伐課（討伐案、懸賞）。
- 窗口（3 個）：軍需處、遺物鑑定所、圖鑑室。
- 合併：補給部 → 炊事部；討伐部 → 討伐課；軍需處的「前鋒營」課程 → 鍛造部（三職業各對應一個部門）。Ch0 不出現部門。隱藏中的 Ch6–11 解除隱藏時再照這份名冊改。
- 出場：不加新的報到任務，在部門第一次出場的那題補一句它管什麼。Ch1 每個職業只先認識自己的部門；Ch2 公告點名四個部門；後勤部在「後勤部：攪拌器」介紹。
- 後勤設施（第二個 PR，`scripts/build_facilities.py`）：「公會設施」分組的新章節，用 script 產生並加 `--check`。每個有合約的部門一題進駐任務，用 `observation` task 看著擺好的方塊（第一次使用，鍵名 `to_observe`、`observe_type`、`timer` 從 jar 的 `ObservationTask` 查到）。進駐不另發獎勵，合約板對應部門的前置改成進駐任務。

| 設施 | 方塊 | 什麼時候開 | 開放 |
| --- | --- | --- | --- |
| 廚房 | `farmersdelight:cooking_pot` | Ch1 完成 | 炊事部合約 |
| 工坊 | `create:mechanical_press` | Ch2 完成 | 工程部合約 |
| 抄寫室 | `irons_spellbooks:inscription_table` | Ch2 完成 | 奧術院合約 |
| 軍械庫 | `tacz:gun_pegboard`（原本想用彈藥組裝台，但銃士 Ch1 就做過了，改用掛槍的穿孔板） | Ch4 完成 | 軍械部合約 |

  - 星輝幣只有合約板發得出來，所以沒蓋廚房就賺不到錢。Ch1 結尾要提醒。
  - 已經在玩的存檔，合約會重新鎖住，要蓋了設施才開。
  - `observation` 只確認玩家看過那個方塊，不檢查它是不是擺在總部裡。
  - 鍛造部、探險部、討伐課還沒有合約，這次先不做設施。

### 2.3 戰利品殿堂（2026-12-12，Project Maintainer 定案）

- 只收擺得出來的戰利品（方塊或實體）：FTB Quests 檢查不了物品展示框裡放了什麼。用 `observation` task，頭像用 `BLOCK_TAG`（地上和牆上是不同方塊，每件一個 `egsf:hall/<名稱>` tag），火龍頭骨用 `ENTITY_TYPE`（`iceandfire:dragon_skull`）。
- 擺過就算：擺好、看著它一秒就完成。2026-12-12 起鑑定所改收 Boss 討伐獎章，頭像專門留著展示。
- 先不發物品，只給職員評語，Project Maintainer 之後再評估要發什麼。
- 殿堂由玩家自己在本部蓋，任務只引導、不檢查位置，不改總部藍圖。
- 第一版：Naga 頭像、凋零骷髏頭顱（Ch2 完成後）、Lich 頭像（Ch3 完成後）、火龍頭骨（Ch4 完成後）。死者之王沒有頭像，不收。
- 做法：`scripts/build_hall.py` 產生章節檔與 tag，加 `--check` 給 CI 跑，放在「公會設施」分組。

共同原則：

- 每個系統都保持很小，不要讓玩家多學一套大型系統。
- 它們是公會據點的風味層，不是新的進度骨架，不擋主線。
- 要用錢就接星輝幣，不另開貨幣。
- 一個系統一個 PR。動工前先寫小的設計提案，再改任務檔。

## 3. 公會聚落藍圖（提案，2026-12-11）

想法是把主城從「一座蓋好的要塞」擴充成「一群人逐步住下來的聚落」。pack 提供骨架（廣場與道路）、地塊標記和一組可選的建築藍圖，用不用由玩家決定，不擋主線。目前還沒核准，也不放進 Ch7，但 Ch7 如果需要發射場藍圖，可以單獨先做。

| 部分 | 提案 |
| --- | --- |
| 骨架 | 以 chunk 為單位，核心 6×6 chunks（96×96），南邊入口、北邊公會廳，中間 31×31 廣場。格線對齊 FTB Chunks 的圈地 |
| 道路 | 主街寬 7、支路寬 5、小徑寬 3，做成 16 格一段的零件，讓玩家自己往外接 |
| 地塊標記 | 地面外框、四角燈柱，中間放一個代表用途的功能方塊，不放半成品建築 |
| 第一批建築 | 公會廳、工程部工坊、鍛造部、兩種住宅 |
| 材料 | 2026-12-22 改成用兌換券換整棟的藍圖與建材，見下面「建築兌換」 |
| 任務 | 「公會設施」分組的支線章節，只問有沒有蓋，不檢查是不是用我們的藍圖，也不發星輝幣，避免蓋房子變成刷錢 |

建築風格與建築清單照 [`BUILD_STYLE.md`](../BUILD_STYLE.md)（2026-12-22 更新）。

### 建築兌換（2026-12-22）

Project Maintainer 2026-12-22 決定方向，未實作：玩家交大約 1/10 的素材或代表性材料，換公會建築兌換券，再用券選一棟建築，拿到藍圖和裝好全部建材的界伏盒。

體驗：公會認的是「你有出力」，剩下的由公會倉庫補齊。玩家不用燒幾千塊石磚，時間花在選哪一棟、蓋在哪裡。

第一棟是公會總部：Ch1 直接送一張券，不用交材料，當作兌換的教學（Project Maintainer 2026-12-22）。總部固定只收這一張券，不照下面的盒數計價（Claude 的提案，否則一張券換不起總部）。

流程（細節是 Claude 的提案，未確認）：

1. 繳材料的任務給兌換券。一張券大約對應一盒建材（最多 1728 個方塊），所以一張券約 3 組代表性材料，例如圓石、雲杉原木、安山岩。
2. 每棟建築一個任務，交券就拿到。大建築要多張，張數等於盒數。
3. 獎勵是一張寫好的藍圖，加上幾個裝好建材與火藥的界伏盒。界伏盒放在藍圖加農炮旁邊就能直接供料，不用拿出來。
4. 內容由 script 從 `.nbt` 數出來產生，藍圖改了就重新產生，不手寫清單。

要守住的：

- **拆建材賺差價**：交 1/10 拿回全額等於 10 倍。所以用券每棟每隊只能換一次。住宅與路燈可以重複換，第二次起不收券，改交全額材料（Project Maintainer 2026-12-22）；其他建築不能重複換。
- **多人重複領**：FTB Quests 的獎勵預設每個隊員各領一份，這裡要設成整隊一份。
- **跳章**：每棟依章節開放，盒子裡不放那一章還拿不到的材料。界伏盒本身提早出現可以接受，因為 Ch0 就有背包。

查到的（讀 Create `6.0.8` 的 bytecode，還沒在遊戲內確認）：

- 藍圖物品的 `File`、`Owner` 決定讀哪個檔。伺服器讀 `schematics/uploaded/<Owner>/<File>`，玩家端讀 `schematics/<File>`。所以 pack 在兩個位置各放一份，`Owner` 填固定名稱 `egsf`，就能直接發寫好的藍圖，不用藍圖桌與空白藍圖，也不受每人 10 個上傳檔的限制。
- 藍圖加農炮從相鄰方塊的 `ITEM_HANDLER` 拿建材，火藥也會從那裡補。
- 舊總部有 15,846 個方塊，不含火藥就要 257 格、10 個界伏盒。新建築的大小要把盒數算進去。

動工前的探針：發一張寫好 `Owner` 的藍圖，配一個裝滿的界伏盒，在 dedicated server 上看玩家能不能擺放、加農炮能不能蓋完。

已知的 Create `6.0.8` 限制（讀原始碼，還沒在遊戲內確認）：

- 藍圖檔上限 256 KB，比的是 gzip 後的檔案大小，藍圖桌只列 `schematics/` 第一層。
- 每個玩家最多 10 個上傳檔，第 11 個會刪掉最舊的，舊藍圖物品跟著失效。
- 加農炮看起來是直接放方塊，大概擋不住別人圈的地。
- 目標 chunk 沒載入時加農炮會暫停。

動工前還要試：加農炮會不會打進別人的圈地。

等 Project Maintainer 決定：

- 要塞和聚落怎麼共存。建議兩條路並列，讓玩家選，既有世界不用拆。
- 核心要 6×6 還是 4×4 chunks。建議 6×6，4×4 比較好找地，但看不出聚落的樣子。

## 4. 明確不做

- 真正的技能經驗、寵物系統、僕從系統。
- 另一套貨幣、商店或拍賣：要用錢就接現有的星輝幣、軍需處與 Lightman's Currency。
- 不改 Ch3–5 與 Ch9–11 的主線任務。

## 5. 之後可以接的內容

已經做好、可以直接接上的公會內容（2026-12-12）：

- 合約板（`contracts.snbt`）：炊事部、工程部、軍械部、奧術院的可重複訂單，發星輝幣。後勤設施可以從這些部門長出來。
- 遺物鑑定所（`relic_appraisal.snbt`）：交 Boss 討伐獎章換飾品（2026-12-12 起，之前收頭像與 Terramity 靈魂）。
- 軍需處（`quartermaster.snbt`）：用星輝幣買補給、附魔書與印記。

mod：

- 暮色森林：支線遠征的發現紀錄。
- Terramity：異常樣本、災厄風格的支線。
- Touhou Little Maid：支援與生活內容。現況：2026-12-12 已安裝（1.5.3），戰鬥模式跟著章節開，支線任務還沒做。
- Artifacts 與 Curios：遺物收藏與 Build 多樣性。現況：遺物鑑定所用 Boss 討伐獎章換飾品，頭像留給戰利品殿堂。
- Simply Swords：武器展示或軍械庫進度。
- Lootr 與地城內容：戰利品殿堂或遠征紀念。

動工前重新掃一次 Ch1、目前的任務、已安裝的 mod 與 CHANGELOG，先寫小的任務設計提案，再改 FTB Quests 檔。
