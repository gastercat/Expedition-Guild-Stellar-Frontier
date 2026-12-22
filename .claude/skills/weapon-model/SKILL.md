---
name: weapon-model
description: 做 EG:SF 公會自製武器的 3D 模型與材質（法杖、劍、弓，或把舊模型重做成新標準）時使用：統一用「霜淵聖諭 · 凜冬」的解析度和做法，從寫給 GPT 的設計圖需求單、用共用工具產生模型，到不開遊戲就能看的預覽圖，再讓物品用對的類型直立拿，最後整理遊戲內測試步驟。
---

# /weapon-model

公會武器的外觀製作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，物品註冊的格式以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 的「KubeJS 註冊自訂法杖」為準。數值、掛鉤清單和換裝任務照 [`/guild-gear`](../guild-gear/SKILL.md)，本 skill 只管「看起來怎樣、拿起來怎樣」。

## 1. 標準：凜冬

Project Maintainer 2026-12-13 決定：法杖和之後的自訂武器都照 霜淵聖諭 · 凜冬（`egsf:ice_dragonsteel_staff`）的標準和解析度做。

| 項目 | 標準 |
| --- | --- |
| 解析度 | 每個模型單位 4 texel |
| 材質 | 主材質 128×128；發光的部分另外一張 32×32、4 格動畫。放不下才加大成下一個 2 的次方 |
| 方塊 | 對齊半單位的格子，外框薄、裡面厚，邊緣有階梯感；實心的圓形零件另外加厚 |
| 方塊數 | 凜冬 115 個，上限 200；弓又寬又多鋸齒，上限 350 |
| 座標 | 全部在 -16 到 32 之間。超出一個，整個模型在遊戲裡就變成紫黑方塊 |
| 發光 | 寶石、碎片用 `forge_data` 全亮，加上很淡的呼吸動畫；金屬和木頭不發光 |
| 桿子與纏繞 | 桿子 1×1；纏繞畫在外面一層稍大的透明方塊上，才會立體 |

這些都寫在 [`scripts/art/weapon_model.py`](../../../scripts/art/weapon_model.py)，用它的工具做就會符合，超出範圍會直接報錯。

**槍不適用。** TaCZ 的槍是另一種模型格式，照 `/guild-gear` 的槍包做法。小圖示類的物品（獎章、星紋）也不適用。

已照標準做的：凜冬、日冕聖裁 · 焚天（發光材質 64×64）、蒼雷天威 · 雷弦（兩張材質都是 256×256，4 個拉弓模型）。重做舊武器時不要順便改數值。

## 2. 設計圖

Yoi 用 GPT 畫。Claude 先寫一份需求單，把下面幾項填好給 Yoi 貼：

- 1536×1024，**純色背景（白、深灰或透明都可以），沒有光暈、陰影**。光暈很難去乾淨；淺色的武器用深灰底比較好去背。
- 同一張圖放三樣：**杖頭（或劍刃、弓臂）的正面特寫**、整把武器的正面、桿子或握把的紋路。
- 正面平視，沒有透視；左右大致對稱；像素畫風，大塊的面，不要細線。
- 色票 5 到 8 個 hex，跟名稱漸層同一組顏色。
- 標出哪些部分會發光。火焰和金飾顏色太接近時，script 只能用位置分（`build_corona_staff.py` 的 `polygon`）。
- 整把的長寬比。凜冬是長 41 單位，杖頭寬 11、高 16。

需求單裡的外觀方向照 Project Maintainer 2026-12-11 的喜好寫：

- 深色本體配發光的元素色，對比要高。日冕聖裁 · 焚天的象牙白是看過設計圖後同意的例外，之後要做亮色本體先問。
- 零件多、輪廓豐富，但要有一個視覺核心（寶石、龍心、水晶），其他零件圍著它。
- 只有核心和發光的部分會動，本體靜止。
- 科技類物品（火箭零件、雷射槍這類）走工業風：黃銅、管線、螺絲，接近 Create。元素色只放在能量部位，不要用寶石或聖物外殼包起來。
- 不放公會徽章，靠名稱、配色和稀有度顏色認。
- 名稱用「系列名四字 · 兩字稱號」，例如「霜淵聖諭 · 凜冬」。

拿到圖後先看再動手：有沒有左右缺一塊、浮在旁邊的碎片要不要留、哪些細節小到 4 texel 放不下。有問題先跟 Yoi 說。script 會讀的設計圖 commit 進 `.claude/art-briefs/`（不會進 pack），之後才重跑得出來；在 script 的 docstring 寫日期和來源。舊武器的設計圖大多不在 repo，缺的跟 Yoi 要。

## 3. 寫產生 script

複製 [`scripts/art/build_frost_staff.py`](../../../scripts/art/build_frost_staff.py) 成 `build_<id>.py` 再改，它從頭到尾就是一個範例：

1. 去背：`solid` 判斷哪些像素屬於武器。每張圖的底色和光暈不同，**這一行一定要重調**。
2. `cut` → `sample` → `bleed` 把一個零件縮成 texel，`model.put('#0', ...)` 放上材質。
3. `cells`、`shrink` 做出外框與內層，`model.relief(...)` 各加一層厚度。
4. `model.gem(...)` 做立體寶石；`model.column(...)` 做桿子，外面再加一層纏繞。
5. `model.write(display, credit)` 寫出模型和材質。

```bash
python3 scripts/art/build_<id>.py <設計圖>
```

- 不要手改產生出來的檔案，改 script 再跑一次。
- 同一張設計圖跑兩次要得到一樣的檔案，不要用隨機數。
- 改到 `weapon_model.py` 時，每一支用到它的 script 都重跑，舊武器的檔案不應該變（`git status` 看得出來）。設計圖不在手邊就先跟 Yoi 要，不要跳過。

## 4. 不開遊戲先看

```bash
python3 -I scripts/art/preview_weapon.py <scratchpad>/preview.png kubejs/assets/egsf/models/item/<id>_model.json kubejs/assets/egsf/models/item/ice_dragonsteel_staff_model.json
```

最後放凜冬當對照，兩把比例相同。逐項看：

- 邊緣有沒有破洞、白邊，或斷開的方塊。
- 側面有沒有厚度，會不會像一張紙。
- 物品欄那一格（64 px）看不看得出是哪一把，跟其他公會武器分不分得開。
- 跟設計圖並排，顏色有沒有變灰、變暗。

先修到自己滿意，再用 `SendUserFile` 把設計圖和預覽並排給 Yoi 看。**Yoi 說可以，才接下一步。**

## 5. 讓它拿對

拿法由**物品類型**決定，轉模型解決不了：

| 武器 | 類型 | 拿法 |
| --- | --- | --- |
| 法杖 | `event.create('<id>', 'irons_spells_js:staff')` | 直立拿，右鍵施放選中的法術（2026-12-13 遊戲內確認） |
| 劍 | 還沒做過。先查 KubeJS 的 `sword` 類型，第一次用要在 PR 註明來源 | 一般揮劍 |
| 弓 | 沿用原本的弓物品，用 `CustomModelData` 換模型；靜止加三段拉弓共 4 個模型（`build_thunder_bow.py`）。模型直立、照手上的實際大小做，`display` 由 script 換算 | 原本弓的姿勢 |

- 模型檔叫 `<id>_model.json`，物品用 `.parentModel('egsf:item/<id>_model')` 指過去，不能跟物品同名。
- 法杖的 `display` 從凜冬抄，長度和握的位置差不多就不用改。其他武器的模型是沿著 Y 軸直立的，跟原版斜放的圖不同，`display` 要自己調，只能在遊戲裡確認。
- 重做舊武器時，物品 ID、握的位置和 `display` 都不要變，玩家手上的那把才會直接換成新外觀。
- 用 `irons_spells_js:staff` 的物品，漸層名稱加進 `global.EG_STAFF_NAMES`（`eg_staff_names.js`）。

## 6. 驗證與交付

- 跑 `scripts/` 的檢查、`packwiz refresh`，照 `/kubejs` 第 4 步啟動本機 server。換了物品類型時，用探針印出主手屬性，跟改之前逐項比對。
- **server 完全看不到模型和材質。** 在 PR 寫清楚這一點。
- 匯出一般版和離線版測試包（[`/offline`](../offline/SKILL.md)）。材質是 client 資源，`/reload` 不會更新，Yoi 要匯入新的測試包。
- 遊戲內測試步驟：第三人稱左右手、第一人稱、物品欄、丟在地上、物品展示框；晚上看發光的部分；法杖按右鍵施法。
- 測過後把這把加進第 1 節（還沒到標準的清單拿掉它），新學到的陷阱也補進來。
