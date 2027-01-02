# 物品光澤（Glint & Glamour）

`/guild-fx` 的附檔。NBT 格式與已確認的行為以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 的「公會神裝的自訂光澤」為準，整件裝備的流程照 [`/guild-gear`](../guild-gear/SKILL.md)。

版本基線：`Glint-and-Glamour-1.9.0-1.20.1`（mod id `customglint`）。

## 1. 什麼時候用

- 公會裝備跟一般附魔的物品要看得出差別，例如 Solaris 本身就會發光，原版的附魔光澤看不出來。
- 光澤是外觀，不改數值。玩家自己做光澤的東西（光澤魔杖、光澤工作台、配方、loot modifier）已經關掉了（`eg_glint_gates.js`、`kubejs/data/customglint/loot_modifiers/`），所以光澤只會出現在公會發的裝備上。不要重新打開。

## 2. 挑花紋

花紋不在主 jar 裡，在 jar 內嵌的 API jar：

```bash
J=<WORK_DIR>/mods/Glint-and-Glamour-1.9.0-1.20.1.jar
unzip -o -q "$J" 'META-INF/jarjar/glint-and-glamour-api-1.9.0.jar' -d <scratchpad>/glintapi
unzip -l <scratchpad>/glintapi/META-INF/jarjar/glint-and-glamour-api-1.9.0.jar | grep textures/glint/
```

`design` 寫成 `customglint:textures/glint/<名稱>.png`。名稱打錯不會報錯，只會沒有光澤，所以一定要從清單複製。

已經用過的組合，可以從這裡開始改：

| 裝備 | 層 |
| --- | --- |
| 餘燼終誓 · 星焰（2026-12-20 由變形神兵取代，寫法留著參考） | `ember`、`stars`、`sheen`、`glow` 四層，紅到白 |
| 紫電神諭 · 雷弦（`ch6_thunder_bow`） | `lightning`、`sparkle` 兩層，紫到白 |
| 紫電神諭 · 霆鳴、天罰 | 自己畫的電流，只在槍身上從槍口往後流。槍不看 NBT，寫在 `eg_thunder_glint.js`，做法見 [`guns.md`](../guild-model/guns.md) 第 8 節 |
| 玉衡 | 跟槍同一種電流，從杖身流向圓環。網格和流動方向由 `build_yuheng_staff.py` 的 `flow()` 算好，`eg_yuheng_shine.js` 畫。自己用 script 做的模型都可以照這樣做，不會像內建的光澤那樣蓋住能量線 |
| 星界太刀 | 刀身兩側各多一片半透明的面，用會動的貼圖（`.mcmeta`）畫一道從護手到刀尖的光，是模型的一部分，第三人稱和隊友都看得到。由 `build_astral_tachi.py` 的 `SHINE` 產生。附魔後的原版紫光用一層黑色的 `customglint` 蓋掉（加法混色，黑色等於沒有） |

顏色照 [`ART_STYLE.md`](../../../docs/design/ART_STYLE.md) 第 3 節，跟那件裝備的名稱漸層用同一組色票。

## 3. 並排比較

光澤只能在 client 看。一次做兩三個版本給 Yoi 挑，不用重新打包：

1. 在 Yoi 的 Prism 測試實例的存檔裡放一個暫時的資料包：`instances/<實例>/minecraft/saves/<世界>/datapacks/eg_glint_try/`。裡面放 `pack.mcmeta`（`pack_format` 15），每個版本一個 `data/eg_try/functions/<a|b|c>.mcfunction`，內容是一行 `give @s <物品>{...,customglint:{...}}`。
2. 請 Yoi 在遊戲裡打 `/reload`，再用 `/function eg_try:a` 拿每個版本，放在快捷列並排看。物品欄和第一人稱手持都要看。
3. Yoi 覺得不夠亮時，提高顏色亮度或加一層 `sheen`、`glow`（光澤是疊加混色）。
4. Yoi 選定後，刪掉這個暫時的資料包。它不在 repo 裡，不會跟著測試包走。

顏色轉成有號 ARGB 整數：

```bash
python3 -I -c "import sys; [print(h, (0xFF000000 | int(h.lstrip('#'), 16)) - (1 << 32)) for h in sys.argv[1:]]" '#7A4DFF' '#5CE1FF'
```

## 4. 寫進 repo

- 光澤寫在發裝備的 `give` 指令裡（`kubejs/data/egsf/functions/forge/*.mcfunction`），跟名稱、Lore 放在同一個 NBT。有 script 產生的 function，就改 script 再產生。
- 在 function 開頭的註解寫：Yoi 選的是哪一版、日期。
- 舊的裝備不會自己更新光澤，只有新發的會有。要讓舊的也有，得用另一個 function 重發，先問 Yoi。

## 5. 驗證

- 照 `/kubejs` 第 4 步在本機 server 執行一次 function，`Executed N command(s)` 的 N 要等於指令行數。NBT 寫錯的那一行會整行讀不進去。
- 本機 server 只能證明指令讀得到，光澤要請 Yoi 在 client 確認：物品欄、手持、丟在地上。GeckoLib 畫的物品（例如 Solaris）也確認過看得到。
