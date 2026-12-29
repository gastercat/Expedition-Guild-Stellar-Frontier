---
name: guild-npc
description: 新增或修改 EG:SF 的公會 NPC（站在部門櫃台後面的人，例如 Rei、工程部長、深雪、老師傅）時使用：從設計圖需求單、專屬 3D 人形與表情、櫃台方塊，到台詞、交貨或指引清單，以及聊天用的懸浮窗口，最後在本機進遊戲看過四個方向，並整理遊戲內測試步驟。也適用於只改 NPC 的臉、台詞或窗口版面。
argument-hint: [NPC 或部門，例如 槍匠；或要調整的地方]
---

# /guild-npc

公會 NPC 的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準；程式格式以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 的「KubeJS 用書本當對話畫面、代收 FTB Quests 的任務」和「把一隻生物換成自己的 3D 模型（KubeJS）」為準。script 陷阱照 [`/kubejs`](../kubejs/SKILL.md)，改任務照 [`/quest`](../quest/SKILL.md)。

已經做好的十二位：Rei（總部）、工程部長、深雪（炊事部）、老師傅（鍛造部）、奧術院院長、討伐課長、遺物鑑定師、倉庫管理員、槍匠、軍需官、嚮導、星音（星界局）。新的 NPC 從最像的那一位複製。

## 1. 整體怎麼運作

原則（Project Maintainer 2026-12-23）：**常常重複做的事找人，需要看說明的事看任務書。** 2026-12-24 起合約、商店、鑑定與補發只在櫃台辦，任務書看不到，所以**出錯時的退路不能拿掉**：窗口開不起來要能用書本，櫃台弄丟要能合成，櫃台要由看得到的任務發。主線不可以依賴櫃台；唯一的例外是職業登記與職業配給（2026-12-25 Project Maintainer 決定，`eg_class_desk.js`），Rei 的櫃台由 Ch1 第一題發，也能合成。

玩家放下櫃台，部門的人就站到櫃台後面。櫃台才是準的，人只是跟著櫃台：不見了會補、被搬走會拉回來、拆掉櫃台就離開。

| 檔案 | 內容 |
| --- | --- |
| `kubejs/startup_scripts/eg_guild_counter.js` | 註冊櫃台方塊 |
| `kubejs/assets/egsf/models/block/guild_counter_<部門>_model.json` | 櫃台模型，手寫，只用原版材質 |
| `kubejs/server_scripts/eg_guild_npc.js` | **`NPC_STAFF`：一筆就是一位 NPC**。生成、台詞、交貨、清單、配方都在這支 |
| `scripts/art/npc_figure.py` | 人形的共用工具：方塊、上色、表情、預覽圖 |
| `scripts/art/build_npc_<id>.py` | 一位一支，產生 `models/item/npc/` 和 `textures/item/npc/`。產生的檔案不要手改 |
| `kubejs/startup_scripts/eg_guild_figures.js` | `FG_PARTS`：零件清單，順序就是 `CustomModelData` |
| `kubejs/client_scripts/eg_guild_figures.js` | `FD_FIGURES`：名字對到人形、關節、手的角度。頭轉向、眨眼、呼吸也在這裡 |
| `kubejs/client_scripts/eg_guild_talk_scene.js` | 懸浮窗口的版面、文字、按鈕、滑鼠 |
| `kubejs/startup_scripts/eg_guild_talk_scene.js` | 窗口的事件掛鉤：畫 HUD、藏名牌、攔滑鼠 |

出錯時會自己退回去：人形畫不出來就變回村民，窗口 3 秒內沒開就改用書本。改動時不要拿掉這兩層。

## 2. 先定人設和造型

1. 讀 [`13_EGSF_Story.md`](../../../docs/design/13_EGSF_Story.md) 裡這個人的部分，確認他知道什麼、什麼時候才能說。
2. 決定他做哪一種事：**收合約**（有一題公告，後面接著可重複的任務，交貨或擊殺數都可以），**賣東西**（軍需官），或**列清單**（沒有合約，改列任務，點一下翻到任務書）。不要為了讓他有事做而新增合約。
3. 造型由 Yoi 決定並提供設計圖，不要自己先做。需求單要寫清楚：
   - 正面、背面、側面全身，加一張頭部特寫；手持物和帽子另外畫。
   - 純色背景、沒有文字，方塊身體，大色塊。
   - 一個主色、一個遠看就認得的輪廓，以及一件跟個性有關的小東西（Rei 的鉛筆、深雪的鯨魚）。
   - 是在上班的普通人：油漬、麵粉、火星燒的洞。
4. 每位有一種自己的**特別表情**，只給少數台詞用：Rei 臉色發白、工程部長嚴肅、深雪鼓臉、老師傅閉眼聆聽、院長被一個字卡住、討伐課長喊痛、鑑定師緊張、管理員打哈欠。

名字、性別和代名詞沒有定案時，問 Yoi 或避開代名詞。

**先問設計圖的角色是不是別人的。** 是的話查到作者自己的授權聲明，也查它是不是另一個角色的二創（深雪的女僕裝前面還有原作者）。授權允許才做，並在 `kubejs/assets/egsf/credits.txt` 和 README 的「素材來源」寫作者、授權、網址與改了什麼；`Figure(..., 授權文字)` 會寫進每個模型。**聲明只算它寫到的那個角色**，同一位作者的其他角色要另外確認（ZipZipPipe 的聲明只寫鯨魚娘）。2026-12-24 用到的是 CC BY-NC-SA 4.0：要標作者、不能商用、改作要用同樣的授權。

## 3. 做人形

複製最像的 `build_npc_<id>.py` 再改。需要 `numpy` 和 `Pillow`，沒有就在 scratchpad 建 venv。

```bash
python3 scripts/art/build_npc_<id>.py <scratchpad>/<id>.png
python3 .claude/skills/guild-npc/preview_faces.py <scratchpad>/faces.png <id> rei
```

第一張是正面、背面、側面和半身近照，拿來跟設計圖並排；第二張把每個表情放大，再縮到遊戲裡的大小。

**身體**

- 1 單位是玩家模型的 1 像素，4 texel。x 是從正面看的左到右，人面向 +z。玩家身高 32，帽子最高到 36。
- 零件：`head`、`body`、`arm_right`、`arm_left`，長髮另外一個 `hair`（只跟著頭轉三分之一）。頭上的東西全部放 `head`。
- 共用的畫法在 `Figure`：`both`（左右對稱）、`arms`、`lock`（一束捲髮）、`skirt`、`coat`、`badge`（公會徽章），臉用 `Face`。範例看 `build_npc_keeper.py`。
- 手持物畫在手臂的零件裡，手臂在遊戲裡會往前抬 40 到 46 度。要保持水平或直立的東西（飯碗、水晶、羽毛筆）用 `turn=('x', 45, 手的位置)`，手臂也抬 45 度。
- 手抬起來剛好跟桌面一樣高，掛在手下面的東西會藏進櫃台裡（管理員的提燈，2026-12-24）。改成立在手上面。
- 胸前的徽章會被前面的頭髮擋住，前面那束頭髮要往外放（x 約 2.9）。
- 模型最高只能到 36。更高的東西（軍需官的髮髻）放進 `top` 零件，`FD_FIGURES` 加 `top: 8`，會跟著頭一起動。
- `turn` 只能用 0、±22.5、±45 度，一個方塊只能轉一個軸。
- 顏色比設計圖亮一點，遊戲會把側面壓暗。
- 兩個面不要剛好在同一個平面，會閃爍；差 0.05 以上。

**臉**

- 眼睛要離瀏海遠一點，眉毛不要內側高、外側低（看起來在擔心）。
- **嘴巴要窄，張開的嘴整塊塗紅。** 上緣畫深色橫條、嘴角再往上翹，縮小後就是鬍子（深雪，2026-12-24）。「︿」形的嘴也一樣，不高興就畫一小塊嘟起來的嘴。
- 舌頭和皮膚的顏色要分得開，不然只剩上面那一條看得到。
- 一定要看縮小的那幾張，只看放大圖看不出來。

**接上遊戲**

1. `FG_PARTS` 加上所有零件，包括每個表情的頭。**一律加在最後面**，插在中間會讓其他人換錯零件。
2. `FD_FIGURES` 加一筆。鍵要跟 `NPC_STAFF` 的 `name` 完全一樣，玩家端靠名字認人。`right`、`left` 是手臂 `[往前, 往內]` 的角度，跟 `f.preview(...)` 最後兩個參數用同一組。
3. 表情名稱就是 `<id>_head_<表情>`，台詞裡用 `face` 指定。

## 4. 做櫃台

- 複製一個 `guild_counter_*_model.json` 改材質和桌上的東西。**模型正面（客人那邊）朝北**，桌面高度 15。
- 材質只用原版的。寫完先確認每個材質名稱都在原版的 `textures/block/` 裡，寫錯會顯示紫黑格，log 不一定看得到（星音的錶盤，2026-12-29）。正面掛一個看得懂的招牌，桌上放兩三樣工作用的東西。NPC 手上已經拿著的，不要在桌上再放一個。
- 桌上的東西不要擋到 NPC 的臉和手：客人站在正面，鏡頭高度大約是 1.6 格。高的東西（燈、包裹）放在沒有拿東西的那隻手前面，靠客人這一側。
- `eg_guild_counter.js` 加一行 `counter('<部門>', 亮度)`；`lang/zh_tw.json` 和 `en_us.json` 各加 `block.egsf.guild_counter_<部門>`。
- 模型檔名要有 `_model`，沒有 `_model` 的那個名字會被 KubeJS 自己產生的檔案占走。
- `eg_guild_npc.js` 最後的 `ServerEvents.recipes` 加合成配方，弄丟才補得回來。

## 5. 台詞與清單

`NPC_STAFF` 加一筆，鍵是櫃台方塊 ID：

| 欄位 | 內容 |
| --- | --- |
| `name`、`title` | 名字；窗口顯示的稱呼（沒寫就用 `name`） |
| `profession`、`color` | 退回村民時的職業；書本標題的顏色 |
| `hello` | 打招呼，三句，隨機 |
| `talk` | 「聊聊」的台詞，一組一個 `stage`，最新的章節先講。`{ text, face }` 可以帶表情 |
| `notice`、`facility`、`closed`、`thanks` | **收合約的人才要**：公告的任務 ID、進駐任務的 ID、還沒開張說的話、收到貨說的話。沒有進駐任務的（討伐課、鑑定所）不寫 `facility` 和 `closed` |
| `shop`、`done`、`thanks` | **賣東西的人才要**：商店章節的入口任務 ID；還不能買時說的話；買完說的話 |
| `steps`、`done` | **列清單的人才要**：清單種類；沒有事可做時說的話 |

- 收合約：合約、價錢、前置、冷卻全部從任務檔讀，不要在這裡寫第二份。要改價錢改 `scripts/build_contracts.py`。
- 列清單：`'story'` 是主線下一步，`'forge'`（`NPC_FORGE`）列鍛造部在書上的任務，老師傅能打的裝備在 `eg_forge_orders.js` 的 `FO_ORDERS`，`'stores'`（`NPC_STORES`）列倉庫與產線，`'trails'`（`NPC_TRAILS`）列能去的地方。只是換一份任務清單的話，在 `NPC_LISTS` 加一筆就好。新的種類在 `npcSteps` 加一支，回傳 `[{ quest, again, note }]`，窗口不用改。
- 賣東西：架子是「看過…」那種任務，接在後面的可重複任務就是商品。**獎勵是「挑一個」（`choice`）的不能由 server 代領**，`ChoiceReward#claim` 是空的，會收了錢什麼都不給。窗口會多開一層列出選項（`npcPicks`），發的是玩家挑的那一個。
- 一個窗口裡要多開一層時，照 `eg_class_desk.js`：用 `talk.pick` 記現在是哪一頁，清單、點擊、返回、書本版各一支函式，在 `eg_guild_npc.js` 掛上去。列要高一點（三行字）時給 `card: 1` 和 `more`，一頁 3 張；只要一行（材料清單）時給 `line: 1` 和 `side`，一頁 5 列。
- 新的合約或商品在產生器裡用 `hidden(...)`，不要用 `always_invisible`：那種章節的獎勵會自動發放，交貨時多收下一疊（2026-12-24 測到）。任務描述會變成滑鼠移上去的說明，要寫清楚。
- 可重複的任務付完錢就重置，問「做過沒有」要用 `getCompletionCount`，不能用 `isCompleted`。
- 台詞用口語，一句最多三行（窗口一行約 18 個中文字）。`13_EGSF_Story.md` 只准講一次的句子不要放進來，劇情要掛在對的 `stage` 後面。
- 開放新章節時，`NPC_CHAPTERS` 要加一筆，每位也看一下要不要多一句台詞。

櫃台用任務發，掛在這個部門開張的那一題，整隊一張（`team_reward: true`）。部門進駐的任務由 `scripts/build_facilities.py` 的 `COUNTERS` 產生；其他任務直接改 SNBT。任務說明補一句櫃台擺在哪、找誰。這個部門有兌換用的建築時，在 `scripts/build_<建築>.py` 用 `counter_spot` 留位置，並在 `build_exchange.py` 的描述補一句，不要把櫃台放進藍圖。

### 個人委託

每位 NPC 一條 2 到 3 段的小故事。新的 NPC 也要有一條。

- `scripts/build_errands.py` 的 `ERRANDS`：前置、說明、要交的東西、獎勵。`eg_guild_errands.js` 的 `ER_ERRANDS`：`way`（`goods` 交貨、`go` 擊殺或地點、`ask` 問別的 NPC、`pick` 選答案、`watch` 守夜、`gift` 收禮）和台詞。段數兩邊要一樣，編號用過就不要改。
- 收東西不看 NBT：紀念品不要用合約或委託會收的物品，否則會被一起收走。
- 至少一半要溫暖或好笑。故事照 `13` §7，新定下來的事寫回去。
- 測試時每一段都要跑過：先接、空手點、交貨、領獎，再換下一段。

## 6. 懸浮窗口

加新 NPC 不用動窗口。要改版面時：

- 玩家點櫃台後，server 送 `egsf_npc_talk`，鏡頭用維修台的 `bsEnter` 靠近，NPC 在左、窗口在右。
- 位置是從畫面正中央算起的 GUI 像素，都在檔案上方的 `GT_*`。整個窗口要放得進 `GT_ROOM`（400×240），螢幕更小時會自己縮。
- 窗口只負責畫。點了什麼、給不給，一律由 server 重新檢查（`npcAnswer`）：玩家要站在櫃台 6 格內。
- 畫在 HUD 上，不是 Screen。所以要自己放開滑鼠、攔點擊、處理 Esc，還要在開著的時候停掉 Gnetum 的 HUD 快取，否則會一直看到舊的 HUD。
- 右鍵、走動、受傷、Esc 都要能離開；離開後滑鼠要還給遊戲，表情要清掉。
- 清單一頁 4 筆，超過會自動出現「下一頁」。

## 7. 驗證

```bash
python3 scripts/check_kubejs_rhino.py
python3 scripts/check_quests.py
python3 scripts/check_md_links.py
```

改了 `build_facilities.py` 再跑一次 `python3 scripts/build_facilities.py --check`。最後 `packwiz refresh`，照 `/kubejs` 第 4 步確認 server 啟動沒有錯誤，並用探針確認清單和交貨。

**接著一定要進遊戲看**，dedicated server 看不到造型、朝向和窗口。用本機的測試 instance，不要動 Yoi 自己的 instance：

1. 櫃台朝**東、南、西、北**各放一張。人要站在櫃台後面、面向客人。只看一個方向會漏掉錯誤：Rei 曾經不管怎麼放都看南邊，因為算出來的角度是 NaN，玩家端當成 0。
2. 正面、側面、背面；走近、走遠時頭會跟著轉，手留在桌上。
3. 打開窗口，每種表情各看一次。不要剛好拍到眨眼的那一張。
4. 交一次貨或點一題清單；冷卻時不能再交，也不會付兩次錢。
5. 其他幾位 NPC 還是原本的樣子（檢查 `FG_PARTS` 的順序）。

## 8. 交給 Yoi 測試

- 一般版和離線版一起給（[`/offline`](../offline/SKILL.md)），並用 `SendUserFile` 傳遊戲內的截圖。造型是 client 資源，`/reload` 不會更新。
- 請 Yoi 看：第一眼像不像設計圖、臉在正常距離看起來怎樣、台詞像不像這個人、窗口會不會擋到臉。
- 照實說沒測到的，通常是多人、夜晚與光影、從任務領到櫃台、合成。
- 一起更新：`CHANGELOG.md`（不爆雷）、`PROGRESS.md`、`PROGRESSION_OVERVIEW.md` 的「部門櫃台」、`13_EGSF_Story.md`（名字與定案的造型）。
- Yoi 指出的造型問題修好後，把原因補進第 3 節。
