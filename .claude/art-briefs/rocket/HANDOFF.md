# 交接單：Ch7 火箭組裝台

寫於 2026-12-29，由雲端 session 交給本機。做完後刪掉這份，結論留在 [`rocket_brief.md`](rocket_brief.md)。

## 現在的狀態

| PR | 內容 | 狀態 |
| --- | --- | --- |
| #434 | RP-1、液氧瓶、點火時檢查執照 | 已合併 |
| #435 | 火箭零件的 Create 配方、新的一階火箭配方、暫代圖示 | 已合併 |
| #436 | 組裝台的試作紀錄與升力體草稿，還沒有遊戲內容 | 草稿，branch `claude/ch7-rocket-fuel-9kdz5k` |

- 接手：`git fetch origin claude/ch7-rocket-fuel-9kdz5k`，在這條 branch 接著做，PR 沿用 #436。先看最後一個 commit 的 CI 有沒有過。
- 雲端 session 交接後不再 push 這條 branch。
- 測試 instance「EGSF 測試」還沒更新到 #434、#435，Yoi 要試飛前先同步。

## Yoi 親口決定的

- 在發射台上看著零件真的組成火箭，用公會自己的模型，比 Ad Astra 的大一點。
- 外形參考 X-33／VentureStar，白色款，分段沿用。
- 支線的 Roton 換成 SpinLaunch。
- 零件圖示先用 Claude 的暫代圖，等 Yoi 回到家再請 rena 重畫。
- 三個零件的 Create 步驟（已在 #435）。

**還沒得到同意：**

- 開始做正式的組裝台。問過了，Yoi 沒有回答「開始」，只說交給本機。動工前先跟 Yoi 確認下面的流程。
- #436 的 merge。
- 組裝流程的細節、一階用小台與二階用放大版、陀螺儀仿製（一個收 1 個精密機構）、SpinLaunch 與戴森雲的內容，都是 Claude 的提案。
- 星界執照用直式護照圖、整張燃料路線表（返航燃料組、Ch8 甲烷）：當時的「同意」來自自動化訊息。已跟 Yoi 說明過，Yoi 沒有回應。

## 要做的事

提案的流程：控制台方塊放在發射台旁，玩家拿零件一個個裝，隊友可以分著裝，最後點火測試，完成後變成 Ad Astra 的 `tier_1_rocket` 實體。

| 順序 | 裝什麼 | 模型的零件名稱 |
| --- | --- | --- |
| 1 | 推進器 | `engine` |
| 2 | 機身段 1 | `hull_1`（推力框架） |
| 3 | 推進劑艙 ×2 | `bay_rp1`、`bay_lox` |
| 4 | 機身段 2、3 | `hull_2`、`hull_3`（外殼左右合攏） |
| 5 | 機身段 4、符文電路板 | `hull_4`（駕駛艙） |
| 6 | 龍鋼隔熱瓦 | `tiles`（機腹） |
| 7 | 導航陀螺儀 | `nose` |
| 8 | 尾翼 ×4 | `wing_right`、`wing_left`、`fin_right`、`fin_left` |
| 9 | 靜態點火：RP-1 與液氧瓶 1 | 用量未定 |

試作已經看到、一定要改的：

1. **腳架會跟著飛走。** 現在畫在 `engine` 裡，要拆成獨立的零件，留在發射台上。
2. **升空的火焰是 Ad Astra 的一條細柱**，要換成跟氣塞引擎一樣寬的一排。
3. **玩家坐在引擎的位置。** 座位與第一人稱視角移到駕駛艙，第三人稱鏡頭拉遠。

還沒開始的：

- 控制台方塊、裝到一半的進度存檔與多人同步、零件退還（拆掉控制台或發射台時）、音效。
- 組裝空間檢查：模型含翼寬約 11 格、高約 11 格，碰撞範圍還是 Ad Astra 的大小。
- 火箭的物品欄圖示與登陸後的樣子。外觀換成透明後，原本的圖示用同一張貼圖，要另外處理。
- 組裝台做好後，移除 `eg_rocket_parts.js` 裡的 NASA 工作台配方，並改 `12` §3 與 CHANGELOG。
- 任務還沒有發執照、陀螺儀、電路板與隔熱瓦，生存模式目前組不出火箭，也上不了太空。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| [`build_lifting_body.py`](../../../scripts/art/build_lifting_body.py) | 定案方向的模型。輸出白、深藍兩款與測試用的 `probe_white.zip` |
| [`build_rocket.py`](../../../scripts/art/build_rocket.py) | 第一版圓筒火箭，沒有採用，正式版做好後可以刪 |
| `probe_client.js`、`probe_startup.js`、`probe_server.js` | 試作 script，只放測試環境，不能進 `kubejs/` |
| `draft_lifting_body.png`、`draft_claude.png` | 兩版的離線預覽 |
| `kubejs/*/eg_rocket_parts.js`、`eg_rocket_fuel.js` | 已上線的零件、配方、燃料與點火檢查 |

演出可以參考升級儀式台（`eg_upgrade_altar.js` 三份），做法照 `/guild-model`、`/guild-fx`、`/kubejs`、`/runtime`。

## 重現試作

1. `python3 scripts/art/build_lifting_body.py <scratchpad>/ship`（要 `numpy`、`Pillow`）。
2. 把 `probe_white.zip` 裡的 `assets/` 解到測試 client 的 `kubejs/assets/`。
3. 在測試 client 的 `kubejs/assets/ad_astra/textures/entity/rocket/tier_1_rocket.png` 放一張全透明的圖，蓋掉原本的外觀。
4. 三支 probe 改名成 `zz_rocket.js`，分別放進測試 client 的 `client_scripts/`、`startup_scripts/` 與測試 server 的 `server_scripts/`，重開 client。
5. 在主世界 `30 -60 30` 放 `ad_astra:launch_pad[part=center]`（座標寫死在 `probe_server.js`，超平坦世界的地面），人站在北邊往南看才看得到機背。
6. `kubejs custom_command zzshow` 播放組裝；`zzhide` 清掉；`summon ad_astra:tier_1_rocket 30.5 -59.875 30.5` 後 `zzlaunch` 讓它升空。

## 踩過的坑

- 改了 client script 要 F3+T 才會載入，`/kubejs reload client_scripts` 沒有作用。
- Ad Astra 的 `LAUNCH_TICKS` 不要從 script 設，玩家會被踢下線（`eg_rocket_fuel.js` 開頭）。
- 執照與液氧要在點火時檢查，登陸才檢查會讓玩家從 600 格高空摔下來。
- Create 的機械手手上沒東西時，半成品會停在它底下。做機身段的線只放兩台機械手。
- Create 只看底材與第一個步驟選配方，新的鐵板配方第一步不能跟龍鱗、空燃燒室、安山合金重複。
- NASA 工作台的成品會噴到方塊上方，不進背包。
- 弧面的板子用一個四邊形畫。拆成兩個三角形，烘出來的反光會碎。

## 測過與沒測過

都是單人、軟體繪圖、機器與材料用指令擺好。

- 測過：三個零件的產線、在 NASA 工作台組出火箭、組裝動畫與點火、替換外觀後升空。貼圖集沒有變大（8192×4096）。
- 沒測過：真人駕駛新模型飛到月球、用 #435 新配方組的火箭實際飛行、從月球飛回、種田生質柴油整條線、用氧氣裝填機製氧、多人、一般顯示卡與 Windows 內顯的幀數、光影。

## 之後的點子（都還沒設計）

- **SpinLaunch 支線**：Create 供應轉速與應力，把貨物甩到月球前哨站。過載太大，只送貨不載人。支線不能變成必要條件（`04` §2 的邊界）。
- **戴森雲**：開放水星後的全服目標，太陽帆用水星的拋射機射上去。
